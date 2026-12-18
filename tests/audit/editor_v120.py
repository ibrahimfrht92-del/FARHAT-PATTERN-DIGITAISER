"""Planning-only V1.2.0 characterisation against unmodified editor code.

Run from the project root using a Playwright-enabled Python and pass the app
Python interpreter. Assertions describe current behaviour, including defects.
"""
import os
from pathlib import Path
import subprocess
import sys

from playwright.sync_api import sync_playwright

ROOT = Path.cwd()


def audit(page):
    page.set_default_timeout(12000)
    page.goto('http://127.0.0.1:18731')
    page.get_by_role('button',name='Run synthetic sample').click()
    page.get_by_text('Edit piece 1').first.click()
    cad=page.locator('#cad')
    cad.locator('[data-key=p]').first.wait_for()
    viewport=cad.bounding_box()
    print(f"1366x768 canvas bounds CSS px {viewport}")
    state=page.evaluate("""async () => {
        await chain;
        const saved=await api('get',{id:part.id});
        return {version:saved.version, paths:saved.paths, lines:saved.lines};
    }""")
    first=cad.locator('[data-key=p]').first
    first.click()
    click=page.evaluate("""async () => {
        await chain;
        const saved=await api('get',{id:part.id});
        return {version:saved.version,paths:saved.paths};
    }""")
    assert click['paths']==state['paths'] and click['version']==state['version']+1
    print(f"D01 no-motion node click resaved identical paths as revision {click['version']}")

    first=cad.locator('[data-key=p]').first.bounding_box()
    x,y=first['x']+first['width']/2,first['y']+first['height']/2
    page.mouse.move(x,y)
    page.mouse.down()
    page.mouse.move(x+4,y+5)
    cad.dispatch_event('pointercancel',{'pointerId':1,'pointerType':'mouse'})
    page.mouse.up()
    cancel=page.evaluate("""async () => {
        await chain;
        const saved=await api('get',{id:part.id});
        return {version:saved.version,paths:saved.paths};
    }""")
    assert cancel['version']==click['version']+1 and cancel['paths']!=click['paths']
    print(f"D02 injected pointercancel persisted the dragged node as revision {cancel['version']}")

    page.locator('[data-tool=STITCH]').click()
    bounds=cad.bounding_box()
    a=(bounds['x']+bounds['width']*.4,bounds['y']+bounds['height']*.4)
    b=(a[0]+42,a[1]+32)
    page.mouse.click(*a,button='right')
    assert page.evaluate('pending.length')==1
    page.keyboard.press('Escape')
    assert page.evaluate('pending.length')==1
    preview=cad.inner_html()
    page.mouse.move(*b)
    assert cad.inner_html()==preview
    page.keyboard.press('Enter')
    assert page.evaluate('pending.length')==1
    page.mouse.click(*b)
    after=page.evaluate("""async () => {
        await chain;
        return (await api('get',{id:part.id})).lines;
    }""")
    assert len(after)==len(state['lines'])+1 and after[-1][0]=='STITCH'
    print('D03 right-click queued an input and left-click subsequently persisted a stitch')
    print('D04 Escape and Enter did not change the pending operation')
    print('D05 moving the cursor did not show a live next segment')

    page.locator('[data-tool=HOLE]').click()
    page.mouse.click(*a)
    page.mouse.click(*b)
    page.get_by_role('button',name='Close',exact=True).click()
    assert page.evaluate('pending.length')==2
    print('D06 Close on a two-point cutout left pending points without feedback')
    page.locator('[data-tool=measure]').click()
    assert page.evaluate('pending.length')==0
    page.mouse.click(*a)
    page.mouse.click(*b)
    hint=page.locator('#hint').inner_text()
    assert 'ΔX' in hint and 'ΔY' in hint
    print('Control tool switching cleared pending points and two-click measuring displayed a result')

    page.locator('[data-tool=pan]').click()
    start=page.evaluate('view.slice()')
    page.mouse.move(*a)
    page.mouse.down()
    page.mouse.move(a[0]+30,a[1]+25)
    page.mouse.up()
    panned=page.evaluate('view.slice()')
    assert panned!=start
    page.locator('#tools button[title=Undo]').click()
    page.evaluate('()=>chain')
    assert page.evaluate('view.slice()')!=panned
    print('D07 Undo reset the panned view')

    page.locator('[data-tool=measure]').click()
    page.locator('#snap').check()
    measured=page.evaluate("""([x,y]) => {
        const snap=document.getElementById('nodeSnap');
        snap.checked=false;
        const toWorld=()=> {
            const p=new DOMPoint(x,y).matrixTransform(svg.getScreenCTM().inverse());
            return [p.x,p.y];
        };
        const rawBefore=toWorld();
        // Select a subpixel test point with deterministic non-integer world coordinates.
        x+=.37; y+=.17;
        const before=toWorld();
        svg.dispatchEvent(new WheelEvent('wheel',{clientX:x,clientY:y,deltaY:-100,cancelable:true}));
        return {before,after:toWorld(),rawBefore};
    }""",a)
    shift=max(abs(x-y) for x,y in zip(measured['before'],measured['after']))
    assert shift>.0001
    print(f"D08 grid snapping moved the wheel zoom anchor by {shift:.6f} mm on the largest axis")

    page.get_by_role('button',name='العربية',exact=True).click()
    page.wait_for_selector('.hero')
    assert page.locator('html').get_attribute('dir')=='rtl'
    print('Control Arabic language switch set RTL')


def main():
    with subprocess.Popen([sys.argv[1],'tests/servers.py'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,cwd=ROOT) as server:
        try:
            assert server.stdout.readline().strip()==b'ready'
            with sync_playwright() as pw:
                browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'))
                print('Chromium',browser.version)
                page=browser.new_page(viewport={'width':1366,'height':768})
                errors=[]
                page.on('pageerror',lambda exc:errors.append(str(exc)))
                audit(page)
                assert not errors,errors
                browser.close()
        finally:
            server.stdin.close()
            server.wait(timeout=10)


if __name__=='__main__':
    main()
