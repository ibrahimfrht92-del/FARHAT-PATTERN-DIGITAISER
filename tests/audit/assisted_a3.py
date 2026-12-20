"""Browser workflow from the default upload to local correction and review."""
from pathlib import Path
import os
import tempfile
from calibration_v131 import source
from editor_v131 import main


def scenario(page):
    page.goto('http://127.0.0.1:18731')
    with tempfile.TemporaryDirectory() as temp:
        path=Path(temp)/'ordinary.png'
        source(page,path)
        page.locator('nav').get_by_role('button',name='New digitization').click()
        assert page.locator('#import-method').input_value()=='auto'
        page.locator('#files').set_input_files(str(path))
        queue=page.locator('#queue > section').first
        queue.get_by_role('button',name='Edit piece',exact=False).first.wait_for()
        queue.get_by_role('button',name='Assisted correction',exact=False).click()
        svg=page.locator('#mask')
        svg.scroll_into_view_if_needed()

        def drag(start,end):
            for i,pt in enumerate([start,end]):
                x,y=svg.evaluate("""(node,p)=>{
                    const v=new DOMPoint(...p).matrixTransform(node.getScreenCTM())
                    return [v.x,v.y]
                }""",pt)
                page.mouse.move(x,y,steps=5)
                if i==0:
                    page.mouse.down()
            page.mouse.up()

        page.locator('#region').click()
        drag((70,80),(720,500))
        page.locator('#paper-level').fill('150')
        page.locator('#fg').click()
        drag((202,200),(220,220))
        page.locator('#preview-mask').click()
        page.locator('#outlines polygon').first.wait_for()
        assert len(page.evaluate("api('list')"))==1
        if screenshot_dir := os.getenv('FARAHAT_RELEASE_SCREENSHOTS'):
            page.screenshot(path=Path(screenshot_dir)/'assisted-extraction.png')
        page.locator('#apply').click()
        page.wait_for_function("async()=> (await api('list')).length===2")
        queue.get_by_role('button',name='Edit piece',exact=False).first.click()
        page.locator('#set-size').wait_for()
        piece=page.evaluate('part')
        assert piece['calibration']['units']=='px'
        assert piece['calibration']['region'] and piece['strokes']
        assert page.request.get('http://127.0.0.1:18731/export/dxf?id='+piece['id']).status==400
        print('PASS markerless default, ROI, threshold, brush, preview, new copy and blocked DXF')


if __name__=='__main__':
    main(scenario)
