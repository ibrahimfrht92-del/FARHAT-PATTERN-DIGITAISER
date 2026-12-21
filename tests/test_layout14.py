import unittest
from copy import deepcopy
from cutting_layout import layout


class Layout(unittest.TestCase):
    def test_layout(self):
        piece=dict(id='arm',rings=[[[0,0],[90,0],[90,20],[40,20],[40,60],[0,60]]],
                   metrics=dict(validation=dict(contour=True)),meta=dict(requiredQty=2),archived=False)
        before=deepcopy(piece)
        d=dict(width=210,machine=200,length=90,margin=5,gap=5,rows=[],auto=True)
        r=layout([piece],d)
        self.assertTrue(r['valid'])
        self.assertEqual(r['area'],6800)
        self.assertAlmostEqual(r['utilization'],680000/(210*70))
        d.update(rows=r['rows'],auto=False)
        d['rows'][1]['x']=99
        self.assertFalse(layout([piece],d)['valid'])
        d['rows'][1]['x']=5
        self.assertFalse(layout([piece],d)['valid'])
        for key,val in [('mirror',True),('angle',90)]:
            d['rows'][1][key]=val
            with self.assertRaises(ValueError): layout([piece],d)
            d['rows'][1].pop(key)
        d['rows'][0]['locked']=True
        d.update(auto=True,machine=100)
        self.assertEqual(layout([piece],d)['missing'],['arm/2'])
        self.assertEqual(piece,before)
