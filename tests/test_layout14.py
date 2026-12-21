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

    def setUp(self):
        self.a=dict(id='arm',origin='manual',rings=[[[0,0],[100,0],[100,50],[0,50]]],
                    metrics=dict(validation=dict(contour=True)),meta={},archived=False)
        self.d=dict(width=220,machine=220,length=150,margin=5,gap=3,rows=[],auto=True)

    def test_cut(self):
        self.a.update(offset=5)
        with self.assertRaises(ValueError): layout([self.a],self.d)
        self.d.update(allowances=True)
        self.assertEqual(layout([self.a],self.d)['area'],110*60)
        self.a.update(offset=0)
        ring=self.a['rings'][0]
        self.a['edge_allowances']=[dict(a=p,b=ring[(i+1)%4],width=5,join=True) for i,p in enumerate(ring)]
        self.assertEqual(layout([self.a],self.d)['area'],6600)
        self.a['edge_allowances'].pop()
        with self.assertRaises(ValueError): layout([self.a],self.d)

    def test_defect(self):
        self.d.update(stockRings=[[[0,0],[220,0],[220,140],[20,140],[0,100]],
                                  [[10,10],[50,10],[50,45],[10,45]]])
        r=layout([self.a],self.d)
        self.assertTrue(r['valid'])
        self.assertEqual(r['stock_area'],29000)
        self.d.update(auto=False,rows=[dict(key='arm/1',x=5,y=5)])
        self.assertFalse(layout([self.a],self.d)['valid'])

    def test_recheck(self):
        from layout_check import verify
        from cutting_layout import prepare,validate,box
        from shapely.affinity import translate
        items=prepare([self.a])
        rows=[dict(key='arm/1',x=5,y=5)]
        stock=box(0,0,220,150)
        placed,_,_=validate(items,rows,stock,3)
        p,h=placed['arm/1']
        placed['arm/1']=(translate(p,1,0),h)
        self.assertFalse(verify(items,rows,placed,stock,220,150,5,3))

    def test_rotation(self):
        self.d.update(machine=65)
        self.assertFalse(layout([self.a],self.d)['valid'])
        self.a['meta']['grainRule']='any'
        self.assertEqual(layout([self.a],self.d)['rows'][0]['angle'],90)

    def test_exact_spacing(self):
        import math
        self.a.update(offset=5,meta={'requiredQty':2,'grainRule':'any','mirrorRule':'allow'})
        rows=[dict(key='arm/1',x=168,y=12,angle=90,mirror=True),dict(key='arm/2',x=196,y=129,mirror=True)]
        self.d.update(rows=rows,width=350,machine=320,length=260,auto=False,gap=7,allowances=True)
        self.assertTrue(layout([self.a],self.d)['valid'])
        rows[1]['y']=math.nextafter(129,0)
        self.assertFalse(layout([self.a],self.d)['valid'])
