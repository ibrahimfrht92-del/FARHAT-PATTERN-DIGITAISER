import cv2 as cv,numpy as np, json
from sampling import sampling,match
from drawing import box,render
cv.setNumThreads(2)
A=cv.aruco
D=A.getPredefinedDictionary(A.DICT_4X4_50)
centers=[(60,60),(520,60),(980,60),(1440,60),(1440,520),(1440,980),(1440,1440),(980,1440),(520,1440),(60,1440),(60,980),(60,520)]
default=dict(size=72,centers=centers,width=1500,height=1500,measured={},references='',deviations='')
checks={1,4,7,10}

def corners(b,actual=True):
    side=float(b['size'])
    if not 36<=side<=78 or len(b['centers'])!=12: raise ValueError('Board layout')
    pts=np.array(b['centers'],float)
    if pts.shape!=(12,2) or not np.all((pts>=60)&(pts<=1440)) or any(min(x,y,1500-x,1500-y)>60 for x,y in pts): raise ValueError('Marker position')
    if any(np.linalg.norm(x-y)<150 for i,x in enumerate(pts) for y in pts[:i]): raise ValueError('Marker spacing')
    p=pts[:,None,:]+side/2*np.array([[-1,-1],[1,-1],[1,1],[-1,1]])
    if actual:
        scale=np.array([b['width'],b['height']],float)/1500
        if not np.all((scale>.95)&(scale<1.05)): raise ValueError('Check measured dimensions')
        p*=scale
        for k,v in b['measured'].items():
            if np.shape(v)!=(4,2) or not np.all(np.abs(p[int(k)]-v)<20): raise ValueError('Measured corners')
            p[int(k)]=v
    return p

def board(b,fmt):
    pts=corners(b,False)
    if fmt=='json':
        return json.dumps(dict(b,nominal=pts.tolist(),physical=corners(b).tolist(),holdout=sorted(checks),dictionary='DICT_4X4_50',origin='top left mm')).encode()
    a=[box(0,0,1500,1500,'#223340')]
    for n in range(0,1501,10):
        t=.45 if n%100==0 else .2
        a.extend([box(n,0,t,1500,'#516372'),box(0,n,1500,t,'#516372')])
        if n%100==0:
            for pt in [(min(n+1,1485),10),(2,max(7,n-2))]:
                a.append(('axes','#68717a',0,[pt],False,str(n)))
    for i,q in enumerate(pts):
        x,y=q[0]
        u=b['size']/6
        a.append(box(x-u,y-u,8*u,8*u,'#ffffff'))
        for r,c in np.argwhere(A.generateImageMarker(D,i,6)==0):
            a.append(box(x+c*u,y+r*u,u+.001,u+.001,'#000000'))
    return render(a,1500,1500,fmt)

def detect(gray):
    opts=A.DetectorParameters()
    opts.minMarkerDistanceRate=.02
    opts.adaptiveThreshWinSizeMin=opts.adaptiveThreshWinSizeMax=61
    opts.cornerRefinementMethod=A.CORNER_REFINE_SUBPIX
    qs,ids,_=A.ArucoDetector(D,opts).detectMarkers(gray)
    found={}
    for q,i in zip(qs,[] if ids is None else ids.flatten()):
        if i>=12: continue
        if int(i) in found: raise ValueError('Duplicate marker')
        found[int(i)]=q.reshape(4,2)
    return found

def camera(images,b):
    obj,img=[],[]
    pts=corners(b)
    shape=None
    for gray in images:
        if shape and gray.shape!=shape: raise ValueError('Camera resolution')
        shape=gray.shape
        f=detect(gray)
        if len(f)<7: continue
        p=np.vstack([pts[i] for i in f])
        obj.append(np.c_[p,np.zeros(len(p))].astype('f'))
        img.append(np.vstack(list(f.values())))
    if len(img)<8: raise ValueError('Need 8 views with 7 markers each')
    rms,K,d,r,_=cv.calibrateCamera(obj,img,shape[::-1],None,None)
    normals=np.array([cv.Rodrigues(x)[0][:,2] for x in r])
    if not rms<=1 or min(np.ptp(normals[:,:2],axis=0))<.25: raise ValueError('Camera RMS or insufficient tilt')
    return dict(K=K.tolist(),dist=d.tolist(),rms_px=rms,shape=shape,views=len(img),target=b)

def rectify(gray,b=default,profile=None,identity=None):
    matched=False
    if profile:
        if list(gray.shape)!=list(profile['shape']): raise ValueError('Camera resolution')
        matched=match(profile,identity or {})
        if 'target' in profile and not np.allclose(corners(profile['target']),corners(b)):
            raise ValueError('Camera target changed. Recalibrate.')
        if profile.get('rms_px',0)>1: raise ValueError('Camera profile RMS exceeds 1 px')
        gray=cv.undistort(gray,np.array(profile['K']),np.array(profile['dist']))
    f=detect(gray)
    train=sorted(f.keys()-checks)
    held=sorted(f.keys()&checks)
    if len(train)<5 or len(held)<3: raise ValueError('Insufficient markers')
    pts=corners(b)
    src=np.vstack([f[i] for i in train])
    dst=np.vstack(pts[train])
    H,ok=cv.findHomography(src,dst,cv.RANSAC,1.5)
    if H is None or ok.mean()<.85: raise ValueError('Unstable fit')
    coverage=cv.contourArea(cv.convexHull(dst[ok.ravel()>0].astype('f')))/(b["width"]*b["height"])
    def project(p,h): return cv.perspectiveTransform(np.array([p],float),h)[0]
    errors={i:np.linalg.norm(project(q,H)-pts[i],axis=1) for i,q in f.items()}
    test=np.hstack([errors[i] for i in held])
    if coverage<.72 or test.max()>1 or max(map(max,errors.values()))>1: raise ValueError('Coverage or residual limit')
    w,h=b['width'],b['height']
    frame=project([[0,0],[w,0],[w,h],[0,h]],np.linalg.inv(H))
    if not cv.isContourConvex(frame.astype('f')) or np.any(frame < -2) or np.any(frame>np.array(gray.shape[::-1])+2): raise ValueError('Board clipped')
    spatial=sampling(H,w,h,profile)
    scale=float(np.ceil(spatial['maximum']*100)/100)
    warnings=[]
    if spatial['half_pixel_mm']>.4:warnings.append('sampling')
    if max(map(max,errors.values()))>.3:warnings.append('residual')
    if profile and profile.get('rms_px',0)/spatial['minimum']>.3:warnings.append('profile_rms')
    if not matched:warnings.append('identity')
    if len(held)<4:warnings.append('holdout')
    report=dict(sampling=spatial,warnings=warnings,identity=identity,identity_match=matched,board=b,profile=profile,H=H.tolist(),px_mm=float(scale),coverage=coverage,board_fraction=cv.contourArea(frame.astype('f'))/gray.size,detected={i:q.tolist() for i,q in f.items()},residual_mm={i:v.tolist() for i,v in errors.items()},held=held,check_mae=float(test.mean()),check_rms=float(np.mean(test**2)**.5),check_max=float(test.max()),fit_rms=float(np.mean(np.hstack([errors[i] for i in train])**2)**.5))
    return cv.warpPerspective(gray,np.diag([scale,scale,1])@H,(round(w*scale),round(h*scale))),report,gray

if __name__=='__main__':
    for fmt in ('json','pdf','svg'):
        with open('releases/proposal/board.'+fmt,'wb') as file: file.write(board(default,fmt))
