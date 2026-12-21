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

    def test_matching_layers(self):
        self.a.update(offset=0,assembly_marks=[dict(mismatch=False,point=[25,0],pair_id='a'*32)])
        self.assertEqual(len(read_ascii(export(self.a,'dxf').decode())),1)
        cut,h,v=read_ascii(export(self.a,'dxf',marks=True).decode())
        self.assertEqual(h['layer'],v['layer'])
        self.assertTrue(h['layer'].startswith('ASSEMBLY_'))
        self.assertEqual(sum(p[0] for p in h['points'])/2,25)
        self.a['assembly_marks'][0]['mismatch']=True
        with self.assertRaises(ValueError):
            export(self.a,'dxf',marks=True)

    def test_plot(self):
        import re
        for units in (20,40):
            commands=export(self.a,'plt',allowance=True,plot_units=units).decode().strip(';').split(';')
            self.assertEqual(commands[:2],['IN','PA'])
            lines=[]
            for command in commands[2:]:
                if command.startswith('SP'):
                    pen=int(command[2:])
                elif command=='PU':
                    self.assertEqual(positions[0],positions[-1])
                    lines.append((pen,positions))
                else:
                    match=re.fullmatch(r'P([UD])(\d+),(\d+)',command)
                    self.assertIsNotNone(match)
                    if match[1]=='U':
                        positions=[]
                    positions.append((int(match[2])/units,int(match[3])/units))
            self.assertEqual(pen,0)
            self.assertEqual([pen for pen,_ in lines],[1,2])
            for (_,pts),expected in zip(lines,[(110,60),(100,50)]):
                self.assertEqual(tuple(max(a)-min(a) for a in zip(*pts)),expected)
