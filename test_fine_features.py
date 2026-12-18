"""End-to-end fine-feature gates. The optical fixtures live outside the engine."""
import math
import unittest

import cv2 as cv
import numpy as np
from shapely.geometry import Polygon
from calibration import rectify
from curves import reconstruct
from fine_features import section
from fine_trials import LEVELS, analytic, fixture, run, score
from geometry import segment

class FineFeatures(unittest.TestCase):
    def assert_feature(self,measurement,kind,width):
        self.assertFalse(measurement.get('missing'),measurement)
        self.assertLessEqual(measurement['boundary'],1)
        if kind=='hole':
            self.assertLessEqual(measurement['center'],1)
            self.assertLessEqual(measurement['diameter_error'],1)
        else:
            self.assertAlmostEqual(measurement['depth'],10,delta=1)
            self.assertAlmostEqual(measurement['opening'],width,delta=1)
            self.assertLessEqual(measurement['tip'],1)

    def test_direct_control(self):
        for n in LEVELS:
            with self.subTest(n=n):
                case=run(n,legacy=2,direct=True)
                self.assertNotIn('error',case)
                self.assertEqual(case['holes'],1)
                self.assertLessEqual(case['boundary_all']['rings'],1)
                for f in case['rows']:
                    self.assert_feature(f['rings'],f['kind'],f['width'])
                print('native control',n,case['boundary_all'],case['rows'][0]['rings'])

    def test_acute_slot_hole_v(self):
        for n,phase in [(3600,2),(4800,4),(6200,1)]:
            with self.subTest(n=n,phase=phase):
                case=run(n,phase)
                self.assertNotIn('error',case)
                self.assertEqual(case['holes'],8)
                self.assertEqual(len(case['rows']),32)
                for q in case['rows']:
                    if q['width']>=1.5:
                        self.assert_feature(q['rings'],q['kind'],q['width'])
                    if q['width']<=2:
                        self.assertTrue(any(math.dist(v['position'],[q['x'],q['y']])<4
                                    for v in case['warnings']))

    def test_faint_hole_not_invented(self):
        im,_,specs,_=analytic(3600,3)
        g,r,_=rectify(im)
        a,=segment(g,r)
        spec=next(t for t in specs if t[0]=='hole' and t[3]==1)
        self.assertIn('fine_review',r['components']['warnings'])
        if score(a['extracted'],spec).get('missing'):
            self.assertTrue(score(a['rings'],spec).get('missing'))
            self.assertTrue(any(f['kind']=='mark' and math.dist(f['position'],spec[1:3])<1
                                for f in a['fine_features']))
        else:
            self.assert_feature(score(a['rings'],spec),'hole',1)

    def test_lost_source_detail_and_refit(self):
        photo,_,specs,_=fixture(3600,2)
        g,r,_=rectify(photo)
        a,=segment(g,r)
        f=next(v for v in a['fine_features'] if v['kind']=='cut')
        self.assertTrue(f['limited'])
        self.assertLessEqual(f['depth_mm'],f['observed_end_mm'])
        extracted=score(a['extracted'],specs[0])
        self.assertLess(score(a['rings'],specs[0])['tip'],extracted['tip'])
        self.assertIn('fine_review',r['components']['warnings'])
        for t in [0,.02,.4,1,5]:
            rings=reconstruct(a['raw'],t,a['fine_features'])['rings']
            for v in f['vertices']:self.assertIn(v,rings[0])
            self.assertEqual(rings[1],a['raw'][1])
            self.assertTrue(Polygon(rings[0],rings[1:]).is_valid)

    def test_tip_island_logged(self):
        im,_,specs,_=fixture(6200,2)
        g,r,_=rectify(im)
        a,=segment(g,r)
        self.assertEqual(len(a['rings']),2)
        if len(a['extracted'])>2:
            fragments=[i for f in a['fine_features'] for i in f.get('fragment_rings',[])]
            self.assertEqual(len(fragments),len(a['extracted'])-2)
            self.assertTrue(all(np.mean(a['extracted'][i],axis=0)[1]<511 for i in fragments))
        self.assert_feature(score(a['rings'],specs[1]),'hole',8)

    def test_no_bridging_disconnected_signal(self):
        # A slot followed by a separate dark mark across a white gap.
        s=5
        g=np.full((150,200),220,'uint8')
        g[:25]=47
        g[25:50,95:106]=47
        g[55:62,98:103]=47
        frame=(np.array([20.,5.]),np.array([1.,0.]),np.array([0.,1.]),47,220)
        self.assertIsNone(section(g,s,frame,s,2,5))
        g[55:]=220
        pair=section(g,s,frame,s,2,5)
        self.assertIsNotNone(pair)
        self.assertEqual(pair[1]['model'],'parallel')
        self.assertAlmostEqual(pair[1]['depth_mm'],5,delta=.2)
        self.assertLessEqual(pair[1]['depth_mm'],pair[1]['observed_end_mm'])

    def test_geometry_on_fixed_four(self):
        for n in LEVELS:
            with self.subTest(n=n):
                case=run(n,legacy=4)
                self.assertNotIn('error',case)
                self.assertLessEqual(case['boundary_all']['rings'],1)
                self.assert_feature(case['rows'][0]['rings'],'v',4)

    def test_review_gate_and_invalidation(self):
        # Use the same isolated temporary database as the original API tests.
        from test_workflow import app, db
        from hashlib import sha256
        import uuid
        im,_,_,_=fixture(3600,2)
        g,r,_=rectify(im)
        data=cv.imencode('.png',im)[1].tobytes()
        name=sha256(data).hexdigest()+'.photo'
        (db.root/name).write_bytes(data)
        job=uuid.uuid4().hex
        (db.root/(job+'.png')).write_bytes(cv.imencode('.png',g)[1].tobytes())
        key=db.create(segment(g,r),r,name,job,db.settings())[0]
        db.confirm(key,1,True)
        client=app.app.test_client()
        endpoint='/export/dxf?id='+key
        original=db.get(key)
        features=original['fine_features']
        self.assertTrue(features)
        db.save(dict(id=key,fine_features=[],reviewed=True,physical={}))
        self.assertEqual(db.get(key)['fine_features'],features)
        self.assertFalse(db.get(key)['metrics']['validation']['contour'])
        self.assertEqual(client.get(endpoint).status_code,400)
        db.save(dict(id=key,physical={'fine_reviewed':True},reviewed=True))
        self.assertTrue(db.get(key)['metrics']['validation']['fine_review'])
        self.assertEqual(db.get(key)['metrics']['validation']['full'],'pending')
        with client.get(endpoint) as response:
            self.assertEqual(response.status_code,200)
            from vector_io import read_ascii
            cut,hole=read_ascii(response.data.decode())
            self.assertTrue(cut['closed'] and hole['closed'])
            for v in next(f for f in features if f['kind']=='cut')['vertices']:
                self.assertLess(min(math.dist(v,[x,-y]) for x,y,_ in cut['points']),.001)
        clone=db.duplicate(key)['id']
        self.assertEqual(db.get(clone)['fine_features'],features)
        self.assertEqual(client.get('/export/svg?id='+clone).status_code,400)
        db.save(dict(id=key,tolerance=.4))
        self.assertEqual(client.get(endpoint).status_code,400)
        self.assertEqual(db.get(key)['extracted'],original['extracted'])

    def test_unresolved_submillimetre_features(self):
        im,_,specs,_=analytic(3600,3,widths=(.5,.75))
        g,r,_=rectify(im)
        a,=segment(g,r)
        self.assertIn('fine_review',r['components']['warnings'])
        for kind,x,y,w in specs:
            if kind in ('hole','acute') and w==.5:
                marks=[m for m in a['fine_features'] if math.dist(m['position'],[x,y])<10]
                self.assertTrue(any(m['model']=='inspect' for m in marks))
                self.assertTrue(score(a['rings'],(kind,x,y,w)).get('missing'))

    def test_operator_mask_untouched(self):
        im,_,_,_=fixture(3600,4)
        g,r,_=rectify(im)
        a,=segment(g,r,strokes=[([[800,500],[800,506]],3,False)])
        self.assertEqual(a['raw'],a['extracted'])
        self.assertTrue(a['fine_features'])
        self.assertTrue(all(f['model']=='inspect' for f in a['fine_features']))


    def test_fading_point_review(self):
        # One sample brighter than the grid is attached to a weaker ridge.
        im,_,specs,_=analytic(3600,7,widths=(.5,.75))
        g,r,_=rectify(im)
        a,=segment(g,r)
        for k,x,y,w in specs:
            if k=='acute' and w==.5:
                self.assertTrue(any(mark['kind'] in ('point','spur') and
                    math.dist(mark['position'],[x,y])<10 for mark in a['fine_features']))
