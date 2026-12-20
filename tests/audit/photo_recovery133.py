from editor_v131 import main
from calibration_v131 import source,point
from pathlib import Path
from tempfile import TemporaryDirectory

def scenario(p):
    p.goto('http://127.0.0.1:18731')
    with TemporaryDirectory() as d:
        path=Path(d)/'test.png'
        source(p,path)
        p.locator('nav').get_by_role('button',name='New digitization').click()
        p.locator('#import-method').select_option('free')
        p.locator('#import-trace').select_option('manual')
        p.locator('#files').set_input_files(str(path))
        p.get_by_role('button',name='Trace outline in pixels').first.click()
        for xy in [(130,140),(640,140),(505,450)]:
            point(p,'#cad',*xy)
        before=p.evaluate('[part.draftSource,pending,part.pixelJob]')
        p.locator('.workmenus summary').first.click()
        p.get_by_text('Save all drafts').click()
        p.keyboard.press('Escape')
        p.reload()
        p.get_by_text('Recover drawing').first.click()
        p.locator('#cad').wait_for()
        after=p.evaluate('[part.draftSource,pending,part.pixelJob]')
        assert before[:2]==after[:2] and before[2]!=after[2]
        p.get_by_role('button',name='Finish drawing',exact=True).click()
        p.locator('#cad-visible').wait_for(state='attached')
        assert p.evaluate("part.calibration.units")== 'px'
        print('PASS restored coordinates and original from separate job; units remain px')
if __name__=='__main__':
    main(scenario)
