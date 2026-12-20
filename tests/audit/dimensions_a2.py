"""A2 browser acceptance against the isolated application."""
import os
import tempfile
from pathlib import Path
from calibration_v131 import source, point
from editor_d import Workspace
from editor_e import tool, exact, screen_point
from editor_v131 import main


def scenario(p):
    p.goto('http://127.0.0.1:18731')
    work = Workspace(p)
    nav = p.locator('nav')
    with tempfile.TemporaryDirectory() as tmp:
        image = Path(tmp)/'piece.png'
        source(p,image)
        nav.get_by_role('button',name='New digitization').click()
        p.locator('#import-method').select_option('free')
        p.locator('#import-trace').select_option('manual')
        p.locator('#files').set_input_files(str(image))
        p.get_by_role('button',name='Trace outline in pixels').first.click()
        p.locator('#set-size').click()
        p.locator('#size-length').fill('50')
        p.locator('#size-width').fill('30')
        p.locator('#apply-size').click()
        for x,y in [(125,120),(625,120),(625,420),(125,420)]:
            point(p,'#cad',x,y)
        p.get_by_role('button',name='Finish drawing',exact=True).click()
        p.locator('#size-dialog').wait_for()
        assert p.locator('#size-length').input_value()=='50'
        p.locator('#size-cancel').click()
        first=work.saved()
        x,y=screen_point(p,first['paths'][0][0]['p'])
        p.mouse.move(x,y)
        p.mouse.down()
        p.mouse.move(x+12,y+12,steps=5)
        p.mouse.up()
        assert first['paths']!=work.saved()['paths']
        tool(p,'curve')
        point(p,'#cad',625,270)
        exact(p,585,270)
        tool(p,'CIRCLE_HOLE')
        exact(p,300,250)
        exact(p,320,250)
        edited=work.saved()
        assert len(edited['paths'])==2 and any(n['k']=='C' for n in edited['paths'][0])
        print('PASS saved pixel edits, curve and hole')
        p.locator('#set-size').click()
        p.locator('#size-length').fill('50')
        p.locator('#size-width').fill('20')
        assert p.locator('#apply-size').is_disabled()
        if screenshot_dir := os.getenv("FARAHAT_RELEASE_SCREENSHOTS"):
            p.screenshot(path=f"{screenshot_dir}/dimension-preview.png")
        p.locator('#size-back').click()
        assert work.saved()['paths']==edited['paths']
        p.locator('#set-size').click()
        for k,field in [('width','length'),('height','width')]:
            p.locator('#size-'+field).fill(str(edited['metrics'][k]/20))
        p.locator('#apply-size').click()
        p.locator('#drawing-unit').wait_for()
        sized=work.saved()
        assert sized['id']==edited['id']
        for old,new in zip(edited['paths'],sized['paths'],strict=True):
            for a,b in zip(old,new,strict=True):
                assert a['k']==b['k']
                for key in ('p','c','d'):
                    if key in a:
                        assert all(abs(x/2-y)<1e-7 for x,y in zip(a[key],b[key]))
        p.locator('#drawing-unit').select_option('in')
        p.locator('#drawing-unit').select_option('mm')
        p.locator('#seam-width').fill('5')
        p.locator('#seam-width').press('Tab')
        assert work.saved()['metrics']['seams']
        nav.get_by_role('button',name='Pattern library').click()
        p.get_by_role('button',name=sized['name']).first.click()
        p.locator('#drawing-unit').wait_for()
        assert work.saved()['paths']==sized['paths']
        assert len(p.evaluate("api('list')"))==1
        print('PASS consent gate, cancel, proportional transform, units, seam and reopen')
        p.locator('#set-size').click()
        p.locator('#size-axis').select_option('y')
        p.locator('#size-unit').select_option('cm')
        p.locator('#size-length').fill('17')
        p.locator('#size-width').fill('30')
        p.locator('#stretch').check()
        p.locator('#apply-size').click()
        p.locator('#size-dialog').wait_for(state='detached')
        stretched=work.saved()
        assert abs(stretched['metrics']['width']-300)<.05
        assert abs(stretched['metrics']['height']-170)<.05
        assert len(stretched['paths'][1])>4
        print('PASS explicit stretch, vertical length and transformed hole')
        nav.get_by_role('button',name='Quality inspection').click()
        p.locator('#version').select_option(str(edited['version']))
        p.get_by_role('button',name='Restore as new version').click()
        p.locator('#editor-review').filter(has_text='Pixel draft').wait_for()
        assert work.saved()['paths']==edited['paths']
        nav.get_by_role('button',name='Quality inspection').click()
        p.locator('#draft-method').select_option('manual')
        p.get_by_role('button',name='Start calibration').click()
        p.get_by_role('button',name='Place calibration references').first.click()
        p.locator('#ref-width').fill('340')
        p.locator('#ref-height').fill('250')
        for i,(x,y) in enumerate([(10,10),(740,10),(740,500),(10,500),(200,300),(620,220)],1):
            point(p,'#calibration-image',x,y)
            for axis,v in [('X',x),('Y',y)]:
                scale=1+0.00015*(x-10)
                p.get_by_label(f'{axis} {i}',exact=True).fill(str((v-10)/2/scale))
            if i>4:
                p.get_by_label(f'Check {i}',exact=True).check()
        p.locator('#ref-submit').click()
        p.locator('#drawing-unit').wait_for()
        advanced=work.saved()
        assert advanced['id']==edited['id'] and len(advanced['paths'])==2
        assert advanced['calibration']['curve_tolerance_mm']==.02
        for node in edited['paths'][0]:
            x,y=node['p']
            scale=2*(1+.00015*(x-10))
            assert any(abs(a-(x-10)/scale)<1 and abs(b-(y-10)/scale)<1 for a,b in advanced['rings'][0])
        assert len(p.evaluate("api('list')"))==1
        print('PASS original restored and advanced references applied to same edited drawing')


if __name__=='__main__':
    main(scenario)
