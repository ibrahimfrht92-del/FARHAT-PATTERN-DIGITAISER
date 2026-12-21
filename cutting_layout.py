"""Revision-bound layout study. No machine export or transformations of originals."""
import math,time
from layout_check import cutting_shape,verify,short_gap
from shapely import affinity
from shapely.geometry import box, Polygon
from geometry import polygon

INVALID = 'Check stock, spacing and coordinates / راجع الخامة والمسافات والإحداثيات'


def number(value, low=0, high=100000):
    if type(value) not in (int,float) or not math.isfinite(value) or not low<=value<=high:
        raise ValueError(INVALID)
    return value


def prepare(parts,confirmed=False):
    if not parts or len({a['id'] for a in parts})!=len(parts):
        raise ValueError('Select distinct pieces / اختر قطعًا مختلفة')
    stock=set()
    items={}
    for a in parts:
        m=a.get('meta',{})
        stock.add(str(m.get('material','')).strip().casefold())
        if (a.get('calibration') or {}).get('units')=='px' or not a['metrics']['validation']['contour'] or a['archived']:
            raise ValueError('Review sized and active pieces first / راجع القطع النشطة وحدد مقاساتها')
        count=int(m.get('requiredQty',1))
        if len(stock)>1 or len(items)+count>100 or count<1:
            raise ValueError('One material and up to 100 copies / خامة واحدة وحتى ١٠٠ قطعة')
        shape=cutting_shape(a,confirmed)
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
        if not stock.covers(Polygon(shape.exterior)):
            errors.append(['bounds',key])
        outer=Polygon(shape.exterior)
        for prev,(_,other) in placed.items():
            if outer.intersects(other) or short_gap(outer,other,gap):
                errors.append(['collision',prev,key])
        placed[key]=(shape,outer)
    missing=sorted(items.keys()-placed.keys())
    return placed,errors,missing


def layout(parts,d):
    items=prepare(parts,d.get('allowances') is True)
    width=number(d['width'],1)
    limit=min(width,number(d['machine'],1))
    length=number(d['length'],1)
    margin=number(d['margin'])
    gap=number(d['gap'])
    if min(limit,length)<=2*margin:
        raise ValueError(INVALID)
    stock=box(margin,margin,limit-margin,length-margin)
    rings=d.get('stockRings',[])
    material=box(0,0,width,length)
    if rings:
        if (not isinstance(rings,list) or len(rings)>101 or
            any(not isinstance(r,list) or not 3<=len(r)<=1000 or
                any(not isinstance(p,list) or len(p)!=2 or
                    not all(type(v) in (float,int) and math.isfinite(v) for v in p) for p in r) for r in rings)):
            raise ValueError(INVALID)
        hide=polygon(rings)
        if not material.covers(hide):
            raise ValueError(INVALID)
        material=hide
        stock=stock.intersection(hide.buffer(-margin))
        if stock.is_empty:
            raise ValueError(INVALID)
    rows=d['rows']
    if not isinstance(rows,list) or len(rows)>len(items):
        raise ValueError(INVALID)
    def attempt(initial,detail,deadline):
        rows=[r for r in initial if r.get('locked')]
        fixed,errors,_=validate(items,rows,stock,gap)
        if errors:
            raise ValueError('Correct locked positions / صحح مواقع القطع المثبتة')
        step=max(.001,gap)
        xs,ys={margin},{margin}
        def anchors(p):
            x,y,X,Y=p.bounds
            xs.update([x,X+step])
            ys.update([y,Y+step])
            if detail:
                coords=list(p.exterior.coords)
                for u,v in coords[::max(1,len(coords)//20)]:
                    xs.add(u+step)
                    ys.add(v+step)
        for p,_ in fixed.values():
            anchors(p)
        if rings:
            for ring in rings:
                for x,y in ring:
                    xs.add(x+margin+.001)
                    ys.add(y+margin+.001)
        taken=[p for _,p in fixed.values()]
        for key,(shape,m) in sorted(items.items(),key=lambda pair:-pair[1][0].area):
            if time.monotonic()>deadline: break
            if key in fixed:
                continue
            angles={'any':[0,90,180,270],'half':[0,180]}.get(m.get('grainRule'),[0])
            choices=[(angle,place((shape,m),dict(x=0,y=0,angle=angle))) for angle in angles]
            found=False
            for y in sorted(ys)[:256]:
                if found or time.monotonic()>deadline:
                    break
                for x in sorted(xs)[:256]:
                    if found or time.monotonic()>deadline:
                        break
                    for angle,local in choices:
                        if x+local.bounds[2]>limit-margin or y+local.bounds[3]>length-margin:
                            continue
                        candidate=affinity.translate(Polygon(local.exterior),x,y)
                        if not stock.covers(candidate) or any(candidate.intersects(p) or short_gap(candidate,p,gap) for p in taken):
                            continue
                        rows.append(dict(key=key,x=x,y=y,angle=angle,mirror=False,locked=False))
                        taken.append(candidate)
                        anchors(candidate)
                        found=True
                        break
        return rows

    if d.get('auto') is True:
        start=time.monotonic()
        options=[attempt(rows,False,start+2)]
        if time.monotonic()-start<2:
            options.append(attempt(rows,True,start+2))
        def score(candidate):
            trial,issues,_=validate(items,candidate,stock,gap)
            if issues:
                return (1,0,0)
            return (0,-len(trial),max((s.bounds[3] for s,_ in trial.values()),default=0))
        # Preserve a better manual result, including all locked copies.
        if rows:
            options.append(rows)
        rows=min(options,key=score)
    placed,errors,missing=validate(items,rows,stock,gap)
    used=max((s.bounds[3]+margin for s,_ in placed.values()),default=0)
    area=sum(s.area for s,_ in placed.values())
    valid=not errors and not missing
    if valid and not verify(items,rows,placed,material,limit,length,margin,gap):
        raise ValueError('Independent layout check failed / فشل الفحص المستقل للترتيب')
    total=material.area if rings else width*used
    return dict(valid=valid,errors=errors,missing=missing,rows=rows,required=list(items),
                used=used,area=area,stock_area=total,unused=total-area if valid else None,utilization=100*area/total if valid else None,
                contours={k:[list(r.coords) for r in [s.exterior,*s.interiors]] for k,(s,_) in placed.items()})
