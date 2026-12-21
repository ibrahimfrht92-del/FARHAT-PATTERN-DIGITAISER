import tempfile
from pathlib import Path
from editor_v131 import main
import ezdxf


def scenario(p):
    p.goto('http://127.0.0.1:18731')
    p.locator('nav').get_by_role('button',name='Pattern library').click()
    with tempfile.TemporaryDirectory() as d:
        file=Path(d)/'Assembly.dxf'
        doc=ezdxf.new('R2010',units=5)
        model=doc.modelspace()
        for x in [0,30]:
            model.add_lwpolyline([(x,0),(x+20,0),(x+20,10),(x,10)],close=True,dxfattribs={'layer':'CUT'})
        hole=model.add_circle((25,5),1,dxfattribs={'layer':'HOLE'})
        doc.saveas(file)
        p.get_by_role('button',name='DXF preview').click()
        p.locator('#dxf-source').set_input_files(file)
        p.locator('#dxf-check').click()
        p.get_by_text('Check hole position',exact=False).wait_for()
        assert not p.locator('#dxf-save').count()
        hole.dxf.center=(35,5)
        doc.saveas(file)
        p.locator('#dxf-source').set_input_files(file)
        p.locator('#dxf-check').click()
        p.locator('#dxf-confirm').check()
        p.locator('#dxf-save').click()
        p.locator('.tile').filter(has_text='Assembly / 02').first.wait_for()
        items=p.evaluate("async()=>Promise.all([...catalogSelection].map(id=>api('get',{id})))")
        assert len(items)==2 and [len(a['paths']) for a in items]==[1,2]
        assert all(a['metrics']['width']==200 and not a['reviewed'] for a in items)
        assert items[0]['dxf']['sha256']==items[1]['dxf']['sha256']
        p.locator('#classify').click()
        p.locator('#group-make').fill('Seat')
        p.locator('#group-requiredQty').fill('3')
        p.locator('#group-save').click()
        p.get_by_text('6 pieces required',exact=False).wait_for()
        for old in items:
            current=p.evaluate("id=>api('get',{id})",old['id'])
            assert current['paths']==old['paths'] and current['meta']['make']=='Seat'
        print('PASS group edit and geometry preservation')
        print('PASS orphan rejected, two cm parts with one hole, source and selection')
if __name__=='__main__':
    main(scenario)
