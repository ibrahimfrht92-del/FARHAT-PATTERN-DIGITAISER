"""Revision-bound layout study. No machine export or transformations of originals."""
import math
from shapely import affinity
from shapely.geometry import box, Polygon
from geometry import polygon

INVALID = 'Check stock, spacing and coordinates / راجع الخامة والمسافات والإحداثيات'


def number(value, low=0, high=100000):
    if type(value) not in (int,float) or not math.isfinite(value) or not low<=value<=high:
        raise ValueError(INVALID)
    return value


def prepare(parts):
    if not parts or len({a['id'] for a in parts})!=len(parts):
        raise ValueError('Select distinct pieces / اختر قطعًا مختلفة')
    stock=set()
    items={}
    for a in parts:
        m=a.get('meta',{})
        stock.add(str(m.get('material','')).strip().casefold())
        if (a.get('calibration') or {}).get('units')=='px' or not a['metrics']['validation']['contour'] or a['archived']:
            raise ValueError('Review sized and active pieces first / راجع القطع النشطة وحدد مقاساتها')
        if a.get('edge_allowances') or a.get('offset'):
            raise ValueError('Confirm final cutting paths first. Separate allowance guides unsupported / يلزم خط قص نهائي دون أدلة بدل منفصلة')
        count=int(m.get('requiredQty',1))
        if len(stock)>1 or len(items)+count>100 or count<1:
            raise ValueError('One material and up to 100 copies / خامة واحدة وحتى ١٠٠ قطعة')
        shape=polygon(a['rings'])
        for i in range(count):
            items[f"{a['id']}/{i+1}"]=(shape,m)
    return items


def place(item,row):
    p,m=item
    angle=number(row.get('angle',0),-360,360)%360
    mirror=row.get('mirror',False)
    rule=m.get('grainRule','')
    if (type(mirror)!=bool or (mirror and m.get('mirrorRule')!='allow') or
            (angle and not (rule=='any' or rule=='half' and angle==180))):
        raise ValueError('Material direction or mirroring forbidden / راجع اتجاه الخامة والسماح بالعكس')
    if mirror:
        p=affinity.scale(p,xfact=-1,origin=(0,0))
    p=affinity.rotate(p,angle,origin=(0,0))
    x,y,_,_=p.bounds
    return affinity.translate(p,number(row['x'],-100000)-x,number(row['y'],-100000)-y)


def validate(items,rows,stock,gap):
    placed={}
    errors=[]
    for row in rows:
        key=row['key']
        if key in placed or key not in items:
            raise ValueError(INVALID)
        shape=place(items[key],row)
        if not stock.covers(shape):
            errors.append(['bounds',key])
        outer=Polygon(shape.exterior)
        for prev,(_,other) in placed.items():
            if outer.intersects(other) or outer.distance(other)<gap:
                errors.append(['collision',prev,key])
        placed[key]=(shape,outer)
    missing=sorted(items.keys()-placed.keys())
    return placed,errors,missing


def layout(parts,d):
    items=prepare(parts)
    width=number(d['width'],1)
    limit=min(width,number(d['machine'],1))
    length=number(d['length'],1)
    margin=number(d['margin'])
    gap=number(d['gap'])
    if min(limit,length)<=2*margin:
        raise ValueError(INVALID)
    stock=box(margin,margin,limit-margin,length-margin)
    rows=d['rows']
    if not isinstance(rows,list) or len(rows)>len(items):
        raise ValueError(INVALID)
    if d.get('auto') is True:
        rows=[r for r in rows if r.get('locked')]
        fixed,errors,_=validate(items,rows,stock,gap)
        if errors:
            raise ValueError('Correct locked positions / صحح مواقع القطع المثبتة')
        # Bounded shelf pass below locked pieces. Recheck every result from source.
        step=max(.001,gap)
        x=margin
        y=bottom=max((p.bounds[3]+step for p,_ in fixed.values()),default=margin)
        for key,(shape,_) in sorted(items.items(),key=lambda pair:-pair[1][0].area):
            if key in fixed:
                continue
            a,b,c,e=shape.bounds
            w,h=c-a,e-b
            if w>limit-2*margin:
                continue
            if x+w>limit-margin:
                x,y=margin,bottom
            if y+h>length-margin:
                continue
            rows.append(dict(key=key,x=x,y=y,angle=0,mirror=False,locked=False))
            bottom=max(bottom,y+h+step)
            x+=w+step
    placed,errors,missing=validate(items,rows,stock,gap)
    used=max((s.bounds[3]+margin for s,_ in placed.values()),default=0)
    area=sum(s.area for s,_ in placed.values())
    valid=not errors and not missing
    return dict(valid=valid,errors=errors,missing=missing,rows=rows,required=list(items),
                used=used,area=area,utilization=100*area/(width*used) if valid else None,
                contours={k:[list(r.coords) for r in [s.exterior,*s.interiors]] for k,(s,_) in placed.items()})
