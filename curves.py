"""Closed engineering paths. Every node owns its outgoing segment.
L line, A signed bulge, C cubic, B two-span clamped cubic (one midpoint knot).
"""
import math
import numpy as np
import cv2 as cv
from shapely import hausdorff_distance
from shapely.geometry import LineString, Polygon

def arc(p,q,b):
    if not 1e-8<=abs(b)<=1: raise ValueError('Invalid arc bulge')
    v=q-p
    center=(p+q)/2+np.array([-v[1],v[0]])*(1-b*b)/(4*b)
    return center,float(np.linalg.norm(p-center)),4*math.atan(b)

def spans(node,end):
    p,c,d=np.array([node['p'],node['c'],node['d']],float)
    if node['k']=='C': return [(p,c,d,end)]
    # Insert the interior knot twice, preserving both polynomial spans.
    e=np.array(node['e'],float)
    a,b=(c+d)/2,(d+e)/2
    return [(p,c,a,(a+b)/2),((a+b)/2,b,e,end)]

def flatten_cubic(points,t,out,depth=0):
    a,b,c,d=points
    v=d-a
    control=np.array([b,c])-a
    proj=np.clip((control@v)/max(v@v,1e-20),0,1)
    if np.max(np.linalg.norm(control-proj[:,None]*v,axis=1))<=t:
        out.append(a.tolist())
        return
    if depth>=16: raise ValueError('Excessive curve depth')
    u,w,z=(a+b)/2,(b+c)/2,(c+d)/2
    l,r=(u+w)/2,(w+z)/2
    m=(l+r)/2
    flatten_cubic((a,u,l,m),t,out,depth+1)
    flatten_cubic((m,r,z,d),t,out,depth+1)

def flatten(path,t=.02):
    if not 2<=len(path)<=100000 or not .0001<=t<=.1: raise ValueError('Curve limits')
    out=[]
    for i,n in enumerate(path):
        p,q=np.array([n['p'],path[(i+1)%len(path)]['p']],float)
        kind=n['k']
        if any(not np.all(np.abs(n[key])<10000) for key in ('p','c','d','e') if key in n):
            raise ValueError('Curve coordinate')
        if np.array_equal(p,q): raise ValueError('Duplicate node')
        if kind=='L': out.append(p.tolist())
        elif kind=='A':
            center,r,theta=arc(p,q,n['b'])
            count=max(1,math.ceil(abs(theta)*math.sqrt(r/(8*t))))
            a=np.arange(count)*theta/count+math.atan2(*(p-center)[::-1])
            out.extend((center+r*np.stack([np.cos(a),np.sin(a)],1)).tolist())
        elif kind in ('C','B'):
            for cubic in spans(n,q): flatten_cubic(cubic,t,out)
        else: raise ValueError('Unknown curve type')
        if len(out)>100000: raise ValueError('Curve size')
    return out

def lengths(paths):
    result=[]
    for path in paths:
        row=[]
        for i,n in enumerate(path):
            p,q=np.array([n['p'],path[(i+1)%len(path)]['p']],float)
            details={'length':float(np.linalg.norm(q-p))}
            if n['k']=='A':
                _,r,sweep=arc(p,q,n['b'])
                details=dict(length=r*abs(sweep),radius=r)
            if n['k'] in ('C','B'):
                details['length']=sum(integrate(c) for c in spans(n,q))
            row.append(details)
        result.append(row)
    return result

def integrate(c,eps=1e-6):
    v=3*np.diff(np.array(c),axis=0)
    def speed(t):
        x,y=(1-t)**2*v[0]+2*t*(1-t)*v[1]+t*t*v[2]
        return math.hypot(x,y)
    def rec(a,b,left,mid,right,e,depth):
        m=(a+b)/2
        u,w=speed((a+m)/2),speed((m+b)/2)
        s=(b-a)*(left+4*mid+right)/6
        h=(b-a)*(left+4*u+2*mid+4*w+right)/12
        if abs(h-s)<15*e:return h+(h-s)/15
        if not depth: raise ValueError('Length integration')
        return rec(a,m,left,u,mid,e/2,depth-1)+rec(m,b,mid,w,right,e/2,depth-1)
    return rec(0,1,speed(0),speed(.5),speed(1),eps,20)

def edge_samples(g,ring,s,threshold=145):
    """Recover threshold crossings limited to 40–60% of local contrast along normals, within two pixels."""
    a=np.array(ring)*s
    # Expand chain runs for evenly spaced local tangents.
    diff=np.roll(a,-1,axis=0)-a
    counts=np.maximum(1,np.rint(abs(diff).max(axis=1)).astype(int))
    idx=np.repeat(np.arange(len(a)),counts)
    fraction=(np.arange(len(idx))-(np.cumsum(counts)-counts)[idx])/counts[idx]
    pts=a[idx]+fraction[:,None]*diff[idx]
    if len(pts)<16 or len(pts)>32000:return ring
    v=np.roll(pts,-3,axis=0)-np.roll(pts,3,axis=0)
    normal=np.stack([-v[:,1],v[:,0]],1)/np.maximum(1,np.linalg.norm(v,axis=1))[:,None]
    samples=pts[:,None,:]+normal[:,None,:]*np.array([-2,-1,0,1,2])[None,:,None]
    light=cv.remap(g,samples.astype('f'),None,cv.INTER_LINEAR).astype(float)
    a1,b,c,d,e=light.T
    half=np.clip(threshold,e+.4*(a1-e),e+.6*(a1-e))
    delta=np.where(c>half,(c-half)/np.maximum(c-d,1),(c-half)/np.maximum(b-c,1))
    delta=np.where(d>half,1+(d-half)/np.maximum(d-e,1),delta)
    delta=np.where(b<half,-1+(b-half)/np.maximum(a1-b,1),delta)
    valid=(a1-e>60)&(abs(delta)<=1.8)
    pts+=normal*np.where(valid,delta,0)[:,None]
    # Reject isolated gradient outliers on locally straight spans.
    avg=(np.roll(pts,-1,axis=0)+np.roll(pts,1,axis=0))/2
    d=np.linalg.norm(pts-avg,axis=1)
    pts+=np.where((d<.6)[:,None],.55*(avg-pts),0)
    # Drop only sub-hundredth millimetre collinear detail.
    return (cv.approxPolyDP((pts/s).astype('f'),.008,True).reshape(-1,2)).tolist()

def line_nodes(ring):
    return [dict(k='L',p=list(v)) for v in ring]

def basis(u,k):
    t=u[:,None]
    if k=='C':
        return np.hstack([(1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3])
    # Cox-de Boor basis for knots [0,0,0,0,.5,1,1,1,1].
    knots=[0]*4+[.5]+[1]*4
    N=((t>=knots[:-1])&(t<knots[1:])).astype(float)
    for d in range(1,4):
        m=np.zeros((len(t),N.shape[1]-1))
        for i in range(m.shape[1]):
            l,r=knots[i+d]-knots[i],knots[i+d+1]-knots[i+1]
            if l:m[:,i]+=(u-knots[i])/l*N[:,i]
            if r:m[:,i]+=(knots[i+d+1]-u)/r*N[:,i+1]
        N=m
    N[-1,-1]=1
    return N

def candidate(a,t):
    p,q=a[0],a[-1]
    v=q-p
    length=np.linalg.norm(v)
    if length<1e-8:return None
    proj=np.clip(((a-p)@v)/(length*length),0,1)
    distances=np.linalg.norm(a-p-proj[:,None]*v,axis=1)
    node=dict(k='L',p=p.tolist())
    if max(distances)<=t and np.all(np.diff(proj)*length>=-t):return node
    if len(a)<7 or length<4:return None
    normal=np.array([-v[1],v[0]])/length
    mid=(p+q)/2
    z=(a-mid)@normal
    c=((np.sum((a-mid)**2,axis=1)-length**2/4)@z)/(2*(z@z)+1e-15)
    center=mid+normal*c
    r=np.linalg.norm(center-p)
    theta=np.unwrap(np.arctan2(*(a-center).T[::-1]))
    sweep=theta[-1]-theta[0]
    if (.1<abs(sweep)<=math.pi and np.max(abs(np.linalg.norm(a-center,axis=1)-r))<=t
          and np.min(np.diff(theta)*np.sign(sweep)*r)>=-t):
        return dict(node,k='A',b=math.tan(sweep/4))
    u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]
    u/=u[-1]
    for kind in ['C','B']:
        if kind=='B' and len(a)<16:continue
        m=basis(u,kind)
        controls=np.linalg.lstsq(m[:,1:-1],a-m[:,0:1]*p-m[:, -1:]*q,rcond=None)[0]
        model=m@np.vstack([p,controls,q])
        if np.max(np.linalg.norm(model-a,axis=1))<=t:
            return dict(node,k=kind,**dict(zip('cde',controls.tolist())))
    return None

def corner_fits(path,pts,limit):
    # Only refine existing turns with two short, independently straight supports.
    # Never extend an occluded path or replace a curve with a corner.
    if len(path)<3:return
    index={tuple(v):i for i,v in enumerate(pts)}
    def support(j,step):
        piece=pts[(j+step*np.arange(min(150,len(pts))))%len(pts)]
        dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(piece,axis=0),axis=1))]
        if dist[-1]<10:return
        cloud=np.stack([np.interp(np.arange(2.5,min(25,dist[-1]),.25),dist,row) for row in piece.T],axis=1)
        # Increase support on long straight edges, stop at a change in direction.
        while len(cloud)>30:
            center=cloud.mean(axis=0)
            test=np.linalg.svd(cloud-center,full_matrices=False)[2][-1]
            if np.max(abs((cloud-center)@test))<.28:break
            cloud=cloud[:-4]
        center=cloud.mean(axis=0)
        normal=np.linalg.svd(cloud-center,full_matrices=False)[2][-1]
        if np.max(abs((cloud-center)@normal))>.28:return
        return normal,center@normal
    start=max(range(len(path)),key=lambda i:np.linalg.norm(np.subtract(path[i]["p"],path[i-1]["p"])))
    path[:]=path[start:]+path[:start]
    discard=set()
    for i,n in enumerate(path):
        if not n.get('corner') or n.get('protected'):continue
        if i in discard:continue
        j=index[tuple(n['p'])]
        a,b=support(j,1),support(j,-1)
        if not a or not b or abs(a[0]@b[0])>.85:continue
        axes,rhs=zip(a,b)
        point=np.linalg.solve(axes,rhs)
        nxt=path[(i+1)%len(path)]
        if (n['k']=='L' and nxt.get('corner') and not nxt.get('protected') and i+1<len(path) and len(path)-len(discard)>3
                and np.linalg.norm(np.subtract(n['p'],nxt['p']))<limit*2):
            # A rounded pixel corner may have two adjacent same-sign turns.
            u,v,w,z=np.array([path[i-1]['p'],n['p'],nxt['p'],path[(i+2)%len(path)]['p']])
            cross=lambda x,y:x[0]*y[1]-x[1]*y[0]
            if cross(v-u,w-v)*cross(w-v,z-w)>0 and np.min(np.linalg.norm(pts-point,axis=1))<=limit:
                n.update(nxt)
                n['p']=point.tolist()
                discard.add(i+1)
                continue
        delta=point-pts[j]
        shift=np.linalg.norm(delta)
        if shift<=limit:n['p']=point.tolist()
        elif shift<=1.5*limit:
            # Project the nearest line-supported turn onto the tolerance disk.
            n['p']=(pts[j]+delta*(limit/shift)).tolist()
            n['limited']=True
    path[:]=[n for i,n in enumerate(path) if i not in discard]

def fit_path(ring,t,limit,locks=()):
    pts=np.array(ring)
    coarse=cv.approxPolyDP(pts.astype('f'),max(.5,1.2*t),True).reshape(-1,2)
    if len(coarse)<3: return line_nodes(ring)
    v=coarse-np.roll(coarse,1,axis=0)
    unit=v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-9)
    turns=(unit*np.roll(unit,-1,axis=0)).sum(axis=1)
    index={tuple(p):i for i,p in enumerate(pts.astype('f'))}
    anchors=sorted(index[tuple(p)] for p,z in zip(coarse,turns) if z<.84)
    locked={i for i,p in enumerate(ring) if tuple(p) in locks}
    anchors=sorted(locked.union(anchors))
    if len(anchors)<3:anchors=sorted(set(anchors+[i*len(pts)//4 for i in range(4)]))
    def split(a,depth=0):
        n=candidate(a,t)
        if n:return [n]
        if len(a)<=2 or depth>15:return line_nodes(a[:-1])
        i=len(a)//2
        return split(a[:i+1],depth+1)+split(a[i:],depth+1)
    sharp={index[tuple(p)] for p,z in zip(coarse,turns) if z<.84}
    path=[]
    for i,start in enumerate(anchors):
        end=anchors[(i+1)%len(anchors)]
        group=pts[start:end+1] if end>start else np.vstack([pts[start:],pts[:end+1]])
        nodes=split(group)
        nodes[0]['corner']=start in sharp or start in locked
        if start in locked:nodes[0]['protected']=True
        path.extend(nodes)
    corner_fits(path,pts,limit)
    # Re-evaluate after corner localization. A moved endpoint can invalidate
    # the controls of a short arc or cubic. Use a line only on supported runs.
    corners=[i for i,n in enumerate(path) if n.get('corner')]
    if len(corners)<3 or len(corners)>256:return path
    result=[]
    for i,start in enumerate(corners):
        end=corners[(i+1)%len(corners)]
        sub=path[start:end] if start<end else path[start:]+path[:end]
        p,q=np.array([path[start]['p'],path[end]['p']])
        v=q-p
        length=np.linalg.norm(v)
        if length>3:
            left,right=[np.argmin(np.linalg.norm(pts-x,axis=1)) for x in (p,q)]
            group=pts[left:right+1] if left<right else np.vstack([pts[left:],pts[:right+1]])
            proj=np.clip((group-p)@v/length,0,length)
            err=np.linalg.norm(group-p-proj[:,None]*v/length,axis=1)
            if (np.max(err)<=limit and np.mean(err**2)**.5<=.28 and
                    np.min(np.diff(proj))>=-limit):
                sub=[dict(k='L',p=p.tolist(),corner=True)]
        result.extend(sub)
    return result

def reconstruct(raw,t,features=()):
    if not 0<=t<=5:raise ValueError('Tolerance')
    # Reserve flattening error separately; verify both directions against each raw ring.
    paths=[]
    flat=[]
    fallback=[]
    locks={tuple(v) for f in features for v in f.get('vertices',[])}
    for i,r in enumerate(raw):
        small_hole=i and min(np.ptp(r,axis=0))<=14
        path=(fit_path(r,min(.36,t*.85),min(.92,t*.95),locks if not i else ())
              if t>=.05 and not small_hole else line_nodes(r))
        try:
            ring=flatten(path)
            error=hausdorff_distance(LineString(r+[r[0]]),LineString(ring+[ring[0]]),densify=.25)
            if error>max(0,t-.02):raise ValueError('Fit')
        except ValueError:
            fallback.append(i)
            ring,path=r,line_nodes(r)
        paths.append(path)
        flat.append(ring)
    if not Polygon(flat[0],flat[1:]).is_valid:
        return dict(paths=[line_nodes(r) for r in raw],rings=raw,fallback=list(range(len(raw))))
    return dict(paths=paths,rings=flat,fallback=fallback)
