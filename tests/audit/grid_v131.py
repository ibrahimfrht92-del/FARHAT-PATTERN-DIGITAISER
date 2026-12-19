"""Grid reference fallback and calibrated scale from a generated flat image."""
from pathlib import Path
import tempfile

from calibration_v131 import acquire, point, save_screen, source
from editor_v131 import main


def grid(page):
    page.goto('http://127.0.0.1:18731')
    with tempfile.TemporaryDirectory() as directory:
        path=Path(directory)/'synthetic-grid-reference-outline.png'
        source(page,path)
        acquire(page,path,'grid')
        page.get_by_role('button',name='Place calibration references').first.click()
        page.get_by_role('button',name='Suggest grid corners').click()
        page.get_by_text('Grid is ambiguous.',exact=False).wait_for()
        page.locator('#ref-units').select_option('cm')
        page.locator('#ref-spacing').fill('1')
        page.locator('#ref-width').fill('39')
        page.locator('#ref-height').fill('29')
        for i,(x,y,u,v) in enumerate([(10,10,0,0),(790,10,39,0),(790,590,39,29),
                                       (10,590,0,29),(210,310,10,15),(610,210,30,10)],1):
            point(page,'#calibration-image',x,y)
            page.get_by_label(f'X {i}',exact=True).fill(str(u))
            page.get_by_label(f'Y {i}',exact=True).fill(str(v))
            if i>4:
                page.get_by_label(f'Check {i}',exact=True).check()
        save_screen(page,'F-grid-fallback-en.png')
        page.get_by_role('button',name='Calibrate and extract').click()
        page.locator('#queue > section').first.get_by_role('button',name='Edit piece',exact=False).click()
        page.locator('#cad').wait_for()
        report=page.evaluate('()=>part.calibration')
        assert report['method']=='grid' and report['spacing_mm']==10
        assert report['check_max']<1
        print('PASS ambiguous automatic grid detection falls back to selected intersections and explicit cm spacing')


if __name__=='__main__':
    main(grid)
