"""The lower singular value measures the least sampled direction, in source px/mm."""
import cv2 as cv
import numpy as np

def sampling(H,w,h,profile=None):
    inverse=np.linalg.inv(H)
    grid=np.stack(np.meshgrid(np.linspace(0,w,17),np.linspace(0,h,17)),axis=-1).reshape(-1,2)
    def project(points):
        xy=cv.perspectiveTransform(points[None],inverse)[0]
        if profile:
            k=np.array(profile['K'],float)
            xyz=np.c_[xy,np.ones(len(xy))]@np.linalg.inv(k).T
            xy=cv.projectPoints(xyz,np.zeros(3),np.zeros(3),k,np.array(profile['dist'],float))[0].reshape(-1,2)
        return xy
    denom=grid@inverse[2,:2]+inverse[2,2]
    if denom.min()*denom.max()<=0: raise ValueError('Unstable perspective')
    J=np.stack([project(grid+d)-project(grid-d) for d in np.eye(2)*.5],axis=-1)
    if not np.isfinite(J).all() or np.min(np.linalg.det(J))<=0: raise ValueError('Folded projection')
    singular=np.linalg.svd(J,compute_uv=False)
    lo,hi=float(singular.min()),float(singular.max())
    ratio=float(np.max(singular[:,0]/singular[:,1]))
    if ratio>2 or hi>3*lo: raise ValueError('Unstable local scale')
    if lo<.8 or w*h*hi**2>52_000_000: raise ValueError('Sampling outside limits')
    return dict(minimum=lo,maximum=hi,anisotropy=ratio,map=singular[:,1].reshape(17,17).tolist(),
                half_pixel_mm=.5/lo)

def match(profile,identity):
    expected=profile.get('identity',{})
    for k in expected.keys() & identity.keys():
        if expected[k]!=identity[k]: raise ValueError('Camera mode mismatch: '+k)
    return bool(expected and identity==expected and 'model' in identity and 'focal' in identity)
