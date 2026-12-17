import unittest,json,xml.etree.ElementTree as ET
from synthetic import *
from exports import export
class Engine(unittest.TestCase):
    def test_calibration(self): calibration_test()
    def test_contours(self): trace_test()
    def test_bad(self):
        with self.assertRaises(ValueError): inspect(np.zeros((500,500),'uint8'))
        g=target()
        g[:1400]=0
        with self.assertRaises(ValueError): rectify(g)
        with self.assertRaises(ValueError): polygon([[(0,0),(1,1),(0,1),(1,0)]])
    def test_export(self):
        p=[[(0,0),(1250,0),(1250,500),(0,500)],[(20,20),(40,20),(40,40),(20,40)]]
        a=dict(raw=p,rings=p,offset=5,lines=[['STITCH',[[10,10],[50,10]]]])
        self.assertEqual(json.loads(export(a,'json'))['metrics']['area'],624600)
        self.assertEqual(float(ET.fromstring(export(a,'svg')).get('width')[:-2]),1270)
        self.assertIn(b'LWPOLYLINE',export(a,'dxf'))
        for f in ['a4','a3','pdf']: self.assertTrue(export(a,f).startswith(b'%PDF'))
        self.assertEqual(cv.imdecode(np.frombuffer(export(a,'png',50),np.uint8),-1).shape[2],4)
    def test_curves(self):
        pts=quadratic([0,0],[50,100],[100,0],.1)
        self.assertIn([50,50],pts)
        self.assertGreater(len(pts),10)
    def test_known_lens(self):
        g=photo(scene()[0])
        k=np.array([[3000.,0,1500],[0,3000.,1500],[0,0,1]])
        d=np.array([-.16,.025,.001,-.002,.0])
        y,x=np.indices(g.shape,dtype=np.float32)
        coords=cv.undistortPoints(np.dstack([x,y]).reshape(-1,1,2),k,d,P=k).reshape(*g.shape,2)
        im=cv.remap(g,coords,None,cv.INTER_LINEAR)
        with self.assertRaises(ValueError): rectify(im)
        a,r,_=rectify(im,profile=dict(shape=g.shape,K=k.tolist(),dist=d.tolist()))
        print('known distorted lens corrected max mm',r['check_max'])
        self.assertLess(r['check_max'],1)
        self.assertEqual(len(segment(a,r)),5)
    def test_displaced_control(self):
        import copy
        b=copy.deepcopy(default)
        b["measured"]={"1":(corners(b)[1]+[6,0]).tolist()}
        with self.assertRaises(ValueError): rectify(target(),b)
if __name__=='__main__': unittest.main()
