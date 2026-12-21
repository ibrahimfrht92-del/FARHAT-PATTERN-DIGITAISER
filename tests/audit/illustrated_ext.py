"""Use only generated examples, in the disposable server used by UI regressions."""
from pathlib import Path
import tempfile
import ezdxf
from editor_v131 import main
from editor_e import click_point, tool

out=Path('docs/extended/images')
out.mkdir(parents=True,exist_ok=True)


def scenario(p):
    p.set_viewport_size(dict(width=1440,height=900))
    p.goto('http://127.0.0.1:18731')
    with tempfile.TemporaryDirectory() as d:
        doc=ezdxf.new('R2010',units=4)
        model=doc.modelspace()
        for x in (0,300):
            model.add_lwpolyline([(x,0),(x+220,0),(x+220,55),(x+95,55),(x+95,140),(x,140)],
                                 close=True,dxfattribs={'layer':'CUT'})
            model.add_circle((x+40,35),6,dxfattribs={'layer':'HOLE'})
        file=Path(d)/'Seat.dxf'
        doc.saveas(file)
        for lang in ('en','ar'):
            ar=lang=='ar'
            def snap(name):
                p.evaluate('document.fonts.ready')
                p.screenshot(path=out/f'{lang}-{name}.png')
            def nav(en,arabic):
                p.locator('nav').get_by_role('button',name=arabic if ar else en,exact=True).click()
            def library():
                nav('Pattern library','مكتبة الاسطمبات')
                p.locator('#layout-study').wait_for()
            p.evaluate('lang=>localStorage.lang=lang',lang)
            p.reload()
            library()
            p.get_by_role('button',name='معاينة DXF' if ar else 'DXF preview').click()
            p.locator('#dxf-source').set_input_files(file)
            p.locator('#dxf-check').click()
            p.locator('#dxf-confirm').check()
            assert p.locator('#dxf-result ol li').count()==2
            snap('dxf')
            if not ar:
                p.locator('#dxf-save').click()
                p.locator('.tile').filter(has_text='Seat / 02').wait_for()
                ids=p.evaluate('[...catalogSelection]')
                for key in ids:
                    p.evaluate("id=>api('save',{id,reviewed:true,meta:{make:'Example',model:'A',seat:'Front',assembly:'Backrest',grainRule:'half',requiredQty:'2'}})",key)
                p.reload()
                library()
            else:
                p.locator('dialog form button').first.click()
            p.locator('#pick-group').click()
            p.locator('#piece-tree > summary').click()
            p.locator('#piece-tree summary').nth(1).click()
            snap('library')
            p.locator('#pair-edges').click()
            for i in range(2):
                p.locator(f'#chain{i}').fill('2')
            p.locator('#pair-distance').fill('80')
            p.locator('#pair-preview').click()
            p.locator('#pair-save:enabled').wait_for()
            snap('match')
            p.locator('dialog form button').first.click()
            p.locator('#layout-study').click()
            p.locator('#study-rows .placed').first.wait_for()
            p.locator('[data-stock=width]').fill('580')
            p.locator('#auto-place').click()
            p.locator('#study-map path').nth(3).wait_for(state='attached')
            snap('roll')
            p.locator('dialog form button').first.click()
            p.locator('#sheet-study').click()
            p.locator('#technical-sheet article').first.wait_for()
            snap('sheet')
            p.locator('dialog form button').first.click()
            nav('Export center','الطباعة والتصدير')
            p.locator('#plot-units').wait_for()
            snap('export')
            with p.expect_download() as dl:
                p.get_by_role('button',name='PLT',exact=True).click()
            assert dl.value.path().read_bytes().startswith(b'PK')
            p.locator('dialog form button').first.click()
            library()
            p.locator('.tile').filter(has_text='Seat / 01').click()
            tool(p,'move')
            click_point(p,[110,0])
            p.locator('#dim-panel summary').click()
            if not ar:
                p.locator('#dim-add').click()
                p.locator('#dimensions text').first.wait_for(state='attached')
            snap('dimension')
            p.locator('#length-rules').click()
            p.locator('#length-input').fill('1,0,0,235')
            p.locator('#length-check').click()
            p.locator('#length-view svg').wait_for()
            snap('rules')
            p.locator('dialog form button').first.click()
            nav('Settings','الإعدادات')
            p.locator('#animate-brand').wait_for(state='attached')
            snap('settings')
            print('PASS',lang,'illustrated flow and batch plot download')


if __name__=='__main__':
    main(scenario)
