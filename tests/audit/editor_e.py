"""Exercise Phase E through the real UI, with independently known mm coordinates."""
import math
import os
from pathlib import Path
import subprocess
import sys

from editor_d import Workspace, create_manual
from playwright.sync_api import sync_playwright


def click_point(page, xy):
    x,y=screen_point(page,xy)
    page.mouse.click(x,y)


def screen_point(page,xy):
    return page.evaluate("""([x,y])=>{
        const p=new DOMPoint(x,y).matrixTransform(document.querySelector('#cad').getScreenCTM())
        return [p.x,p.y]
    }""",xy)


def tool(page, key):
    page.locator(f'#tools [data-tool="{key}"]').click()


def exact(page,a,b,system='absolute'):
    if not page.locator('#precision-panel').evaluate('(node)=>node.open'):
        page.locator('#precision-panel > summary').click()
    page.locator('#precision-system').select_option(system)
    page.locator('#precision-first').fill(str(a))
    page.locator('#precision-second').fill(str(b))
    page.get_by_role('button',name='Enter exact point').click()


def points(page):
    return page.evaluate('()=>structuredClone(pending)')


def snapping(work):
    p=work.page
    work.draw('line',[(30,65),(70,65)])
    work.draw('line',[(50,55),(50,75)])
    work.draw('circle',[(130,32),(140,32)])
    work.draw('line',[(134,37),(136,37)])
    assert len(work.saved()['construction'])==4
    p.locator('#precision-panel > summary').click()
    for kind,click,expected,epsilon in [
        ('endpoint',[31,66],[30,65],1e-9),
        ('vertex',[6,6],[5,5],1e-9),
        ('midpoint',[96,6],[95,5],1e-9),
        ('intersection',[51,66],[50,65],1e-9),
        ('center',[131,33],[130,32],1e-8),
        ('nearest',[72,6],[72,5],.5),
    ]:
        tool(p,'measure')
        p.locator('#precision-snap').select_option(kind)
        # Wait for panel layout, then traverse the viewport with actual mouse events.
        p.evaluate('()=>document.fonts.ready')
        p.locator('#cad').hover()
        x,y=screen_point(p,click)
        print('snap',kind,x,y,flush=True)
        p.mouse.move(x,y,steps=6)
        p.locator('.snap-candidate').wait_for()
        click_point(p,click)
        assert math.dist(points(p)[0],expected)<epsilon,(kind,points(p))
    p.locator('#precision-radius').fill('2')
    p.locator('#precision-snap').select_option('intersection')
    tool(p,'measure')
    p.mouse.move(*screen_point(p,[135,37]))
    assert not p.locator('.snap-candidate').count(), 'arc chord treated as an intersection'
    p.locator('#precision-snap').select_option('vertex')
    tool(p,'measure')
    click_point(p,[6,6])
    assert math.dist(points(p)[0],[6,6])<.5
    p.locator('#precision-snap').select_option('')
    p.locator('#snap').check()
    p.locator('#precision-grid').fill('5')
    tool(p,'measure')
    click_point(p,[43.5,42])
    assert points(p)==[[45,40]]
    p.locator('#snap').uncheck()
    p.locator('#precision-ortho').check()
    tool(p,'measure')
    exact(p,20,30)
    click_point(p,[43,33])
    assert points(p)[1][1]==30
    exact(p,20,30)
    exact(p,3,4,'relative')
    assert points(p)==[[20,30],[23,34]]
    assert '5.00 mm' in p.locator('#hint').inner_text()
    p.locator('#precision-ortho').uncheck()
    tool(p,'ANGLE')
    exact(p,22,20)
    exact(p,20,20)
    exact(p,2,90,'polar')
    assert math.dist(points(p)[2],[20,22])<1e-10
    assert '90.00°' in p.locator('#hint').inner_text()
    print('PASS endpoint, vertex, midpoint, intersection, centre, nearest, adjustable radius/grid, ortho, Cartesian/relative/polar and angle')


def edge_allowance(work):
    p=work.page
    tool(p,'move')
    click_point(p,[95,5])
    p.locator('#upholstery-panel > summary').click()
    p.locator('#edge-width').fill('8')
    p.get_by_role('button',name='Apply to selected edges').click()
    saved=work.saved()
    assert saved['metrics']['edge_seams']==[[[5,-3],[185,-3]]]
    p.locator('.cad-edge-seam').wait_for(state='attached')
    assert saved['rings']==[[[5,5],[185,5],[185,125],[5,125]]]
    assert not saved['reviewed']
    p.get_by_role('button',name='Undo',exact=True).click()
    assert work.saved()['edge_allowances']==[]
    p.get_by_role('button',name='Redo',exact=True).click()
    assert work.saved()['edge_allowances']==saved['edge_allowances']
    tool(p,'move')
    click_point(p,[185,75])
    p.locator('#edge-width').fill('12')
    p.get_by_role('button',name='Apply to selected edges').click()
    updated=work.saved()
    assert updated['metrics']['edge_seams'][1]==[[197,5],[197,125]]
    tool(p,'split')
    click_point(p,[95,5])
    assert work.saved()['version']==updated['version']
    assert 'Edge changed' in p.locator('#toast').inner_text()
    p.locator('nav').get_by_role('button',name='Pattern library').click()
    p.get_by_role('button',name='Manual test outline',exact=False).click()
    assert work.saved()['edge_allowances']==updated['edge_allowances']
    print('PASS per-edge widths and outward direction, no cut change, undo/redo, stale-edge rejection and reopen')


def upholstery(work):
    p=work.page
    p.locator('#notchWidth').fill('10')
    tool(p,'ucut')
    click_point(p,[90,125])
    exact(p,90,115)
    saved=work.saved()
    arc=next((n for n in saved['paths'][0] if n['k']=='A'),None)
    assert arc is not None,(p.locator('#hint').inner_text(),p.locator('#toast').inner_text())
    assert arc['p']==[95,120] and arc['b']==-1
    assert any(abs(x-90)<.5 and abs(y-115)<.03 for x,y in saved['rings'][0])
    n=next(i for i,point in enumerate(saved['paths'][0]) if point['k']=='A')
    assert math.isclose(saved['metrics']['segments'][0][n]['radius'],5)
    tool(p,'ucut')
    click_point(p,[120,125])
    exact(p,120,130)
    assert work.saved()['version']==saved['version']
    assert 'inside' in p.locator('#hint').inner_text()
    p.keyboard.press('Escape')
    tool(p,'CIRCLE_HOLE')
    exact(p,25,35)
    exact(p,29,35)
    hole=work.saved()
    assert len(hole['paths'])==2 and all(n['k']=='A' for n in hole['paths'][1])
    assert math.isclose(hole['metrics']['segments'][1][0]['radius'],4)
    tool(p,'CIRCLE_HOLE')
    exact(p,184,70)
    exact(p,189,70)
    assert work.saved()['version']==hole['version']
    assert 'Invalid geometry' in p.locator('#toast').inner_text()
    tool(p,'ALIGN')
    exact(p,75,35)
    marked=work.saved()
    assert marked['lines'][-2:]==[['ALIGN',[[72,35],[78,35]]],['ALIGN',[[75,32],[75,38]]]]
    assert marked['paths']==hole['paths']
    key=marked['id']
    url=f'http://127.0.0.1:18731/export/dxf?id={key}'
    assert p.request.get(url).status==400
    p.get_by_role('button',name='Review pattern').click()
    p.locator('#review-details').click()
    p.locator('#manual-reviewed').check()
    with p.expect_response(lambda r:r.url.endswith('/api/save')) as response:
        p.get_by_role('button',name='Save review').click()
    assert response.value.ok
    dxf=p.request.get(url)
    assert dxf.ok and all(layer in dxf.body() for layer in [b'EDGE_SEAM',b'CUT',b'HOLE',b'ALIGN'])
    exported=p.request.get(url.replace('/dxf','/json')).json()
    assert exported['edge_allowances']==marked['edge_allowances'] and exported['metrics']['status']=='unverified'
    print('PASS native U notch, circular hole, alignment mark, rejected outside cuts and DXF layer readback')
    if os.environ.get('FARAHAT_AUDIT_SCREENSHOTS'):
        p.locator('#toast').wait_for(state='hidden')
        p.locator('nav').get_by_role('button',name='Pattern editor').click()
        p.locator('.cad-edge-seam').first.wait_for(state='attached')
        p.screenshot(path=Path(os.environ['FARAHAT_AUDIT_SCREENSHOTS'])/'phase-e-upholstery.png')

    p.locator('nav').get_by_role('button',name='Quality inspection').click()
    p.get_by_role('button',name='Duplicate',exact=True).click()
    p.locator('#name[value="Manual test outline • 2"]').wait_for()
    clone=work.saved()
    assert clone['id']!=key and not clone['reviewed']
    p.get_by_role('button',name='Mirror').click()
    mirrored=work.saved()
    assert mirrored['metrics']['edge_seams'][1]==[[-7,5],[-7,125]]
    assert p.request.get(url).ok
    p.get_by_role('button',name='العربية',exact=True).click()
    p.locator('nav').get_by_role('button',name='مكتبة الاسطمبات').click()
    p.get_by_role('button',name='Manual test outline • 2',exact=False).click()
    p.get_by_text('الدقة والمحاذاة',exact=True).click()
    p.get_by_text('أدوات التنجيد',exact=True).click()
    assert p.locator('html').get_attribute('dir')=='rtl'
    assert p.get_by_role('button',name='طبّق على الأضلاع المحددة').is_visible()
    print('PASS mirrored duplicate keeps its guides and original stays reviewed; Arabic RTL precision and upholstery')


def main():
    with subprocess.Popen([sys.argv[1],'tests/servers.py'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as server:
        try:
            assert server.stdout.readline().strip()==b'ready'
            with sync_playwright() as pw:
                browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'))
                page=browser.new_page(viewport={'width':1366,'height':768})
                page.set_default_timeout(12000)
                errors=[]
                page.on('pageerror',lambda exc:errors.append(str(exc)))
                work=Workspace(page)
                create_manual(work)
                snapping(work)
                edge_allowance(work)
                upholstery(work)
                assert not errors,errors
                browser.close()
        finally:
            server.stdin.close()
            server.wait(timeout=10)


if __name__=='__main__':
    main()
