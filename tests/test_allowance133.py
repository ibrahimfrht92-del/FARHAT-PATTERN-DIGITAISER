import unittest
from geometry import evaluate
from shapely.geometry import Polygon, Point

class SeamTests(unittest.TestCase):
    def test_mitre(self):
        outer=[(0,0),(1250,0),(1250,500),(0,500)]
        hole=list(Point(100,100).buffer(20).exterior.coords)[:-1]
        for width in [5,-5]:
            loops=evaluate(dict(origin='manual',rings=[outer,hole],offset=width))['seams']
            self.assertEqual(len(loops),2)
            self.assertEqual(len(loops[0]),4)
            self.assertEqual(Polygon(loops[0]).bounds,(-width,-width,1250+width,500+width))
        with self.assertRaises(ValueError):
            evaluate(dict(origin='manual',rings=[outer,hole],offset=25))
        for outline in [[(0,0),(500,5),(1,50)],hole]:
            self.assertTrue(Polygon(evaluate(dict(origin='manual',rings=[outline],offset=5))['seams'][0]).is_valid)
