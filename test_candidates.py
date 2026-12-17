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
        cv.rectangle(g,(160,780),(2660,1780),219,-1)
        im,r,_=rectify(photo(g))
        self.assertEqual(len(segment(im,r)),1)
        self.assertEqual(len(r['detected']),12)
