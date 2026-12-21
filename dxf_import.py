"""Read-only DXF preflight. Do not create or approve any library record."""
import io
import math
from collections import Counter

import ezdxf

from cad_geometry import validate_path
from geometry import polygon

MAX_TEXT = 4 * 1024 * 1024
MAX_ENTITIES = 1000
MAX_NODES = 5000
UNITS = {1: ("in", 25.4), 4: ("mm", 1.0), 5: ("cm", 10.0)}
UNIT_CODES = {name: code for code, (name, _) in UNITS.items()}


def preview(text, cut_layer="CUT", hole_layer="HOLE", unit=None, multiple=False):
    """Validate a strict first DXF subset, retaining native line/arc semantics.

    Exactly one closed planar contour in the chosen exterior layer;
    optional contained closed holes in the separate hole layer.
    Other entities are explicitly reported, never silently promoted to cuts.
    """
    if not isinstance(text, str) or not text or len(text.encode("utf-8")) > MAX_TEXT:
        raise ValueError("DXF preview limit: 4 MiB / الحد الأقصى ٤ ميجابايت")
    if (not isinstance(cut_layer, str) or not cut_layer.strip() or len(cut_layer) > 255
            or not isinstance(hole_layer, str) or len(hole_layer) > 255
            or cut_layer.casefold() == hole_layer.casefold()):
        raise ValueError("Choose distinct cut and hole layers / اختر طبقتين مختلفتين")
    try:
        doc = ezdxf.read(io.StringIO(text.lstrip("\ufeff")))
    except (ezdxf.DXFError, ValueError, TypeError, IndexError) as exc:
        raise ValueError("Invalid ASCII DXF / ملف DXF غير صالح") from exc
    audit = doc.audit()
    if audit.errors or audit.fixes:
        raise ValueError("DXF requires repairs; correct source first / أصلح الملف الأصلي أولاً")
    declared = int(doc.header.get("$INSUNITS", 0))
    if unit is not None and (not isinstance(unit, str) or unit not in UNIT_CODES):
        raise ValueError("Choose mm, cm or in / اختر وحدة القياس")
    if declared == 0:
        if unit is None:
            raise ValueError("Unknown DXF units; choose units explicitly / حدد الوحدة الأصلية")
        declared = UNIT_CODES[unit]
    if declared not in UNITS or (unit is not None and UNIT_CODES[unit] != declared):
        raise ValueError("Unsupported or conflicting DXF units / وحدة غير مدعومة أو متعارضة")
    source_unit, scale = UNITS[declared]
    entities = list(doc.modelspace())
    if not entities or len(entities) > MAX_ENTITIES:
        raise ValueError("DXF entity count limit / عدد عناصر DXF غير مدعوم")
    outer, holes, ignored = [], [], Counter()
    nodes_total = 0
    for entity in entities:
        layer = entity.dxf.layer
        key = layer.casefold()
        if key not in (cut_layer.casefold(), hole_layer.casefold()):
            ignored[(layer, entity.dxftype())] += 1
            continue
        points=planar_points(entity)
        nodes = []
        for x, y, bulge in points:
            p = [float(x * scale), float(-y * scale)]
            b = float(-bulge)
            if not all(math.isfinite(v) for v in (*p, b)):
                raise ValueError("Non-finite DXF geometry / إحداثيات غير صالحة")
            nodes.append(dict(p=p, k="A", b=b) if b else dict(p=p, k="L"))
        nodes_total += len(nodes)
        if nodes_total > MAX_NODES:
            raise ValueError("DXF node limit / تجاوز الحد الأقصى للنقاط")
        ring = validate_path(nodes, True)
        (outer if key == cut_layer.casefold() else holes).append((nodes, ring))
    if not outer or (len(outer)!=1 and not multiple):
        raise ValueError("Select one exterior contour / اختر محيطًا خارجيًا واحدًا")
    if len(outer)>50:
        raise ValueError("Split into files of up to 50 pieces / قسّم الملف إلى مجموعات حتى ٥٠ قطعة")
    shapes=[polygon([ring]) for _,ring in outer]
    for i,shape in enumerate(shapes):
        if any(shape.intersects(other) for other in shapes[:i]):
            raise ValueError("Separate touching or nested outlines / افصل الحدود المتلامسة أو المتداخلة")
    groups=[[o] for o in outer]
    for hole in holes:
        interior=polygon([hole[1]])
        owners=[i for i,shape in enumerate(shapes) if shape.contains_properly(interior)]
        if len(owners)!=1:
            raise ValueError("Check hole position / راجع موقع الفتحة داخل قطعة واحدة")
        groups[owners[0]].append(hole)
    pieces=[]
    for group in groups:
        paths,rings=map(list,zip(*group))
        x,y,X,Y=polygon(rings).bounds
        pieces.append(dict(paths=paths,rings=rings,bounds=[x,y,X,Y],width=X-x,height=Y-y,hole_count=len(group)-1))
    x,y=min(p['bounds'][0] for p in pieces),min(p['bounds'][1] for p in pieces)
    X,Y=max(p['bounds'][2] for p in pieces),max(p['bounds'][3] for p in pieces)
    return dict(source_unit=source_unit, units="mm", paths=[n for p in pieces for n in p['paths']],
                pieces=pieces,rings=[r for p in pieces for r in p['rings']],
                width=X-x, height=Y-y, hole_count=len(holes), bounds=[x,y,X,Y],
                excluded=[dict(layer=l, entity_type=t, count=n)
                          for (l,t),n in sorted(ignored.items())],
                reviewed=False, preview_only=True)

def planar_points(entity):
    kind=entity.dxftype()
    error='Use closed planar polylines or circles / اختر خطوطًا متعددة مغلقة مستوية أو دوائر'
    if kind not in ('LWPOLYLINE','POLYLINE','CIRCLE'):
        raise ValueError(error)
    d=entity.dxf
    if tuple(d.extrusion)!=(0,0,1) or d.thickness:
        raise ValueError('Only planar XY geometry supported / الهندسة المستوية فقط')
    if kind=='CIRCLE':
        x,y,z=d.center
        r=d.radius
        if z or not r>0:
            raise ValueError(error)
        quarter=math.tan(math.pi/8)
        return [(x+r,y,quarter),(x,y+r,quarter),(x-r,y,quarter),(x,y-r,quarter)]
    if kind=='POLYLINE':
        if (not entity.is_2d_polyline or not entity.is_closed or d.flags & ~129
                or tuple(d.elevation)!=(0,0,0) or d.default_start_width or d.default_end_width
                or any(v.dxf.location.z or v.dxf.flags or v.dxf.start_width or v.dxf.end_width
                       for v in entity.vertices)):
            raise ValueError(error)
        return [(v.dxf.location.x,v.dxf.location.y,v.dxf.bulge) for v in entity.vertices]
    if not entity.closed:
        raise ValueError(error)
    if d.elevation != 0:
        raise ValueError('Only planar XY geometry supported / الهندسة المستوية فقط')
    if d.const_width != 0 or entity.has_width:
        raise ValueError('Polyline widths not supported / عرض الخط غير مدعوم')
    return entity.get_points('xyb')
