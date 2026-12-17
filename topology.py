"""Conservative repair of retraced one-pixel tips only."""
import numpy as np
from shapely import hausdorff_distance,is_valid_reason
from shapely.geometry import Polygon,LineString

def clean(rings,s):
    p=Polygon(rings[0],rings[1:])
    if p.is_valid and not p.is_empty and p.area>0:
        return rings,None
    reason=is_valid_reason(p)
    def reject():
        raise ValueError(f'Invalid geometry: {reason}. Inspect mask and separate pieces.')
    fixed=[]
    changes=0
    for ring in rings:
        a=np.array(ring,float)
        # CHAIN_APPROX_SIMPLE may hide one visit in a longer straight run.
        expanded=[]
        for j,v in enumerate(a):
            u,w=a[j-1],a[(j+1)%len(a)]
            left,right=u-v,w-v
            if (left[0]*right[1]==left[1]*right[0] and left@right>0
                    and not np.array_equal(u,w)):
                if left@left>right@right: expanded.extend([w,v])
                else: expanded.extend([v,u])
            else: expanded.append(v)
        a=np.array(expanded)
        b=a.copy()
        for i,v in enumerate(a):
            if not np.array_equal(v,a[i-2]): continue
            if np.linalg.norm(v-a[i-1])*s>1.415: reject()
            # Two visits to the neck. Trim only the coincident ends of
            # the incident segments, retaining the measured tip itself.
            for j,k in ((i-2,i-3),(i,(i+1)%len(a))):
                delta=a[k]-v
                if np.linalg.norm(delta)<.2: reject()
                b[j]=v+.1*delta/np.linalg.norm(delta)
            changes+=1
        fixed.append(b.tolist())
    q=Polygon(fixed[0],fixed[1:])
    if not changes or not q.is_valid or q.is_empty or q.area<=0: reject()
    shift=float(np.max(np.abs(np.subtract(p.bounds,q.bounds))))
    error=max(float(hausdorff_distance(LineString(a+[a[0]]),LineString(b+[b[0]]),densify=.25))
              for a,b in zip(rings,fixed))
    if shift>.101 or error>.101 or abs(p.area-q.area)>.2 or abs(p.length-q.length)>.5: reject()
    return fixed,dict(reason=reason,visits=changes,hausdorff_mm=error,bounds_mm=shift,
                      area_delta=q.area-p.area,perimeter_delta=q.length-p.length)
