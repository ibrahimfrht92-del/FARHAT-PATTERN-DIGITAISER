"""Local metrology of narrow interruptions on a supported straight edge.

Work on the calibrated grey samples, not a new binary opening or closing.
The binary chain only proposes where to look. Dimensions and sample positions
are expressed in mm. This module does not receive any nominal feature sizes.
"""
import math
import numpy as np
import cv2 as cv
from shapely.geometry import Polygon, LineString
from shapely import hausdorff_distance

def local_rate(report,p):
    """Lower singular value near p, independent of the output raster rate."""
    if 'H' not in report:return float(report['px_mm'])
    H=np.linalg.inv(np.array(report['H']))
    # Use the four surrounding grid values conservatively if lens correction is active.
    if report.get('profile'):
        field=report['sampling']['map']
        i,j=np.clip((np.array(p)*16/[report['board']['width'],report['board']['height']]).astype(int),0,15)
        return float(np.min(np.array(field)[j:j+2,i:i+2]))
    d=np.eye(2)*.5
    a=cv.perspectiveTransform(np.vstack([p+d,p-d])[None],H)[0]
    return float(np.linalg.svd(a[:2]-a[2:],compute_uv=False).min())

def proposals(ring,s):
    """Locate two long, collinear flanks separated by a local excursion."""
    points=np.array(ring)
    z=cv.approxPolyDP(points.astype('f'),max(.68,1.8/s),True).reshape(-1,2).astype(float)
    if len(z)<6:return
    v=np.roll(z,-1,axis=0)-z
    lengths=np.linalg.norm(v,axis=1)
    dirs=v/np.maximum(lengths[:,None],1e-9)
    # Simplified chains can include a short step on a long straight support.
    # Merge only same-direction support spans in the proposal, never in the trace.
    keep=np.sum(dirs*np.roll(dirs,1,axis=0),axis=1)<.935
    z=z[keep]
    if len(z)<6:return
    v=np.roll(z,-1,axis=0)-z
    lengths=np.linalg.norm(v,axis=1)
    dirs=v/np.maximum(lengths[:,None],1e-9)
    for i in np.where(lengths>=10)[0]:
        if np.abs(dirs[i]@dirs[(i+1)%len(z)])>.95:continue
        for jump in range(3,min(len(z),12)):
            j=(i+jump)%len(z)
            if lengths[j]<10 or dirs[i]@dirs[j]<.984:continue
            along=dirs[i]+dirs[j]
            along/=np.linalg.norm(along)
            outward=np.array([-along[1],along[0]])
            start,end=z[(i+1)%len(z)],z[j]
            w=(end-start)@along
            if not .25<w<19 or abs((end-start)@outward)>1.6:continue
            mid=(start+end)/2
            inside=z[(i+np.arange(2,jump))%len(z)]-mid
            height=inside@outward
            sign=np.sign(height[np.argmax(abs(height))])
            depth=float(max(abs(height)))
            if not 1.6<=depth<=30 or depth<w*.4 or min(sign*height)<-1:continue
            if max(abs(inside@along))>w/2+1.5:continue
            yield mid,along,outward*sign,w,depth,sign
            break

def sample(g,s,c,u,v,x,y):
    coord=c+np.asarray(x)[...,None]*u+np.asarray(y)[...,None]*v
    return cv.remap(g,(coord*s).astype('f'),None,cv.INTER_LINEAR).astype(float)

def fit_base(g,s,c,u,v,w,sign):
    # Estimate a half-contrast baseline on BOTH untouched sides.
    side=w/2+np.linspace(2,9,16)
    xs=np.r_[-side,side]
    ys=np.linspace(-3.5,3.5,57)
    grey=sample(g,s,c,u,v,xs,ys[:,None])
    a,b=np.median(grey[:5],axis=0),np.median(grey[-5:],axis=0)
    if np.min(sign*(a-b))<55:return
    light=(grey-b)/(a-b)
    cross=np.where(light<.5,np.arange(len(ys))[:,None],len(ys)).min(axis=0)
    if cross.min()<2 or cross.max()>=len(ys)-1:return
    j=np.arange(len(xs))
    f=light[cross-1,j]
    hits=ys[cross-1]+(ys[1]-ys[0])*(f-.5)/(f-light[cross,j])
    skew,offset=np.polyfit(xs,hits,1)
    if abs(skew)>.12 or np.max(abs(hits-offset-skew*xs))>.48:return
    return (c+v*offset,(u+skew*v)/math.hypot(1,skew),(v-skew*u)/math.hypot(1,skew),
            float(np.median(a)),float(np.median(b)))

def section(g,s,frame,rate,w,depth):
    """Integrate transverse contrast and localize the last continuous return.

    Integrating the normalized signal retains partially covered detector
    pixels. Suppress row-wise background variation using the outside strips.
    Do not jump gaps. Reject inconsistent or multi-peaked sections.
    """
    c,u,v,mark,bg=frame
    step=.2/s
    x=np.arange(-w/2-3.5,w/2+3.5,step)
    y=np.arange(0,min(45,depth+max(12,2*depth)),step)
    grey=sample(g,s,c,u,v,x,y[:,None])
    ref=np.median(grey[:,abs(x)>w/2+2],axis=1)
    contrast=(mark-ref)/(mark-bg)
    if np.percentile(contrast[round(1/step):],10)<.55:return None
    signal=np.clip((grey-ref[:,None])/np.where(abs(mark-ref)>35,mark-ref,mark-bg)[:,None],0,1)
    noise=np.percentile(signal[:,abs(x)>w/2+2],95)
    if noise>.16:return None
    signal[signal<max(.018,noise*1.2)]=0
    peak=signal.max(axis=1)
    start=max(1,round(.98/rate/step))
    low=max(.085,noise*2)
    stop=np.flatnonzero(peak[start:]<low)
    if not len(stop):return None
    stop=int(stop[0])+start
    if stop<=start+5 or peak[start:stop].max()<.4:return None
    # Detect a disconnected dark/bright return immediately beyond the tip.
    gap=bool(np.any(peak[stop:stop+int(2/step)]>.35))
    if gap:return None
    tail=float(y[stop-1])
    mass=signal.sum(axis=1)*step
    if abs(tail-depth)>max(12,2*depth) or tail<1.5:return None
    # A wide, flat floor blurs all columns together. Exclude that transition
    # from the side fit only when the section still has a broad return there.
    # For an acute tip the last faint samples constrain the taper itself.
    guard=3.2 if np.interp(tail-1.8/rate,y,mass)>.65*np.interp(1.8/rate,y,mass) else 2.4
    support=(y>=max(.8,1.8/rate))&(y<tail-max(.8,guard/rate))&(peak>.18)
    if support.sum()<6:return None
    rows=signal[support]
    if np.max(rows[:,abs(x)>w/2+1.9])>.28:return None
    centers=rows@x/rows.sum(axis=1)
    positions=y[support]
    widths=mass[support]
    if np.any(widths<=0):return None
    center_line=np.polyfit(positions,centers,1)
    taper=np.polyfit(positions,widths,1)
    slope,opening=taper
    err=widths-np.polyval(taper,positions)
    offsets=centers-np.polyval(center_line,positions)
    if (max(abs(offsets))>max(.3,.9/rate) or abs(center_line[0])>.22
            or max(abs(err))>max(.46,1.25/rate) or abs(opening-w)>max(3,3/rate)):
        return None
    # Compare to a measured transverse section near the lip, since the
    # simplified candidate can include a long pixel step on one side.
    if abs(np.polyval(taper,positions[0])-widths[0])>max(.32,1.25/rate):return None
    # Exclude split signals (two neighbouring cuts in one search region).
    split=np.cumsum(rows>.45,axis=1)>0
    if np.any((rows<.16)&split&np.maximum.accumulate((rows>.45)[:,::-1],axis=1)[:,::-1]):return None
    terminal=np.polyval(taper,tail)
    if abs(slope)*tail<max(.34,opening*.16) and terminal>.55 and min(peak[support])>.5:
        # A parallel-sided slot has a measured floor at half contrast.
        half=peak[start:stop].max()*.5
        end=np.flatnonzero(peak[start:stop]>=half)
        if not len(end):return None
        j=start+end[-1]
        reach=y[j]+step*(peak[j]-half)/max(peak[j]-peak[j+1],1e-8)
        if (tail-reach)*rate>1.6:return None
        opening=float(np.median(widths))
        # Require a supported flat end. Do not square off a U-shaped return.
        center_end=np.polyval(center_line,reach)
        near_end=abs(x-center_end)<=max(step,.5*opening-1.15/rate)
        if np.sum(near_end)>1:
            ends=signal[start:stop,near_end]
            floor=np.where(ends>ends.max(axis=0)*.5,y[start:stop,None],0).max(axis=0)
            if max(abs(floor-reach))>max(.32,1/rate):return None
        center=np.polyval(center_line,[0,reach])
        local=[[center[0]-opening/2,0],[center[1]-opening/2,reach],
               [center[1]+opening/2,reach],[center[0]+opening/2,0]]
        style='parallel'
    elif slope<-.045 and opening>.35 and abs(terminal)<max(.55,1.5/rate):
        # Tapered sides. Their intersection is usable only inside the observed
        # axial signal. The last supported row is an absolute depth ceiling.
        reach=min(tail,-opening/slope)
        if reach<1.4 or reach<tail-1.8/rate:return None
        # If a biased side fit cuts off measurable contrast retain that return.
        if reach<tail-.5/rate:reach=tail
        center=np.polyval(center_line,[0,reach])
        local=[[center[0]-opening/2,0],[center[1],reach],[center[0]+opening/2,0]]
        style='taper'
    else:return None
    coords=np.array(local)
    world=c+coords[:,0,None]*u+coords[:,1,None]*v
    return world,dict(model=style,depth_mm=float(reach),opening_mm=float(opening),
                      observed_end_mm=tail,width_residual_mm=float(np.max(abs(err))),
                      discontinuous=gap,peak_floor=low)

def replace(ring,frame,vertices,w,depth,s):
    """Substitute only the contiguous measured feature between its two lips."""
    c,u,v=frame[:3]
    p=np.array(ring)
    x=(p-c)@u
    y=(p-c)@v
    inside=(abs(x)<max(w/2,max(abs((vertices-c)@u)))+1.2)&(y>=-1.5)&(y<=depth+2)
    transitions=np.where(inside&~np.roll(inside,1))[0]
    if len(transitions)!=1:return
    a=np.roll(p,-int(transitions[0]),axis=0)
    end=int(inside.sum())
    if end>=len(a)-2 or end<2:return
    if (a[-1]-vertices[0])@u>=0 or (a[end]-vertices[-1])@u<=0:return
    # Existing samples must be explained by the flank or the new profile.
    # The reverse need not hold where binary thresholding lost a faint tip.
    from shapely import points,distance
    support=LineString(np.vstack([a[-1],vertices,a[end]]))
    if max(distance(points(a[:end]),support))>max(.55,1.85/s):return
    return np.vstack([vertices,a[end:]]).tolist()

def holes(g,s,ring,rate):
    """Sample observed radial half-contrast positions. Do not impose a circle."""
    p=np.array(ring)
    center=(p.max(axis=0)+p.min(axis=0))/2
    extent=np.ptp(p,axis=0)
    desc=dict(kind='hole',position=center.tolist(),rate=rate,diameter_mm=float(extent.min()))
    if extent.max()>14 or extent.min()<.62*extent.max():
        return ring,dict(desc,model='inspect')
    angle=np.arange(48)*(math.pi/24)
    direction=np.column_stack((np.cos(angle),np.sin(angle)))
    radius=np.arange(0,extent.max()*.75+2,.18/s)
    pts=center+direction[:,None,:]*radius[None,:,None]
    grey=cv.remap(g,(pts*s).astype('f'),None,cv.INTER_LINEAR).astype(float)
    dark=np.median(grey[:,:2])
    bright=np.median(grey[:,-4:])
    if bright-dark<75 or (extent.min()*rate<2.5):
        return ring,dict(desc,model='inspect')
    mid=(bright+dark)/2
    j=(grey>mid).argmax(axis=1)
    if np.any(np.diff((grey>mid).astype(int),axis=1)<0) or np.any(j<2) or np.any(j>len(radius)-3):return ring,dict(desc,model='inspect')
    a=np.arange(len(j))
    lo=grey[a,j-1]
    r=radius[j-1]+radius[1]*(mid-lo)/(grey[a,j]-lo)
    if np.ptp(r)>.36*extent.max():return ring,dict(desc,model='inspect')
    q=(center+r[:,None]*direction).tolist()
    if hausdorff_distance(Polygon(q).boundary,Polygon(ring).boundary)>2/s:return ring,dict(desc,model='inspect')
    return q,dict(desc,model='radial',diameter_mm=float(np.ptp(q,axis=0).min()))

def fragment(ring,details,s):
    # CCOMP can break a fading tip into a neck and one or more single-pixel
    # islands. Require continuous *greyscale* evidence through the island.
    if min(np.ptp(ring,axis=0))*s>3.1 or max(np.ptp(ring,axis=0))*s>7:return
    island=Polygon(ring)
    for f in details:
        if f['kind']!='cut' or f['model']!='taper':continue
        wedge=Polygon(f['vertices'])
        if (island.intersects(wedge) and wedge.buffer(1.5/s).covers(island)
                and math.dist(f['vertices'][1],island.centroid.coords[0])<f['depth_mm']*.6):
            return f

def faint_marks(g,r,group,threshold):
    """Flag isolated dark marks in paper and bright spurs outside its edge.

    Neither detector creates geometry. Limit processing to the component
    and a narrow strip, and bound the number of warnings on textured paper.
    """
    s=r['px_mm']
    x,y,w,h=cv.boundingRect(group[0])
    radius=max(2,round(1.4*s))
    if min(w,h)<2*radius+1:return []
    pad=math.ceil(7*s)
    x2,y2=x+w+pad,y+h+pad
    x,y=max(x-pad,0),max(y-pad,0)
    band=g[y:y2,x:x2]
    mask=np.zeros_like(band)
    cv.drawContours(mask,group,-1,1,cv.FILLED,offset=(-x,-y))
    kernel=np.ones((2*radius+1,)*2,'uint8')
    # Use a robust noise proxy to avoid treating grain as a field of holes.
    noise=np.median(cv.absdiff(band[::5,:-1:5],band[::5,1::5]))
    interior=cv.erode(band,kernel,borderType=cv.BORDER_CONSTANT,borderValue=0)>threshold
    valleys=cv.morphologyEx(band,cv.MORPH_BLACKHAT,kernel)
    minima=((valleys>max(16,7*noise))&interior&mask).astype('uint8')
    areas,_=cv.findContours(minima,cv.RETR_EXTERNAL,cv.CHAIN_APPROX_SIMPLE)
    del valleys,minima,interior
    flagged=[]
    def add(a,kind):
        pos=(np.mean(a[:,0],axis=0)+[x,y])/s
        flagged.append(dict(kind=kind,model='inspect',position=pos.tolist(),rate=local_rate(r,pos)))
    for a in areas[:64]:add(a,'mark')
    if len(areas)>64:flagged[-1]['additional']=len(areas)-64
    # Outside the original contour look for elongated, locally bright
    # evidence left below threshold. Exclude the normal blurred edge and
    # printed grid (nominal grey 95). Occlusion cannot be ruled out.
    mask.fill(0)
    cv.drawContours(mask,group,0,1,2*pad,offset=(-x,-y))
    exterior=cv.dilate(band,np.ones((3,3),'uint8'))<=threshold
    peaks=cv.morphologyEx(band,cv.MORPH_TOPHAT,kernel)
    # A ridge may fade to the same intensity as the grid. Require a
    # connected seed above grid brightness, then follow its weaker pixels.
    weak=((peaks>max(22,7*noise))&(band>77)&exterior&mask).astype('uint8')
    lobes,_=cv.findContours(weak,cv.RETR_EXTERNAL,cv.CHAIN_APPROX_SIMPLE)
    spurs=[a for a in lobes if max(cv.boundingRect(a)[2:])>=max(2,round(.85*s))
           and band[a[:,0,1],a[:,0,0]].max()>97]
    for a in spurs[:32]:add(a,'spur')
    if len(spurs)>32:flagged[-1]['additional']=len(spurs)-32
    return flagged

def recover(g,r,raw,sub,strokes):
    s=r['px_mm']
    outer=sub[0]
    details=[]
    for c,u,v,w,depth,sign in proposals(raw[0],s):
        rate=local_rate(r,c)
        entry=dict(position=c.tolist(),rate=rate,kind='cut' if sign<0 else 'point',model='inspect')
        frame=fit_base(g,s,c,u,v,w,sign) if not strokes else None
        result=section(g,s,frame,rate,w,depth) if frame is not None else None
        if result:
            vertices,measure=result
            candidate=replace(outer,frame,vertices,w,depth,s)
            if candidate:
                outer=candidate
                entry.update(measure,vertices=vertices.tolist())
        details.append(entry)
    out=[outer]
    for i,ring in enumerate(raw[1:],1):
        owner=fragment(ring,details,s)
        if owner:
            owner.setdefault('fragment_rings',[]).append(i)
            continue
        if min(np.ptp(ring,axis=0))<=14:
            rate=local_rate(r,np.mean(ring,axis=0))
            if strokes:
                out.append(ring)
                details.append(dict(kind='hole',position=np.mean(ring,axis=0).tolist(),rate=rate,model='inspect'))
                continue
            q,entry=holes(g,s,ring,rate)
            details.append(entry)
            out.append(q)
        else:out.append(sub[i])
    for f in details:
        # A sampling warning, never a claim about optical resolution.
        width=f.get('opening_mm',f.get('diameter_mm',0))
        f['limited']=bool(width*f['rate']<5 or (f['kind']!='hole' and
                          (width<4 or f.get('depth_mm',0)>3*width)))
    return out,details
