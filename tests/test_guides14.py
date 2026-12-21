import math
import unittest
from curves import flatten
from geometry import polygon
from upholstery import edge_seams


class Guides(unittest.TestCase):
    def test_arc_and_cubic(self):
        for first in [dict(k='A',b=1.),dict(k='C',c=[0,-30],d=[100,-30])]:
            nodes=[dict(p=[0,0],**first),dict(p=[100,0],k='L'),
                   dict(p=[100,80],k='L'),dict(p=[0,80],k='L')]
            shape=polygon([flatten(nodes)])
            entry=dict(a=[0,0],b=[100,0],width=5,curve=first['k'])
            data=dict(paths=[nodes],edge_allowances=[entry])
            guide,=edge_seams(data,shape)
            self.assertGreater(len(guide),20)
            if first['k']=='A':
                for point in guide:
                    self.assertAlmostEqual(math.dist(point,[50,0]),55,delta=.01)
            else:
                self.assertAlmostEqual(min(y for x,y in guide),-27.5,delta=.01)
            entry['curve']='B'
            with self.assertRaises(ValueError):
                edge_seams(data,shape)

    def test_variable_corner(self):
        ring=[[0,0],[100,0],[100,80],[0,80]]
        entries=[dict(a=ring[i],b=ring[i+1],width=w,join=True) for i,w in enumerate([5,10])]
        result=edge_seams(dict(rings=[ring],edge_allowances=entries),polygon([ring]))
        self.assertEqual(result[0][-1],[110,-5])
        self.assertEqual(result[1][0],[110,-5])
        self.assertEqual(ring[1],[100,0])
