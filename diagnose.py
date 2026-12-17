from synthetic import *
from shapely.validation import explain_validity
import hashlib
g,_=scene()
im,r,_=rectify(photo(g,n=2600))
s=r['px_mm']
mask=cv.threshold(im,145,255,cv.THRESH_BINARY)[1]
m=round(115*s)
mask[:m]=mask[-m:]=0
mask[:,:m]=mask[:,-m:]=0
print('scale',s,'mask',hashlib.sha256(mask).hexdigest())
cs,h=cv.findContours(mask,cv.RETR_CCOMP,cv.CHAIN_APPROX_SIMPLE)
for i,c in enumerate(cs):
    a=c.reshape(-1,2)
    coords,counts=np.unique(a,axis=0,return_counts=True)
    print('ring',i,'points',len(a),'parent',h[0,i,3],'area',cv.contourArea(c,oriented=True),'duplicates',coords[counts>1].tolist())
    if len(a)>2: print(explain_validity(Polygon(a/s)))
    for x,y in coords[counts>1][:3]:
        print(mask[y-3:y+4,x-3:x+4]//255)
