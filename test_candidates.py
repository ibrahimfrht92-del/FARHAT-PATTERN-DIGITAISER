import unittest
from synthetic import target,cv,rectify,segment,default,photo

def trace(extra):
    g=target()
    cv.rectangle(g,(600,600),(950,960),220,-1)
    for rect in extra:
        x,y,w,h=rect
        cv.rectangle(g,(2*x,2*y),(2*(x+w),2*(y+h)),221,-1)
    im,r,_=rectify(g)
    return segment(im,r),r

class Candidates(unittest.TestCase):
    def test_inside_guard(self):
        self.assertEqual(len(trace([(250,30,70,52)])[0]),2)
    def test_crossing_guard(self):
        self.assertEqual(len(trace([(210,90,60,90)])[0]),2)
    def test_small(self):
        parts,r=trace([(500,500,3,3)])
        self.assertEqual(len(parts),2)
        self.assertIn('small',r['components']['warnings'])
    def test_touch_overlap(self):
        for x in [475,450]:
            parts,r=trace([(x,335,70,90)])
            self.assertEqual(len(parts),1)
            self.assertTrue(r['components']['confirmation_required'])
    def test_clipped(self):
        with self.assertRaisesRegex(ValueError,'edge'):
            trace([(265,-20,95,110)])
    def test_marker(self):
        with self.assertRaisesRegex(ValueError,'marker|Marker'):
            trace([(105,45,60,75)])
    def test_long_piece(self):
        g=target()
        cv.rectangle(g,(250,780),(2750,1780),219,-1)
        im,r,_=rectify(photo(g))
        self.assertEqual(len(segment(im,r)),1)
        self.assertEqual(len(r['detected']),12)

class Stability(unittest.TestCase):
    def test_repair(self):
        from topology import clean
        a=[[[0,0],[2,0],[3,1],[4,1],[3,1],[2,2],[0,2]]]
        b,report=clean(a,1)
        self.assertLessEqual(report['hausdorff_mm'],.101)
        self.assertIn([4,1],b[0])
        for invalid in [[[[0,0],[1,1],[1,0],[0,1]]],a+[[[9,9],[10,9],[9,10]]]]:
            with self.assertRaises(ValueError): clean(invalid,1)

    def test_stress(self):
        from synthetic import scene
        import numpy as np
        g=photo(scene()[0],n=2600)
        for im in [g,cv.rotate(g,cv.ROTATE_90_CLOCKWISE),(g*np.linspace(.84,1.08,2600)).clip(0,255).astype('uint8')]:
            x,r,_=rectify(im)
            parts=segment(x,r)
            self.assertEqual(len(parts),5)
            print('controlled repairs',[p['repair'] for p in parts if p['repair']])

class Proposal(unittest.TestCase):
    def test_new_layout(self):
        import tempfile,subprocess,shutil
        from pathlib import Path
        from calibration import board
        if not shutil.which('pdftoppm'):self.skipTest('Poppler required')
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'sheet'
            p.write_bytes(board(default,'pdf'))
            subprocess.run(['pdftoppm','-singlefile','-scale-to','3000','-gray',str(p),str(p)],check=True,stderr=subprocess.DEVNULL)
            g=cv.imread(str(p)+'.pgm',0)[:3000,:3000]
        for n in [2600,3600]:
            for angle in [0,90,180,270]:
                im,r,_=rectify(photo(g,n=n))
                self.assertEqual(len(r['detected']),12)
                with self.assertRaisesRegex(ValueError,'No bright components'):segment(im,r)
                print('proposal',n,angle,len(r['detected']),'max',r['check_max'])
                g=cv.rotate(g,cv.ROTATE_90_CLOCKWISE)
        cv.rectangle(g,(420,44),(750,160),215,-1)
        cv.rectangle(g,(250,750),(2750,1750),215,-1)
        im,r,_=rectify(photo(g,n=3600))
        self.assertEqual(len(segment(im,r)),2)
        self.assertEqual(r['components']['uncertain'],[])
