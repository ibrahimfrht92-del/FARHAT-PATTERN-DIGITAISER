from calibration import *
def target():
    return cv.imread('tests/target.png',0)
def photo(g,angle=(.14,-.12,.05),n=3000):
    k=np.array([[n,0,n/2],[0,n,n/2],[0,0,1.]])
    p=np.array([[-750,-750],[750,-750],[750,750],[-750,750]],float)
    corners=cv.projectPoints(np.c_[p,np.zeros(4)],np.array(angle,float),np.array([0.,0.,2050.]),k,None)[0]
    return cv.warpPerspective(g,cv.getPerspectiveTransform(np.float32((p+750)*2),np.float32(corners)),(n,n),borderValue=100)
def calibration_test():
    g=target()
    assert len(detect(g))==12
    for angle in [(0,0,0),(.2,.1,.12)]:
        r=rectify(photo(g,angle))[1]
        print('held max mm',r['check_max'])
        assert r['check_max']<1
    profile=camera((photo(g,(a,b,.02),2200) for a in [-.32,0,.32] for b in [-.29,0,.29]),default)
    print('camera RMS',profile['rms_px'],'fx',profile['K'][0][0])
    assert abs(profile['K'][0][0]-2200)<60
    print('corrected max',rectify(photo(g,n=2200),profile=profile)[1]['check_max'])
if __name__=='__main__': calibration_test()

from geometry import *
def scene():
    g=target()
    shapes=[[(130,140),(1370,140),(1370,370),(850,370),(845,357),(840,370),(130,370)],
            [(150,430),(480,700),(150,700)],[(580,470),(970,445),(950,610),(870,605),(856,740),(700,700),(650,610),(560,585)]]
    for x,y,w,h in [(1160,620,142,142),(530,1050,348,185)]:
        shapes.append([(x+w*np.cos(a),y+h*np.sin(a)) for a in np.arange(360)*np.pi/180])
    for i,p in enumerate(shapes): cv.fillPoly(g,[np.rint(np.array(p)*2).astype('i')],225-i*10)
    cv.circle(g,(500,500),60,50,-1)
    truth=[Polygon(p) for p in shapes]
    from shapely.geometry import Point
    truth[0]=truth[0].difference(Point(250,250).buffer(30,quad_segs=90))
    return g,truth

def trace_test():
    g,truth=scene()
    # Preserve the release fixture across OpenCV versions.
    if __name__=='__main__': cv.imwrite('tests/sample-v11.png',photo(g))
    for n in [2600,3600]:
        x=photo(g,n=n)
        x=cv.add(x,np.random.default_rng(42).normal(0,3,x.shape).astype('int16'),dtype=cv.CV_8U)
        inspect(x)
        im,r,_=rectify(x)
        parts=segment(im,r,1)
        assert len(parts)==5
        for p in truth:
            a=min(parts,key=lambda a:polygon(a['rings']).centroid.distance(p.centroid))
            q=polygon(a['rings'])
            d=p.boundary.hausdorff_distance(q.boundary)
            print(n,'truth errors W H area perimeter Hausdorff fit',*[round(metrics(q)[k]-v,3) for k,v in metrics(p).items()],round(d,3),round(evaluate(a)['hausdorff'],3))
            assert len(q.interiors)==len(p.interiors) and d<2 and evaluate(a)['hausdorff']<=1
if __name__=='__main__': trace_test()
