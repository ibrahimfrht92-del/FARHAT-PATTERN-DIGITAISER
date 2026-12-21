import unittest
from exports import export
from vector_io import read_ascii


class Outputs(unittest.TestCase):
    def setUp(self):
        ring=[[0,0],[100,0],[100,50],[0,50]]
        self.a=dict(origin='manual',rings=[ring],offset=5,lines=[])

    def test_cut(self):
        cut,seam=read_ascii(export(self.a,'dxf',allowance=True).decode())
        self.assertEqual((cut['layer'],seam['layer']),('CUT','STITCH'))
        for record,w,h in [(cut,110,60),(seam,100,50)]:
            x,y,_=zip(*record['points'])
            self.assertEqual((max(x)-min(x),max(y)-min(y)),(w,h))
        self.a['offset']=-3
        with self.assertRaises(ValueError):
            export(self.a,'dxf',allowance=True)

    def test_variable(self):
        ring=self.a['rings'][0]
        self.a.update(offset=0,edge_allowances=[dict(a=a,b=ring[(i+1)%4],width=w,join=True)
                                               for i,(a,w) in enumerate(zip(ring,[1,2,3,4]))])
        cut,_=read_ascii(export(self.a,'dxf',allowance=True).decode())
        x,y,_=zip(*cut['points'])
        self.assertEqual((min(x),max(x),min(y),max(y)),(-4,102,-53,1))
        self.a['edge_allowances'].pop()
        with self.assertRaises(ValueError):
            export(self.a,'dxf',allowance=True)
