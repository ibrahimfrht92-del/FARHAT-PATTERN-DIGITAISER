"""Read-only library preview: real file selection, response and no saved draft."""
import tempfile
from pathlib import Path

import ezdxf
from editor_v131 import main


def scenario(page):
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / 'preview.dxf'
        doc = ezdxf.new('R2010', units=4)
        doc.layers.add('CUT')
        doc.modelspace().add_lwpolyline([(0,0),(1250,0),(1250,500),(0,500)],
                                        close=True, dxfattribs={'layer':'CUT'})
        doc.modelspace().add_line((0,0),(1,1))
        doc.saveas(path)
        page.goto('http://127.0.0.1:18731')
        page.locator('nav').get_by_role('button',name='Pattern library').click()
        before = page.evaluate("api('list')")
        page.get_by_role('button',name='DXF preview').click()
        page.locator('#dxf-source').set_input_files(path)
        page.get_by_role('button',name='Check and preview').click()
        page.get_by_text('1250.00 × 500.00 mm',exact=False).wait_for()
        assert page.locator('#dxf-result svg path').count() == 1
        assert 'LINE' in page.locator('#dxf-result').inner_text()
        assert page.evaluate("api('list')") == before
        page.locator('#dxf-unit').select_option('cm')
        page.get_by_role('button',name='Check and preview').click()
        page.get_by_text('conflicting DXF units',exact=False).wait_for()
        assert page.locator('#dxf-result svg').count()==0
        assert page.evaluate("api('list')")==before
        page.locator('#dxf-unit').select_option('')
        page.locator('#dxf-check').click()
        page.locator('#dxf-confirm').check()
        page.locator('#dxf-cut').fill('CUT2')
        assert not page.locator('#dxf-save').count()
        page.locator('#dxf-cut').fill('CUT')
        page.locator('#dxf-check').click()
        page.locator('#dxf-confirm').wait_for()
        assert page.locator('#dxf-save').is_disabled()
        page.locator('#dxf-confirm').check()
        import os
        if os.environ.get('GRAFIS_SHOTS'):
            page.screenshot(path=os.path.join(os.environ['GRAFIS_SHOTS'],'dxf.png'))
        page.locator('#dxf-save').click()
        page.locator("#cad").wait_for()
        assert page.evaluate("part.metrics.width===1250")
        key=page.evaluate('part.id')
        assert len(page.evaluate("api('list')"))==len(before)+1
        page.reload()
        page.locator('nav').get_by_role('button',name='Pattern library').click()
        page.locator('.tile').filter(has_text='preview').first.click()
        page.locator("#cad").wait_for()
        assert page.evaluate("part.id")==key
        assert page.evaluate('part.metrics.height===500 && !part.reviewed && part.dxf.source_unit==="mm"')
        page.locator('nav').get_by_role('button',name='Quality inspection').click()
        for field,value in dict(make='Ford',model='Focus',seat='Driver',assembly='Backrest',requiredQty='3').items():
            page.locator('#'+field).fill(value)
        page.locator('#grainRule').select_option('half')
        page.locator('#mirrorRule').select_option('allow')
        with page.expect_response('**/api/save') as response:
            page.get_by_role('button',name='Save review').click()
        assert response.value.ok
        page.locator('#version option').nth(1).wait_for(state='attached')
        assert page.locator('#grainRule').input_value()=='half'
        assert page.locator('#mirrorRule').input_value()=='allow'
        page.locator('nav').get_by_role('button',name='Pattern library').click()
        page.locator('#catalog-more:not([open]) > summary').click()
        page.locator('#filter-assembly').select_option('backrest')
        for _ in range(2):
            page.locator('#pick-group').click()
        assert '3 pieces required' in page.locator('#catalog-count').inner_text()
        print('PASS assembly selection, constraints, quantity and no double counting')
        print('PASS DXF invalidation, confirmation, save and reopen')
        print('PASS DXF view, scale, excluded entities, conflicting units, unchanged library')


if __name__=='__main__':
    main(scenario)
