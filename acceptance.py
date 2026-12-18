"""Independent geometry comparison. All lengths in mm, areas in mm²."""
from synthetic import scene,photo,target
from calibration import rectify,cv,np
from geometry import segment,polygon,metrics,evaluate
from shapely import hausdorff_distance
from shapely.geometry import Point
import json,collections

LIMITS=dict(width=1,height=1,boundary=1,fit=1,perimeter=3,area_fraction=.005,notch=1,hole=1,corner=1)

def sampled():
    # Independent supersampled fixture with pixel centers at x/2, y/2 mm.
    # Preserve V1 ground truth, avoid inclusive endpoints of low-res fillPoly.
    g=target()
    _,truth=scene()
    for i,p in enumerate(truth):
        x,y,X,Y=np.array(p.bounds)*2
        x,y=int(x)-4,int(y)-4
        h,w=int(Y)+5-y,int(X)+5-x
        a=np.zeros((8*h,8*w),'uint8')
        for j,r in enumerate([p.exterior,*p.interiors]):
            pts=np.rint((np.array(r.coords)*2-[x,y])*8+3.5).astype('i')
            cv.fillPoly(a,[pts],0 if j else 255)
        weight=cv.resize(a,(w,h),interpolation=cv.INTER_AREA)/255
        tile=g[y:y+h,x:x+w]
        tile[:]=np.rint(tile*(1-weight)+(225-i*10)*weight)
    return g,truth

def compare(parts,truth):
    assert len(parts)==len(truth)
    used=set()
    for i,p in enumerate(truth):
        j=min(range(len(parts)),key=lambda j:polygon(parts[j]['rings']).centroid.distance(p.centroid))
        assert j not in used
        used.add(j)
        a=parts[j]
        q=polygon(a['rings'])
        assert len(q.interiors)==len(p.interiors)
        def distance(x,y):
            return float(hausdorff_distance(x,y,densify=.25))
        m=metrics(p)
        d={k:abs(metrics(q)[k]-v) for k,v in m.items()}
        d.update(area_fraction=d['area']/m['area'],boundary=distance(q.boundary,p.boundary),
                 fit=evaluate(a)['hausdorff'],hole=max([distance(x,y) for x,y in zip(p.interiors,q.interiors)] or [0]))
        if i<3:d['corner']=max(Point(v).distance(q.exterior) for v in p.exterior.coords)
        if i==0:d['notch']=max(Point(v).distance(q.exterior) for v in [(850,370),(845,357),(840,370)])
        yield d

def trial(scene_fn,n,noise=True,angle=(.14,-.12,.05)):
    g,truth=scene_fn()
    shot=photo(g,n=n,angle=angle)
    if noise:shot=cv.add(shot,np.random.default_rng(42).normal(0,3,shot.shape).astype('int16'),dtype=cv.CV_8U)
    x,r,_=rectify(shot)
    parts=segment(x,r)
    rows=list(compare(parts,truth))
    worst={k:max(d.get(k,0) for d in rows) for k in rows[0]}
    failed=[k for k,v in LIMITS.items() if worst[k]>v]
    return dict(dataset=scene_fn.__name__,n=n,local_min=r["sampling"]["minimum"],warnings=r["warnings"],worst=worst,failed=failed,rows=rows,
                advanced=worst['boundary']<=.5,segments=dict(collections.Counter(n['k'] for a in parts for path in a['paths'] for n in path)))

if __name__=='__main__':
    for fn,n in [(scene,2600),(scene,3600),(sampled,3600),(sampled,4800)]:
        print(json.dumps(trial(fn,n)),flush=True)
