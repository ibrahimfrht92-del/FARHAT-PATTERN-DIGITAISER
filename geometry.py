import cv2 as cv,numpy as np
from shapely.geometry import Polygon,LineString
from shapely import hausdorff_distance

def polygon(rings):
    p=Polygon(rings[0],rings[1:])
    if not p.is_valid or p.is_empty or p.area<=0: raise ValueError('Invalid geometry')
    return p

def metrics(p):
    x,y,X,Y=p.bounds
    return dict(width=X-x,height=Y-y,area=p.area,perimeter=p.length)

def evaluate(item):
    p=polygon(item['rings'])
    raw=polygon(item['raw'])
    d=hausdorff_distance(p.boundary,raw.boundary,densify=.25)
    result=dict(**metrics(p),hausdorff=float(d),original=metrics(raw),seams=[],status='unverified')
    if d>item.get('tolerance',1):
        import shapely
        points=np.vstack(item['rings'])
        distances=shapely.distance(shapely.points(points),raw.boundary)
        result['outside']=points[distances>item.get('tolerance',1)].tolist()
    offset=float(item.get('offset',0))
    if offset:
        if not 0<offset<=100: raise ValueError('Offset')
        s=p.buffer(offset,quad_segs=32)
        if s.geom_type!='Polygon' or len(s.interiors)!=len(p.interiors): raise ValueError('Offset changes topology')
        result['seams']=[list(l.coords)[:-1] for l in [s.exterior,*s.interiors]]
    m=item.get('physical',{})
    if item.get('reviewed'): result['status']='reviewed'
    if all(float(m.get(k) or 0)>0 for k in ('width','height','limit')):
        e=np.array([result[k]-float(m[k]) for k in ('width','height')])
        result.update(delta=e.tolist(),mae=float(abs(e).mean()),rms=float(np.mean(e**2)**.5),maximum=float(abs(e).max()))
        if result['maximum']>float(m['limit']): result['status']='failed'
        elif item.get('reviewed') and item.get('calibration',{}).get('profile'): result['status']='dimensions_passed'
    return result

def fit(raw,t):
    if not 0<=t<=5: raise ValueError('Tolerance')
    p=polygon(raw)
    if t:
        q=p.simplify(t,preserve_topology=True)
        rings=[list(r.coords)[:-1] for r in [q.exterior,*q.interiors]]
        if len(rings)==len(raw) and hausdorff_distance(p.boundary,q.boundary,densify=.25)<=t: return rings
    return raw

def inspect(g):
    small=g[::4,::4]
    low,high=np.percentile(small,[2,98])
    focus=cv.Laplacian(g,cv.CV_32F).var()
    info=dict(shape=g.shape,focus=float(focus),dark=float((small<6).mean()),bright=float((small>249).mean()),contrast=float(high-low),warnings=[])
    if focus<4 or high-low<35: raise ValueError('Focus or contrast')
    for flag,bad in [('blur',focus<45),('exposure',info['dark']>.1 or info['bright']>.2)]:
        if bad: info['warnings'].append(flag)
    return info

def segment(g,r,t=1,threshold=145,strokes=()):
    s=r['px_mm']
    if not 110<=threshold<=245: raise ValueError('Threshold')
    # Reject substantial intermediate-tone regions before a shadow can split paper.
    margin=round(115*s)
    inner=g[margin:-margin,margin:-margin]
    ambiguous=cv.inRange(inner,91,threshold+5)
    if cv.countNonZero(ambiguous)>inner.size*.012 and not strokes:
        raise ValueError('Shadow or low paper contrast')
    mask=cv.threshold(g,threshold,255,cv.THRESH_BINARY)[1]
    for points,diameter,foreground in strokes:
        cv.polylines(mask,[np.int32(np.array(points)*s)],False,255 if foreground else 0,max(1,int(diameter*s)))
    m=round(115*s)
    mask[:m]=mask[-m:]=0
    mask[:,:m]=mask[:,-m:]=0
    contours,h=cv.findContours(mask,cv.RETR_CCOMP,cv.CHAIN_APPROX_SIMPLE)
    output=[]
    for i,c in enumerate(contours):
        if h[0,i,3]!=-1 or cv.contourArea(c)<25*s*s: continue
        x,y,w,l=cv.boundingRect(c)
        if min(x,y,g.shape[1]-x-w,g.shape[0]-y-l)<=m: raise ValueError('Pattern clipped at 115 mm margin')
        holes=[contours[j] for j in np.where(h[0,:,3]==i)[0] if cv.contourArea(contours[j])>=s*s]
        raw=[(a.reshape(-1,2)/s).tolist() for a in [c,*holes]]
        output.append(dict(raw=raw,rings=fit(raw,t),tolerance=t))
        if len(output)>100: raise ValueError('Excess components')
    if not output: raise ValueError('No paper')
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
