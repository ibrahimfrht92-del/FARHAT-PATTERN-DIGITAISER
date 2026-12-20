import cv2 as cv,numpy as np
from shapely.geometry import Polygon,LineString
from shapely import hausdorff_distance

def polygon(rings):
    p=Polygon(rings[0],rings[1:])
    if not p.is_valid or p.is_empty or p.area<=0: raise ValueError('Invalid geometry. Check crossing edges and keep holes inside the outline / راجع تقاطع الأضلاع وتأكد أن الفتحات داخل حدود القطعة')
    return p

def metrics(p):
    x,y,X,Y=p.bounds
    return dict(width=X-x,height=Y-y,area=p.area,perimeter=p.length)

def evaluate(item):
    p=polygon(item['rings'])
    manual=item.get('origin')=='manual'
    raw=None if manual else polygon(item['raw'])
    d=None if manual else float(hausdorff_distance(p.boundary,raw.boundary,densify=.25))
    result=dict(**metrics(p),hausdorff=d,original=None if manual else metrics(raw),seams=[],status='unverified')
    if item.get('paths'):
        from curves import lengths
        result['segments']=lengths(item['paths'])
        result['perimeter']=sum(m['length'] for row in result['segments'] for m in row)
    if d is not None and d>item.get('tolerance',1):
        import shapely
        # Bidirectional comparison also exposes deleted corners and cutouts.
        highlights=[]
        for rings,reference in [(item['rings'],raw),(item['raw'],p)]:
            points=np.vstack([np.vstack([(1-f)*np.array(r)+f*np.roll(r,-1,axis=0)
                                         for f in (0,.25,.5,.75)]) for r in rings])
            distances=shapely.distance(shapely.points(points),reference.boundary)
            bad=points[distances>item.get('tolerance',1)]
            highlights.extend(bad[::max(1,len(bad)//500)].tolist())
        result['outside']=highlights
    offset=float(item.get('offset',0))
    if offset:
        if not 0<abs(offset)<=100: raise ValueError('Offset')
        s=p.buffer(offset,join_style="mitre",mitre_limit=5)
        if s.is_empty or not s.is_valid or s.geom_type!='Polygon' or len(s.interiors)!=len(p.interiors): raise ValueError('Offset changes topology. Reduce width / قلل عرض البدل لتجنب فقدان فتحات أو انقسام القطعة')
        result['seams']=[list(l.coords)[:-1] for l in [s.exterior,*s.interiors]]
    if item.get("edge_allowances") or "edge_allowances" in item:
        from upholstery import edge_seams
        result["edge_seams"]=edge_seams(item,p)
    from validation import validate
    validate(item,p,result)
    return result

def fit(raw,t):
    if not 0<=t<=5: raise ValueError('Tolerance')
    p=polygon(raw)
    if t:
        q=p.simplify(t,preserve_topology=True)
        rings=[list(r.coords)[:-1] for r in [q.exterior,*q.interiors]]
        if len(rings)==len(raw) and hausdorff_distance(p.boundary,q.boundary,densify=.25)<=t: return rings
    return raw

def inspect(g, free=False):
    small=g[::4,::4]
    low,high=np.percentile(small,[2,98])
    focus=cv.Laplacian(g,cv.CV_32F).var()
    info=dict(shape=g.shape,focus=float(focus),dark=float((small<6).mean()),bright=float((small>249).mean()),contrast=float(high-low),warnings=[])
    if not free and (focus<4 or high-low<35): raise ValueError('Focus or contrast')
    for flag,bad in [('blur',focus<45),('exposure',info['dark']>.1 or info['bright']>.2)]:
        if bad: info['warnings'].append(flag)
    return info

def segment(g,r,t=1,threshold=145,strokes=()):
    s=r['px_mm']
    if r.get('method')=='free':
        from candidates import paper_threshold
        threshold=paper_threshold(g,r)
    elif not 110<=threshold<=245:
        raise ValueError('Threshold')
    from candidates import find
    from topology import clean
    output=[]
    for group in find(g,r,threshold,strokes):
        raw=[(a.reshape(-1,2)/s).tolist() for a in group]
        from curves import edge_samples,reconstruct
        from fine_features import recover,faint_marks
        initial,features=recover(g,r,raw,raw,strokes)
        # Resolve only locally supported grey profiles before topology checks.
        # Never let a smoothed, unrelated self-intersection evade clean().
        try:
            trace,repair=clean(initial,s)
        except ValueError as issue:
            if not features:raise
            try:trace,repair=clean(raw,s)
            except ValueError:
                raise ValueError('Unresolved fine feature. Inspect mask and retake / راجع التفاصيل الدقيقة وأعد التصوير') from issue
            for f in features:
                for k in list(f):
                    if k not in ('kind','position','rate'):del f[k]
                f['model']='inspect'
            initial=raw
        marks=faint_marks(g,r,group,threshold)
        warnings=r['components']['warnings']
        if (marks or features) and 'fine_review' not in warnings:warnings.append('fine_review')
        if repair and 'repaired' not in warnings:warnings.append('repaired')
        refined=initial!=raw
        if not strokes and not repair and (not features or refined):
            sub=[edge_samples(g,a,s,threshold) for a in raw]
            if features:
                sub,measures=recover(g,r,raw,sub,strokes)
                if features!=measures:sub=trace
            try:
                trial=polygon(sub)
                deviation=float(hausdorff_distance(trial.boundary,polygon(trace).boundary,densify=.25))
                if deviation<=1.85/s and len(sub)==len(trace):
                    trace,refined=sub,True
            except ValueError: pass
        refinement_mm=float(hausdorff_distance(Polygon(raw[0],raw[1:]).boundary,
                           polygon(trace).boundary,densify=.25)) if refined else 0.
        features.extend(marks)
        output.append(dict(extracted=raw,refinement_mm=refinement_mm,repair=repair,raw=trace,
                         fine_features=features,refined=refined,tolerance=t,**reconstruct(trace,t,features)))
    return output

def quadratic(a,b,c,tolerance):
    """Subdivide until the control hull is within tolerance of each chord."""
    if not .01<=tolerance<=5: raise ValueError('Curve tolerance 0.01–5 mm')
    from shapely.geometry import Point
    def recurse(x,y,z,depth):
        if LineString([x,z]).distance(Point(y))<=tolerance:return [z.tolist()]
        if depth>14: raise ValueError('Curve subdivision')
        xy,yz=(x+y)/2,(y+z)/2
        mid=(xy+yz)/2
        return recurse(x,xy,mid,depth+1)+recurse(mid,yz,z,depth+1)
    return recurse(*np.array([a,b,c],float),0)[:-1]
