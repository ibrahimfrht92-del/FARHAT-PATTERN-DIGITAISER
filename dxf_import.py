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


def preview(text, cut_layer="CUT", hole_layer="HOLE", unit=None):
    """Validate a strict first DXF subset, retaining native line/arc semantics.

    Exactly one closed planar LWPOLYLINE in the chosen exterior layer;
    optional contained closed LWPOLYLINE holes in the separate hole layer.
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
        if entity.dxftype() != "LWPOLYLINE" or not entity.closed:
            raise ValueError("Selected layers require closed LWPOLYLINE / يلزم محيط مغلق مدعوم")
        if tuple(entity.dxf.extrusion) != (0, 0, 1) or entity.dxf.elevation != 0:
            raise ValueError("Only planar XY geometry supported / الهندسة المستوية فقط")
        if entity.dxf.const_width != 0 or entity.has_width:
            raise ValueError("Polyline widths not supported / عرض الخط غير مدعوم")
        nodes = []
        for x, y, bulge in entity.get_points("xyb"):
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
    if len(outer) != 1:
        raise ValueError("Select one exterior contour / اختر محيطًا خارجيًا واحدًا")
    paths, rings = map(list, zip(*(outer + holes)))
    shape = polygon(rings)
    x, y, X, Y = shape.bounds
    return dict(source_unit=source_unit, units="mm", paths=paths, rings=rings,
                width=X-x, height=Y-y, hole_count=len(holes), bounds=[x,y,X,Y],
                excluded=[dict(layer=l, entity_type=t, count=n)
                          for (l,t),n in sorted(ignored.items())],
                reviewed=False, preview_only=True)
