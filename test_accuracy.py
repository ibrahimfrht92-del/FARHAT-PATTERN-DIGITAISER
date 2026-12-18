import unittest
from acceptance import sampled,trial
from curves import reconstruct,flatten,arc,basis,lengths,np
from geometry import polygon

class Accuracy(unittest.TestCase):
    def test_area_sampled_capture(self):
        for n in [3600,4800]:
            a=trial(sampled,n)
            print('area-sampled',n,a['worst'],a['segments'])
            self.assertEqual(a['failed'],[])
            self.assertLessEqual(a['worst']['boundary'],1)
    def test_native(self):
        p=[dict(k='A',p=[0,0],b=1),dict(k='C',p=[10,0],c=[10,2],d=[10,7]),dict(k='L',p=[10,10])]
        m=lengths([p])[0]
        self.assertAlmostEqual(m[0]['radius'],5)
        self.assertAlmostEqual(m[0]['length'],5*np.pi)
        self.assertAlmostEqual(m[1]['length'],10)
        self.assertLess(min(q[1] for q in flatten(p)),-4.95)
        u=np.linspace(0,1,50)
        self.assertTrue(np.allclose(basis(u,'B').sum(axis=1),1))
    def test_zero_and_fallback(self):
        ring=[[0,0],[100,0],[100,50],[50,50],[49,45],[48,50],[0,50]]
        for t in [0,.03,1]:
            model=reconstruct([ring],t)
            self.assertTrue(polygon(model['rings']).is_valid)
            self.assertIn([49,45],model['rings'][0])

class Calibration(unittest.TestCase):
    def test_map(self):
        from sampling import sampling
        H=np.array([[.5,0,0],[0,.25,0],[0,0,1.]])
        result=sampling(H,1500,1500)
        self.assertAlmostEqual(result['minimum'],2)
        self.assertAlmostEqual(result['maximum'],4)
        self.assertEqual(len(result['map']),17)
        H[0,0]=1.5
        with self.assertRaises(ValueError):sampling(H,1500,1500)
    def test_camera(self):
        from sampling import match
        with self.assertRaises(ValueError):match(dict(identity={'zoom':'1.0'}),dict(zoom='2.0'))
        self.assertFalse(match({},{}))

class Exports(unittest.TestCase):
    def test_arc_cubic_hole(self):
        from exports import export
        from curves import line_nodes
        import xml.etree.ElementTree as ET
        from vector_io import read_ascii
        import json
        paths=[[dict(p=[0,0],k='A',b=1),dict(p=[100,0],k='C',c=[110,20],d=[110,80]),
                dict(p=[100,100],k='B',c=[75,110],d=[50,120],e=[25,110]),dict(p=[0,100],k='L')],
                line_nodes([[10,10],[25,10],[25,25],[10,25]])]
        rings=[flatten(p) for p in paths]
        a=dict(raw=rings,rings=rings,paths=paths,lines=[['NOTCH',[[0,60],[3,60]]]],offset=2)
        text=export(a,'dxf').decode()
        rows=read_ascii(text)
        self.assertEqual([x['layer'] for x in rows],['CUT','HOLE','SEAM','SEAM','NOTCH'])
        self.assertEqual(rows[0]['points'][0][2],-1)
        # Independent analytic samples of the fixture arc and cubic.
        from shapely.geometry import LineString
        from shapely import hausdorff_distance
        points=np.array(rows[0]['points'])
        points[:,1]*=-1
        center=points[:2,:2].mean(axis=0)
        angle=np.linspace(np.pi,2*np.pi,1025)
        arc_points=center+50*np.stack([np.cos(angle),np.sin(angle)],axis=1)
        u=np.linspace(0,1,1025)[:,None]
        cubic=(1-u)**3*[100,0]+3*u*(1-u)**2*[110,20]+3*u*u*(1-u)*[110,80]+u**3*[100,100]
        end=next(i for i,q in enumerate(points) if np.allclose(q[:2],[100,100]))
        observed=LineString(np.vstack([arc_points,points[2:end+1,:2]]))
        expected=LineString(np.vstack([arc_points,cubic[1:]]))
        delta=hausdorff_distance(observed,expected,densify=.25)
        print('DXF arc and cubic readback sampled mm',delta)
        self.assertLessEqual(delta,.02)
        self.assertFalse(rows[-1]['closed'])
        self.assertTrue(all(x['closed'] for x in rows[:-1]))
        with self.assertRaises(ValueError):read_ascii(text.replace('$INSUNITS','$OTHER'))
        svg=ET.fromstring(export(a,'svg'))
        self.assertIn('A50.0,50.0',svg[0].get('d'))
        self.assertEqual(svg[0].get('d').count('C'),3)
        self.assertTrue(svg[1].get('d').endswith('Z'))
        self.assertEqual(json.loads(export(a,'json'))['paths'],paths)
        self.assertTrue(export(a,'pdf').startswith(b'%PDF'))

class Gate(unittest.TestCase):
    def test_original_3600(self):
        from synthetic import scene
        case=trial(scene,3600)
        self.assertEqual(case['failed'],[])
        self.assertLessEqual(case['worst']['boundary'],1)
    def test_low_resolution_is_flagged(self):
        from synthetic import scene
        case=trial(scene,2600)
        self.assertIn('sampling',case['warnings'])
        self.assertIn('residual',case['warnings'])
        if case['worst']['boundary']>1:self.assertIn('boundary',case['failed'])
        print('low sampling out of budget',case['failed'],case['worst'])
    def test_evidence(self):
        from geometry import evaluate
        r=[[[0,0],[80,0],[80,60],[0,60]]]
        a=dict(raw=r,rings=r,reviewed=True,physical=dict(width=80,height=60,limit=1))
        m=evaluate(a)['validation']
        self.assertTrue(m['dimensions'])
        self.assertEqual(m['full'],'pending')
        self.assertFalse(m['shape'])
        a['physical']['checks']=[[[0,0],[80,60],100],[[0,0],[40,0],40],[[0,60],[40,60],40]]
        m=evaluate(a)['validation']
        self.assertTrue(m['shape'])
        self.assertEqual(m['full'],'pending')
        a['physical']['checks'][1][-1]=42
        self.assertEqual(evaluate(a)['validation']['full'],'failed')
        a['physical']['checks'][1][1]=[35,25]
        with self.assertRaises(ValueError):evaluate(a)

class Deviations(unittest.TestCase):
    def test_deleted_hole(self):
        from geometry import evaluate
        r=[[[0,0],[100,0],[100,100],[0,100]],[[20,20],[50,20],[50,50],[20,50]]]
        result=evaluate(dict(rings=r[:1],raw=r))
        self.assertIn([50,50],result['outside'])
