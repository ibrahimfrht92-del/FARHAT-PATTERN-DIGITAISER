"""Screen-space closure and in-editor review with real Chromium pointer input."""
import os
from editor_v131 import main
from editor_d import Workspace
from calibration_v131 import source, acquire
from pathlib import Path
import tempfile


def scenario(p):
    p.goto('http://127.0.0.1:18731')
    work=Workspace(p)
    nav=p.locator('nav')
    def visit(name):
        nav.get_by_role('button',name=name,exact=True).click()

    def begin():
        visit('Pattern library')
        p.get_by_role('button',name='New manual pattern').click()
        p.locator('#cad-kind').select_option('polygon')
        p.get_by_role('button',name='Start drawing').click()

    def review(text):
        p.locator('#review-drawing').click()
        p.locator('#review-text').filter(has_text=text).wait_for()
        assert p.locator('#cad').is_visible()

    for steps in [0,4,-3]:
        begin()
        box=p.locator('#cad').bounding_box()
        x,y=round(box['x']+box['width']*.38),round(box['y']+box['height']*.4)
        p.mouse.move(x,y)
        for _ in range(abs(steps)):
            p.mouse.wheel(0,-100 if steps>0 else 100)
        p.wait_for_timeout(150)
        for dx,dy in [(0,0),(130,0),(130,105),(0,105)]:
            p.mouse.click(x+dx,y+dy)
        points=p.evaluate('pending')
        if steps==0:
            review('Unfinished')
            visit('Dashboard')
            visit('Pattern editor')
            p.locator('#drawing-start').wait_for()
            assert p.evaluate('pending')==points
            assert p.locator('#cad-kind').input_value()=='polygon'
        p.mouse.move(x+14,y)
        p.locator('#drawing-start[data-near=false]').wait_for()
        p.mouse.move(x+8,y)
        p.locator('#drawing-start[data-near=true]').wait_for()
        if screenshot_dir := os.getenv("FARAHAT_RELEASE_SCREENSHOTS"):
            p.screenshot(path=f"{screenshot_dir}/closure-preview.png")
        p.mouse.click(x+8,y)
        p.locator('#cad-visible').wait_for(state='attached')
        doc=work.saved()
        assert [n['p'] for n in doc['paths'][0]]==points
        p.mouse.move(x+60,y+60)
        assert p.evaluate('pending.length===0 && mode==="move"')
        assert not p.locator('#cad-preview path,#drawing-start').count()
        review('Closed outline')
        if screenshot_dir := os.getenv("FARAHAT_RELEASE_SCREENSHOTS"):
            p.screenshot(path=f"{screenshot_dir}/review-in-editor.png")
        assert 'camera' not in p.locator('#review-text').inner_text().lower()
        p.get_by_role('button',name='Continue editing').click()
        assert work.saved()['paths']==doc['paths']
        print('PASS closure and review at wheel steps',steps)
    begin()
    for dx,dy in [(0,0),(130,105),(130,0),(0,105)]:
        p.mouse.click(x+dx,y+dy)
    p.mouse.click(x+4,y)
    p.locator('#review-location').wait_for()
    assert p.evaluate('pending.length===4 && !part.id')
    print('PASS crossing rejected and marked, draft retained')
    p.keyboard.press('Escape')
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'image.png'
        source(p,path)
        acquire(p,path,'auto')
        p.locator('#queue > section').first.get_by_role('button',name='Edit piece').first.click()
        review('Set pattern dimensions')
        key=work.saved()['id']
        assert p.request.get('http://127.0.0.1:18731/export/dxf?id='+key).status==400
        p.locator('#set-size').click()
        p.locator('#size-dialog').wait_for()
        print('PASS image review, direct sizing and blocked export')


if __name__=='__main__':
    main(scenario)
