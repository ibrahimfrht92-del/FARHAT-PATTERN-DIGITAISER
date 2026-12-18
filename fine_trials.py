"""Independent, deterministic mm controls. The scoring code never supplies landmarks to the tracer."""
import argparse
import hashlib
import json
import time
try:
    import resource
except ImportError:
    resource=None
import numpy as np
import cv2 as cv
from shapely.geometry import LineString, MultiLineString, Polygon, Point, box
from shapely import hausdorff_distance, line_merge
from calibration import rectify
from geometry import segment

LEVELS=(3600,4800,6200)
WIDTHS=(1.,1.5,2.,3.,4.,6.,8.,12.)
TARGET=1.0

def project(p,H):
    return cv.perspectiveTransform(np.asarray(p,float).reshape(-1,1,2),H).reshape(-1,2)

def camera(n,phase):
    # Planar pinhole camera. Two axes tilt and in-plane rotation change with trial.
    angles=[(.14,-.12,.05),(-.12,.08,-.16),(.07,.13,.26),(-.09,-.09,-.27),
            (.08,-.08,1.51),(-.07,-.14,1.71),(.16,.12,-1.56),(-.12,.06,3.03)]
    R=cv.Rodrigues(np.array(angles[phase]))[0]
    K=np.array([[n,0,n/2+.31*phase],[0,n,n/2-.23*phase],[0,0,1.]])
    return K@np.column_stack([R[:,:2],np.array([0,0,2050])-R[:,:2]@[750,750]])

def binary(width,positive=True):
    """V1-style binary paper raster. The original independent audit pixel data are unavailable."""
    g=cv.resize(cv.imread('tests/target.png',0),(4500,4500))
    x=750
    side=[[125,500],[x-width/2,500],[x,510],[x+width/2,500],[1375,500],[1375,1000],[125,1000]]
    if positive:
        cv.fillPoly(g,[np.rint(np.array(side)*3).astype('i')],220)
    else:
        cv.rectangle(g,(375,1500),(4125,3000),220,-1)
        cv.fillPoly(g,[np.rint(np.array(side[1:4])*3).astype('i')],47)
    cv.circle(g,(900,2100),12,47,-1)
    return g,side

def fixture(n,width,positive=True):
    H=camera(n,0)
    g,side=binary(width,positive)
    x=750
    im=cv.warpPerspective(g,H@np.diag([1/3,1/3,1]),(n,n),borderValue=80)
    return im,H,[('v',x,500,width),('hole',300,700,8)],side

def rectangle(im,H,outer):
    # Hard fill only fully covered pixels. Sample all border pixels using
    # the exact inverse projection, including the four outer corners.
    quad=np.rint(project(outer,H)*256).astype('i')
    cv.fillPoly(im,[quad],220,shift=8)
    strip=np.zeros_like(im)
    cv.polylines(strip,[quad],True,1,4,shift=8)
    row,col=np.nonzero(strip)
    inv=np.linalg.inv(H)
    count=np.zeros_like(col)
    for ox in (np.arange(8)+.5)/8-.5:
        for oy in (np.arange(8)+.5)/8-.5:
            u,v=col+ox,row+oy
            den=u*inv[2,0]+v*inv[2,1]+inv[2,2]
            X=(u*inv[0,0]+v*inv[0,1]+inv[0,2])/den
            Y=(u*inv[1,0]+v*inv[1,1]+inv[1,2])/den
            count+=(X>=125)&(X<=1375)&(Y>=500)&(Y<=1000)
    im[row,col]=np.rint(47+173*count/64)

def analytic(n,phase,widths=WIDTHS,single=None):
    """Rasterize directly in the sensor plane with 8x8 subpixel coverage in feature ROIs."""
    H=camera(n,phase)
    board=cv.imread('tests/target.png',0)
    im=cv.warpPerspective(board,H@np.diag([.5,.5,1]),(n,n),borderValue=80)
    outer=[[125,500],[1375,500],[1375,1000],[125,1000]]
    rectangle(im,H,outer)
    inv=np.linalg.inv(H)
    specs=[]
    for kind,x0,y0 in [('v',200,500),('slot',825,500),('acute',200,1000),('hole',200,680)]:
        if single and kind not in ('v','hole'):continue
        j0=(2*phase+phase//4)%len(widths)
        sizes=([single if kind=='v' else 8] if single else
               widths[j0:]+widths[:j0])
        for j,w in enumerate(sizes):
            x=x0+(72 if kind!='hole' else 135)*j+.19*phase
            y=y0
            if single:x,y=(750,500) if kind=='v' else (300,700)
            specs.append((kind,x,y,w))
            roi=project([[x+dx,y+dy] for dx in (-15,15) for dy in (-15,20)],H)
            a,b=np.floor(roi.min(axis=0)).astype(int)
            c,d=np.ceil(roi.max(axis=0)).astype(int)
            col,row=np.meshgrid(np.arange(a,c),np.arange(b,d))
            count=np.zeros_like(col)
            for ox in (np.arange(8)+.5)/8-.5:
                for oy in (np.arange(8)+.5)/8-.5:
                    u,v=col+ox,row+oy
                    den=u*inv[2,0]+v*inv[2,1]+inv[2,2]
                    X=(u*inv[0,0]+v*inv[0,1]+inv[0,2])/den-x
                    Y=(u*inv[1,0]+v*inv[1,1]+inv[1,2])/den-y
                    if kind=='hole':paper=X*X+Y*Y>(w/2)**2
                    elif kind=='slot':paper=(Y>=0)&((abs(X)>w/2)|(Y>=10))
                    else:
                        inside=Y<10*(1-2*abs(X)/w)
                        paper=((Y<0)|inside) if kind=='acute' else ((Y>=0)&~inside)
                    count+=paper
            im[b:d,a:c]=np.rint(47+173*count/64)
    im=cv.GaussianBlur(im,(5,5),.55)
    rng=np.random.default_rng(381+phase)
    for j in range(0,n,128):
        band=im[j:j+128]
        band[:]=np.clip(band.astype('i')+rng.integers(-2,3,band.shape,dtype='int16'),0,255)
    if single:
        outer[1:1]=[[750-single/2,500],[750,510],[750+single/2,500]]
    return im,H,specs,outer if single else None

def local_sampling(H,x,y):
    q=project([[x+.5,y],[x-.5,y],[x,y+.5],[x,y-.5]],H)
    return float(np.linalg.svd([q[0]-q[1],q[2]-q[3]],compute_uv=False).min())

def score(rings,spec):
    kind,x,y,w=spec
    if kind=='hole':
        candidates=[]
        for ring in rings[1:]:
            p=LineString(ring+[ring[0]])
            if p.centroid.distance(Point(x,y))<5:candidates.append(p)
        if len(candidates)!=1:return dict(missing=True)
        p=candidates[0]
        lo,top,hi,bottom=p.bounds
        return dict(diameter_error=max(abs(hi-lo-w),abs(bottom-top-w)),
                    center=p.centroid.distance(Point(x,y)),boundary=float(hausdorff_distance(
                        p,Point(x,y).buffer(w/2,quad_segs=90).boundary,densify=.125)))
    # Clip at the same two stations on the actual and nominal adjacent edge.
    outline=LineString(rings[0]+[rings[0][0]])
    local=outline.intersection(box(x-13,y-4,x+13,y+15))
    if local.geom_type=='MultiLineString':local=line_merge(local)
    if local.geom_type!='LineString' or local.is_empty:return dict(missing=True)
    p=np.asarray(local.coords)-[x,y]
    if p[0,0]>p[-1,0]:p=p[::-1]
    if min(-p[0,0],p[-1,0])<12.99:return dict(missing=True)
    # Measure depth from interpolated lips, allowing for homography tilt.
    t=p[:,1]-np.interp(p[:,0],p[[0,-1],0],p[[0,-1],1])
    depth=float(t.max())
    if depth<1:return dict(missing=True,depth=depth)
    tip=p[np.argmax(t)]
    if kind=='slot':
        # Intersect both walls just above the floor. An uneven floor
        # otherwise biases the centre estimate toward its deepest corner.
        h=depth-.5
        i=np.where((t[:-1]>h)!=(t[1:]>h))[0]
        if len(i)!=2:return dict(missing=True,depth=depth)
        u=p[i,0]+(p[i+1,0]-p[i,0])*(h-t[i])/(t[i+1]-t[i])
        tip=np.array([u.mean(),p[np.argmax(t),1]])
    ideal=[(-13,0),(-w/2,0)]+([(-w/2,10),(w/2,10)] if kind=='slot' else [(0,10)])+[(w/2,0),(13,0)]
    # Estimate opening at zero depth from observed widths in the first 0.5–3 mm.
    spans=[]
    for h in np.linspace(.5,min(3,depth*.65),12):
        i=np.where((t[:-1]>h)!=(t[1:]>h))[0]
        if len(i)!=2: continue
        u=p[i,0]+(p[i+1,0]-p[i,0])*(h-t[i])/(t[i+1]-t[i])
        spans.append((h,u[1]-u[0]))
    if len(spans)<6:return dict(missing=True,depth=depth)
    opening=float(np.polyfit(*np.array(spans).T,1)[1])
    return dict(depth=depth,depth_error=abs(depth-10),tip=float(np.linalg.norm(tip-[0,10])),
                opening=opening,opening_error=abs(opening-w),
                boundary=float(hausdorff_distance(LineString(p),LineString(ideal),densify=.125)))

def passed(m):
    return not m.get('missing') and all(m[k]<=TARGET for k in m if k not in ('depth','opening'))

def run(n,phase=0,legacy=None,positive=True,direct=False,small=False):
    if small:im,H,specs,outer=analytic(n,phase,widths=(.5,.75))
    elif direct or legacy is None:im,H,specs,outer=analytic(n,phase,single=legacy)
    else:im,H,specs,outer=fixture(n,legacy,positive)
    case=dict(n=n,phase=phase,fixture='small' if small else 'direct' if direct else 'sensor' if not outer else 'fill' if positive else 'cut',
              sha=hashlib.sha256(im).hexdigest(),requested=legacy)
    try:
        start=time.perf_counter()
        g,r,_=rectify(im)
        parts=segment(g,r)
        if len(parts)!=1:raise ValueError('component count '+str(len(parts)))
        a=parts[0]
        case.update(seconds=time.perf_counter()-start,check=r['check_max'],raster=r['px_mm'],
                    warnings=a.get('fine_features',[]),holes=len(a['rings'])-1)
        if outer:
            truth=LineString(outer+[outer[0]])
            case['whole']={k:float(hausdorff_distance(LineString(a[k][0]+[a[k][0][0]]),truth,densify=.125))
                           for k in ('extracted','raw','rings')}
            full=Polygon(outer).difference(Point(300,700).buffer(4,quad_segs=90)).boundary
            case['boundary_all']={k:float(hausdorff_distance(MultiLineString([b+[b[0]] for b in a[k]]),full,densify=.125))
                                  for k in ('extracted','raw','rings')}
        case['rows']=[]
        for spec in specs:
            k,x,y,w=spec
            row=dict(kind=k,width=w,x=x,y=y,local=local_sampling(H,x,y))
            for key in ('extracted','raw','rings'):
                row[key]=score(a[key],spec)
            row['pass']=passed(row['rings'])
            case['rows'].append(row)
        case['pass']=(all(q['pass'] for q in case['rows']) and
                      case['holes']==sum(q[0]=='hole' for q in specs) and
                      (not outer or case['boundary_all']['rings']<=TARGET))
    except ValueError as e:
        case['error']=str(e)
    if resource:case['peak_KiB']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return case

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('suite',choices=['sensor','fill','cut','direct','small'])
    parser.add_argument('--levels',type=int,nargs='+',default=LEVELS)
    parser.add_argument('--phases',type=int,nargs='+',default=range(8))
    args=parser.parse_args()
    for n in args.levels:
        for j in (args.phases if args.suite in ('sensor','small') else [2,4,8,12]):
            case=run(n,j,small=args.suite=='small') if args.suite in ('sensor','small') else run(n,legacy=j,positive=args.suite=='fill',direct=args.suite=='direct')
            print(json.dumps(case,allow_nan=False),flush=True)
