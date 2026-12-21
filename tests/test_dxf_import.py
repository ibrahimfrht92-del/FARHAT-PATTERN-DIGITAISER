import io
import unittest

import ezdxf

from dxf_import import preview


def document(units=4):
    return ezdxf.new("R2010", units=units)


def shape(doc, vertices, layer="CUT", closed=True):
    if layer not in doc.layers:
        doc.layers.add(layer)
    return doc.modelspace().add_lwpolyline(vertices, format="xyb", close=closed,
                                          dxfattribs={"layer": layer})


def text(doc):
    stream = io.StringIO()
    doc.write(stream)
    return stream.getvalue()


RECT = [(0,0,0),(100,0,0),(100,50,0),(0,50,0)]


class DXFPreflight(unittest.TestCase):
    def test_units_reflection_and_excluded(self):
        doc = document(5)
        shape(doc, RECT)
        doc.modelspace().add_line((0,0),(1,1),dxfattribs={"layer":"0"})
        out = preview(text(doc))
        self.assertEqual((out["width"],out["height"]),(1000,500))
        self.assertEqual(out["paths"][0][2]["p"],[1000,-500])
        self.assertEqual(out["excluded"],[dict(layer="0",entity_type="LINE",count=1)])
        self.assertFalse(out["reviewed"])
        self.assertTrue(out["preview_only"])

    def test_holes_native_arcs(self):
        doc = document()
        shape(doc, RECT)
        shape(doc, [(30,25,1),(50,25,1)], "HOLE")
        out = preview(text(doc))
        self.assertEqual(out["hole_count"],1)
        self.assertEqual(out["paths"][1][0],dict(p=[30,-25],k="A",b=-1))
        self.assertEqual((out["width"],out["height"]),(100,50))

    def test_units_require_confirmation(self):
        doc = document(0)
        shape(doc, RECT)
        with self.assertRaisesRegex(ValueError,"Unknown DXF units"):
            preview(text(doc))
        self.assertEqual(preview(text(doc),unit="in")["width"],2540)
        doc.units=4
        with self.assertRaisesRegex(ValueError,"conflicting"):
            preview(text(doc),unit="cm")

    def test_no_implicit_closure_or_multiple_exteriors(self):
        doc = document()
        obj=shape(doc,RECT,closed=False)
        with self.assertRaisesRegex(ValueError,"closed"):
            preview(text(doc))
        obj.closed=True
        shape(doc,[(x+200,y,b) for x,y,b in RECT])
        with self.assertRaisesRegex(ValueError,"one exterior"):
            preview(text(doc))

    def test_invalid_topology_and_unsupported_selected_entity(self):
        doc = document()
        shape(doc, RECT)
        shape(doc,[(x+150,y,b) for x,y,b in RECT], "HOLE")
        with self.assertRaises(ValueError):
            preview(text(doc))
        doc = document()
        shape(doc,RECT)
        doc.modelspace().add_line((0,0),(1,1),dxfattribs={"layer":"CUT"})
        with self.assertRaisesRegex(ValueError,"closed"):
            preview(text(doc))

    def test_explicit_layer_and_bulge_limit(self):
        doc = document()
        shape(doc,RECT,"Pattern")
        with self.assertRaisesRegex(ValueError,"one exterior"):
            preview(text(doc))
        self.assertEqual(preview(text(doc),cut_layer="Pattern")["width"],100)
        doc = document()
        shape(doc,[(0,0,2),*RECT[1:]])
        with self.assertRaises(ValueError):
            preview(text(doc))



    def test_classic_and_circle(self):
        doc=document()
        model=doc.modelspace()
        outer=model.add_polyline2d([(0,0),(100,0),(100,50),(0,50)],close=True,dxfattribs={'layer':'CUT'})
        circle=model.add_circle((20,20),4,dxfattribs={'layer':'HOLE'})
        a=preview(text(doc))
        self.assertEqual(a['hole_count'],1)
        self.assertEqual(a['paths'][1][0]['p'],[24,-20])
        from curves import lengths
        import math
        self.assertAlmostEqual(sum(n['length'] for n in lengths(a['paths'])[1]),8*math.pi)
        circle.dxf.center=(20,20,1)
        with self.assertRaises(ValueError): preview(text(doc))
        circle.dxf.center=(20,20,0)
        outer.dxf.flags |= 4
        with self.assertRaises(ValueError): preview(text(doc))


if __name__ == "__main__":
    unittest.main()
