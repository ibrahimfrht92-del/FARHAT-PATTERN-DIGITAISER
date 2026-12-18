from synthetic import *
g,truth=scene()
x=photo(g,n=2600)
k=np.array([[2600.,0,1300],[0,2600.,1300],[0,0,1.]])
def variants():
    yield 'baseline',x
    yield 'uneven',(x*np.linspace(.84,1.08,2600)).clip(0,255).astype('uint8')
    yield 'motion',cv.blur(x,(19,1))
    y=x.copy();y[:,1060:1370]//=2
    yield 'shadow',y
    yield 'distortion',cv.undistort(x,k,np.array([.15,.01,.002,.001,0.]))
    yield 'rotation',cv.rotate(x,cv.ROTATE_90_CLOCKWISE)
    y=x.copy();y[:460,:1100]=50
    yield 'partial',y
    yield 'low coverage',cv.resize(x,(1200,1200))
    yield 'defocus',cv.GaussianBlur(x,(71,71),15)
    yield 'blank',np.full_like(x,170)
for name,im in variants():
    try:
        quality=inspect(im)
        y,r,_=rectify(im)
        a=segment(y,r)
        print(name,'count',len(a),'max nearest boundary error mm',round(max(min(p.boundary.hausdorff_distance(polygon(q['rings']).boundary) for q in a) for p in truth),3),quality['warnings']+r['warnings'])
    except ValueError as e: print(name,'rejected',e)
