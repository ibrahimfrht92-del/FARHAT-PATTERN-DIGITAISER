"""Exercise the Phase B/C editor using real Chromium input against a temporary store."""
import math
import os
from pathlib import Path
import subprocess
import sys

from playwright.sync_api import sync_playwright


class Editor:
    def __init__(self, page):
        self.page = page
        self.cad = page.locator('#cad')
        self.hint = page.locator('#hint')

    def tool(self, name):
        button = self.page.locator(f'[data-tool="{name}"]')
        button.click()
        assert button.get_attribute('aria-pressed') == 'true'

    def saved(self):
        return self.page.evaluate('async ()=>{await chain;return api("get",{id:part.id})}')

    def snapshot(self):
        document = self.saved()
        return {key:document.get(key) for key in ('version','paths','rings','lines','raw','extracted','reviewed')}

    def state(self):
        return self.page.evaluate('()=>({view:[...view],pending:[...pending]})')

    def anchor(self, node=0, kind='p'):
        target=self.cad.locator(f'[data-ring="0"][data-node="{node}"][data-key="{kind}"]')
        bounds=target.bounding_box()
        assert bounds is not None
        return bounds['x']+bounds['width']/2,bounds['y']+bounds['height']/2

    def in_canvas(self,x,y):
        b=self.cad.bounding_box()
        return b['x']+x*b['width'],b['y']+y*b['height']

    def from_world(self, p):
        return self.page.evaluate("""([x,y])=>{
            const point=new DOMPoint(x,y).matrixTransform(document.querySelector('#cad').getScreenCTM());
            return [point.x,point.y]
        }""",p)

    def edge(self, n=None):
        return self.page.evaluate("""n=>{
            const path=part.paths[0];
            if(n===null){
                const candidates=path.map((node,i)=>[i,node.k==='L'?dist(node.p,path[(i+1)%path.length].p):0]);
                n=candidates.sort((a,b)=>b[1]-a[1])[0][0];
            }
            const hit=document.querySelector(`#cad [data-ring="0"][data-seg="${n}"]`);
            const q=hit.getPointAtLength(hit.getTotalLength()/2).matrixTransform(hit.getScreenCTM());
            return {index:n,screen:[q.x,q.y],start:path[n].p,end:path[(n+1)%path.length].p};
        }""",n)

    def undo(self):
        self.page.get_by_role('button',name='Undo',exact=True).click()
        return self.snapshot()

    def redo(self):
        self.page.get_by_role('button',name='Redo',exact=True).click()
        return self.snapshot()


def interaction(e):
    p=e.page
    initial=e.snapshot()
    x,y=e.anchor()
    p.mouse.click(x,y)
    assert e.snapshot()==initial
    p.mouse.move(x,y);p.mouse.down();p.mouse.move(x+4,y+6)
    p.locator('#cad-preview circle').wait_for()
    assert e.snapshot()==initial
    e.cad.dispatch_event('pointercancel',{'pointerId':1,'pointerType':'mouse'})
    p.mouse.up()
    assert e.snapshot()==initial
    assert p.locator('#cad-preview circle').count()==0
    p.mouse.move(x,y);p.mouse.down();p.mouse.move(x+5,y+6);p.keyboard.press('Escape');p.mouse.up()
    assert e.snapshot()==initial
    print('PASS D01 no-motion keeps revision and D02 pointercancel/Escape discard drag')

    a=e.in_canvas(.38,.36)
    b=(a[0]+42,a[1]+32)
    e.tool('STITCH')
    p.mouse.click(*a,button='right')
    assert p.locator('#cad-context').is_visible() and not e.state()['pending']
    p.keyboard.press('Escape')
    p.mouse.click(*a)
    p.mouse.move(*b)
    p.locator('#cad-preview polyline').nth(1).wait_for()
    assert e.snapshot()==initial
    p.keyboard.press('Escape')
    assert not e.state()['pending'] and e.snapshot()==initial
    p.mouse.click(*a);p.keyboard.press('Enter')
    assert len(e.state()['pending'])==1 and e.snapshot()==initial
    e.tool('GRAIN')
    assert not e.state()['pending']
    for tool,expected in [('STITCH','STITCH'),('NOTCH','NOTCH'),('GRAIN','GRAIN')]:
        e.tool(tool)
        p.mouse.click(*a);p.mouse.click(*b)
        saved=e.snapshot()
        assert [row[0] for row in saved['lines']][-1]==expected
        assert len(saved['lines'][-1][1])==2
        assert e.undo()['lines']==initial['lines']
        assert e.redo()['lines']==saved['lines']
        e.undo()
    print('PASS D03 context menu, D04 keyboard cancellation and safe switching, D05 live stitch preview and all three markings')

    e.tool('measure')
    p.mouse.click(*a);p.mouse.click(*b)
    before=e.snapshot()
    length=float(e.hint.inner_text().split()[0])
    m=p.evaluate("""([a,b])=>Math.hypot(...b.map((x,i)=>x-a[i]))""",p.evaluate("""([a,b])=>[a,b].map(([x,y])=>{
       const p=new DOMPoint(x,y).matrixTransform(document.querySelector('#cad').getScreenCTM().inverse());
       return [p.x,p.y];
    })""",[a,b]))
    assert abs(length-m)<.011 and 'ΔX' in e.hint.inner_text()
    e.tool('length')
    edge=e.edge()
    p.mouse.click(*edge['screen'])
    assert 'mm' in e.hint.inner_text() and e.snapshot()==before
    print('PASS two-point measurement and segment length are in mm and do not save')

    e.tool('HOLE')
    p.mouse.click(*a);p.mouse.click(*b)
    p.get_by_role('button',name='Close cutout').click()
    assert 'at least three' in e.hint.inner_text() and e.snapshot()==before
    p.keyboard.press('Escape')
    # Centre of the fixture's outline is well inside this piece.
    center=p.evaluate('()=>mid([box()[0],box()[1]],[box()[2],box()[3]])')
    for dx,dy in [(-4,-4),(4,-4),(0,3)]:
        p.mouse.click(*e.from_world([center[0]+dx,center[1]+dy]))
    p.keyboard.press('Enter')
    hole=e.snapshot()
    assert len(hole['paths'])==len(before['paths'])+1 and len(hole['paths'][-1])==3
    assert e.undo()['paths']==before['paths']
    assert e.redo()['paths']==hole['paths']
    e.undo()
    # Four self-crossing points produce a topology rejection, with no new revision.
    baseline=e.snapshot()
    for dx,dy in [(-5,-5),(5,5),(5,-5),(-5,5)]:
        p.mouse.click(*e.from_world([center[0]+dx,center[1]+dy]))
    p.keyboard.press('Enter')
    assert e.snapshot()==baseline
    assert p.locator('#saved').inner_text().startswith('Edit rejected.')
    print('PASS D06 incomplete cutout feedback, Enter confirmation and atomic rejection of a crossed hole')

    e.tool('pan')
    start=e.state()['view']
    p.mouse.move(*a);p.mouse.down();p.mouse.move(a[0]+30,a[1]+25);p.mouse.up()
    panned=e.state()['view']
    assert panned!=start
    e.redo()
    assert e.state()['view']==panned
    e.undo()
    assert e.state()['view']==panned
    p.get_by_role('button',name='Fit board').click()
    assert e.state()['view']==[0,0,1500,1500]
    p.get_by_role('button',name='Fit pattern').click()
    assert e.state()['view']!=[0,0,1500,1500]
    p.locator('#snap').check()
    drift=p.evaluate("""([clientX,clientY])=>{
       const event=new WheelEvent('wheel',{clientX,clientY,deltaY:-100,cancelable:true});
       const before=rawPoint(event);
       document.querySelector('#cad').dispatchEvent(event);
       const after=rawPoint(event);
       return Math.max(...before.map((v,i)=>Math.abs(v-after[i])));
    }""",a)
    assert drift<.0002,drift
    p.locator('#snap').uncheck()
    p.get_by_role('button',name='Fit pattern').click()
    print('PASS D07 preserves pan through undo/redo; D08 grid snap leaves wheel anchor unchanged')


def geometry(e):
    p=e.page
    original=e.snapshot()
    edge=e.edge()
    n=edge['index']
    start,end=edge['start'],edge['end']
    assert math.dist(start,end)>10
    e.tool('move')
    p.mouse.click(*edge['screen'])
    assert e.cad.locator('[data-selected=true]').count()==1 and e.snapshot()==original
    targets=[e.edge(i) for i in range(len(original['paths'][0])) if i!=n]
    second=next(other for other in targets if p.evaluate(
        "([x,y,i])=>document.elementFromPoint(x,y)?.dataset.seg===String(i)",
        [*other['screen'],other['index']]))
    p.keyboard.down('Shift')
    p.mouse.click(*second['screen'])
    p.keyboard.up('Shift')
    assert e.cad.locator('[data-selected=true]').count()==2 and e.snapshot()==original
    bounds=p.evaluate('()=>box()')
    lo=e.from_world([bounds[0]-8,bounds[1]-8])
    hi=e.from_world([bounds[2]+8,bounds[3]+8])
    p.mouse.move(*lo)
    p.mouse.down()
    p.mouse.move(*hi)
    p.locator('#cad-preview rect').wait_for()
    p.mouse.up()
    assert e.cad.locator('[data-selected=true]').count()==len(original['paths'][0])
    assert e.snapshot()==original
    print('PASS single, additive and box selection keep the saved geometry')
    for tool in ('add','split'):
        e.tool(tool)
        p.mouse.click(*edge['screen'])
        after=e.snapshot()
        assert len(after['paths'][0])==len(original['paths'][0])+1
        assert math.dist(after['paths'][0][n+1]['p'],[(x+y)/2 for x,y in zip(start,end)])<.65
        assert after['raw']==original['raw'] and after['extracted']==original['extracted']
        if tool=='split':
            e.tool('join')
            p.mouse.click(*e.anchor(n+1))
            assert e.snapshot()['paths']==original['paths']
        else:
            e.tool('delete')
            p.mouse.click(*e.anchor(n+1))
            assert e.snapshot()['paths']==original['paths']
    print('PASS insert and remove line node, split and exact join through the UI')

    for tool,kind in [('curve','C'),('arc','A'),('vcut','L')]:
        e.tool(tool)
        p.mouse.click(*edge['screen'])
        midpoint=[(x+y)/2 for x,y in zip(start,end)]
        length=math.dist(start,end)
        # Place a small tip to one side of an existing straight edge.
        tip=[midpoint[0]+3*(end[1]-start[1])/length,midpoint[1]-3*(end[0]-start[0])/length]
        position=e.from_world(tip)
        p.mouse.move(*position)
        p.locator('#cad-preview path').wait_for()
        assert e.snapshot()['paths']==original['paths']
        p.mouse.click(*position)
        actual=e.snapshot()
        assert actual['version']>original['version']
        assert actual['paths'][0][n]['k']==kind
        if tool=='vcut':
            assert len(actual['paths'][0])==len(original['paths'][0])+3
            assert math.dist(actual['paths'][0][n+2]['p'],tip)<1
        if tool=='arc':
            assert 0<abs(actual['paths'][0][n]['b'])<1
        assert e.undo()['paths']==original['paths']
        assert e.redo()['paths']==actual['paths']
        e.undo()
    print('PASS Bézier, arc and V-cut preview, commit, numeric checks, undo and redo')

    for button in ('↻ 90°','Mirror'):
        p.get_by_role('button',name=button).click()
        changed=e.snapshot()
        assert changed['paths']!=original['paths']
        assert abs(e.saved()['metrics']['area']-e.saved_at_start_area)<.1
        assert e.undo()['paths']==original['paths']
    seam=p.locator('#seam-width')
    seam.click()
    seam.press('Control+a')
    seam.press('5')
    seam.press('Tab')
    stored=e.saved()
    assert stored.get('offset')==5 and stored['metrics']['seams'], (
        seam.input_value(),p.locator('#saved').inner_text(),p.locator('#toast').inner_text())

    e.undo()
    restored=e.saved()
    assert not restored.get('offset') and not restored['metrics']['seams']
    p.locator('#tol').fill('0.7')
    replace=p.get_by_role('button',name='Replace boundary from raw')
    replace.click()
    p.locator('#fit-back').click()
    assert e.saved()['version']==restored['version']
    replace.click()
    p.locator('#fit-review polygon').first.wait_for()
    if p.locator('#fit-confirm').count():
        assert p.locator('#fit-apply').is_disabled()
        p.locator('#fit-confirm').check()
    with p.expect_response(lambda r:r.url.endswith('/api/save')) as response:
        p.locator('#fit-apply').click()
    assert response.value.ok
    assert e.saved()['tolerance']==.7
    e.undo()
    for layer in ('extracted','raw','cut','hole','seam','STITCH','GRAIN','NOTCH','nodeSnap','snap'):
        control=p.locator('#'+layer)
        initial=control.is_checked()
        control.set_checked(not initial);control.set_checked(initial)
    opacity=p.locator('#alpha')
    opacity.press('End')
    opacity.press('ArrowLeft')
    assert e.cad.locator('image').get_attribute('opacity')=='0.99'
    e.tool('move')
    p.get_by_role('textbox').first.fill('B/C saved specimen')
    p.get_by_role('textbox').first.press('Tab')
    pattern=e.saved()
    assert pattern['name']=='B/C saved specimen'
    p.get_by_role('button',name='Review pattern').click()
    p.locator('#review-details').click()
    p.locator('#version').wait_for()
    p.get_by_role('button',name='Pattern editor').click()
    e.cad.wait_for()
    assert e.saved()['name']=='B/C saved specimen'
    print('PASS rotation, mirror, seam, refit, layer controls, opacity, naming and review round trip')
    other=p.context.new_page()
    try:
        other.goto('http://127.0.0.1:18731')
        other.locator('nav').get_by_role('button',name='Pattern library').click()
        other.get_by_role('button',name='B/C saved specimen',exact=False).click()
        other.locator('#name').fill('Saved in another tab')
        other.locator('#name').press('Tab')
        other.get_by_text('Saved · v',exact=False).wait_for()
        p.locator('#name').fill('Stale tab edit')
        p.locator('#name').press('Tab')
        assert e.saved()['name']=='Saved in another tab'
        assert p.locator('#saved').inner_text().startswith('Edit rejected.')
        print('PASS stale editor cannot overwrite a revision saved by another tab')
    finally:
        other.close()
    p.get_by_role('button',name='Pattern library').click()
    p.get_by_role('button',name='Saved in another tab',exact=False).click()


def run(page):
    page.set_default_timeout(15000)
    page.goto('http://127.0.0.1:18731')
    page.evaluate("localStorage.cadUnit = 'mm'")
    page.get_by_role('button',name='Run synthetic sample').click()
    page.get_by_text('Edit piece 1').first.click()
    page.locator('#cad [data-key=p]').first.wait_for()
    editor=Editor(page)
    editor.saved_at_start_area=editor.saved()['metrics']['area']
    bounds=editor.cad.bounding_box()
    assert bounds['width']>=850 and bounds['height']>=650
    print('1366×768 drawing workspace',bounds)
    interaction(editor)
    geometry(editor)
    directory=os.environ.get('FARAHAT_AUDIT_SCREENSHOTS')
    if directory:
        Path(directory).mkdir(parents=True,exist_ok=True)
        page.screenshot(path=Path(directory)/'bc-editor-en.png')
    page.get_by_role('button',name='العربية',exact=True).click()
    page.wait_for_selector('.hero')
    assert page.locator('html').get_attribute('dir')=='rtl'
    page.locator('nav').get_by_role('button',name='مكتبة الاسطمبات').click()
    page.get_by_role('button',name='Saved in another tab',exact=False).click()
    editor.cad.wait_for()
    page.set_viewport_size({'width':1024,'height':700})
    assert editor.cad.bounding_box()['width']>550
    editor.tool('measure')
    assert 'قياس' in editor.hint.inner_text()
    assert not page.locator('#close-hole').is_visible()
    print('PASS Arabic RTL reload and compact editor at 1024×700')
    if os.environ.get('FARAHAT_AUDIT_SCREENSHOTS'):
        output=Path(os.environ['FARAHAT_AUDIT_SCREENSHOTS'])
        output.mkdir(parents=True,exist_ok=True)
        page.screenshot(path=output/'bc-editor-ar-compact.png')


def main():
    with subprocess.Popen([sys.argv[1],'tests/servers.py'],stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE,cwd=Path.cwd()) as server:
        try:
            assert server.stdout.readline().strip()==b'ready'
            with sync_playwright() as pw:
                browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'))
                print('Chromium',browser.version,flush=True)
                context=browser.new_context(viewport={'width':1366,'height':768})
                page=context.new_page()
                errors=[]
                page.on('pageerror',lambda exc:errors.append(str(exc)))
                try:
                    run(page)
                    assert not errors,errors
                finally:
                    browser.close()
        finally:
            server.stdin.close()
            server.wait(timeout=10)


if __name__=='__main__':
    main()
