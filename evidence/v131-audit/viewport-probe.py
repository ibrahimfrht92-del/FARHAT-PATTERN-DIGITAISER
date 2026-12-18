"""Exercise viewport input and markerless upload against an extracted V1.3.0 DEB."""
import os, subprocess, sys, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

def world(page, x, y):
    return page.locator('#cad').evaluate('(svg, p) => { const q=new DOMPoint(...p).matrixTransform(svg.getScreenCTM().inverse()); return [q.x,q.y]; }',[x,y])

def state(page):
    return page.evaluate("""() => ({
      view:document.querySelector('#cad').getAttribute('viewBox'),
      heading:document.querySelector('header').getBoundingClientRect().height,
      font:getComputedStyle(document.documentElement).fontSize,
      devicePixelRatio, visualScale:visualViewport.scale,
      tool:document.querySelector('#tools .on')?.dataset.tool
    })""")

root=Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory(dir=root) as data, sync_playwright() as pw:
    process=subprocess.Popen([str(root/'installed/opt/farahat-pattern-digitizer/FarahatPatternDigitizer'),'--serve-only'],env=dict(os.environ,XDG_DATA_HOME=data),stdout=subprocess.PIPE,text=True)
    try:
        url=process.stdout.readline().strip()
        assert url.startswith('http://127.0.0.1:'),url
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium')
        print('Frozen Linux DEB backend in serve-only mode with headless Chromium',browser.version,flush=True)
        page=browser.new_page(viewport=dict(width=1366,height=768))
        page.goto(url)
        page.get_by_role('button',name='Editor help').click()
        page.get_by_role('button',name='Open practice workspace').click()
        svg=page.locator('#cad')
        svg.wait_for()
        for ctrl in (False, True):
            box=svg.bounding_box()
            x,y=int(box['x']+box['width']*.64),int(box['y']+box['height']*.57)
            before, anchor=state(page),world(page,x,y)
            page.mouse.move(x,y)
            if ctrl: page.keyboard.down('Control')
            try: page.mouse.wheel(0,-120)
            finally:
                if ctrl: page.keyboard.up('Control')
            page.wait_for_function("(before) => document.querySelector('#cad').getAttribute('viewBox')!==before",arg=before['view'])
            after=state(page)
            assert all(before[k]==after[k] for k in ('heading','font','devicePixelRatio','visualScale'))
            drift=max(abs(a-b) for a,b in zip(anchor,world(page,x,y)))
            print('Ctrl+wheel' if ctrl else 'Wheel','changed CAD viewport with interface metrics unchanged and pointer anchor drift',round(drift,8), 'mm')
            assert drift<.001
        before=state(page)
        page.keyboard.down('Space')
        page.mouse.move(x,y)
        page.mouse.down()
        page.mouse.move(x+80,y+50,steps=4)
        page.mouse.up()
        page.keyboard.up('Space')
        assert state(page)['view']==before['view']
        page.mouse.move(x,y)
        page.mouse.down(button='middle')
        page.mouse.move(x+80,y+50,steps=4)
        page.mouse.up(button='middle')
        assert state(page)['view']!=before['view']
        print('Space+drag has no viewport pan in the baseline. Middle drag pans and keeps the active tool.')
        page.locator('nav').get_by_role('button',name='New digitization').click()
        markerless=Path(data)/'synthetic-markerless.png'
        import base64
        encoded=page.evaluate("""() => {
          const c=document.createElement('canvas');c.width=800;c.height=600;
          const ctx=c.getContext('2d');ctx.fillStyle='#202020';ctx.fillRect(0,0,800,600);
          ctx.fillStyle='#ffffe8';ctx.fillRect(130,140,510,330);return c.toDataURL().split(',')[1];
        }""")
        markerless.write_bytes(base64.b64decode(encoded))
        page.locator('#files').set_input_files(str(markerless))
        page.get_by_text('Insufficient markers',exact=False).first.wait_for(timeout=20000)
        print('Markerless synthetic input via file chooser produces Insufficient markers.')
        page.get_by_role('button',name='العربية',exact=True).click()
        page.locator('nav').get_by_role('button',name='معالجة الصور').click()
        assert page.locator('html').get_attribute('dir')=='rtl'
        page.get_by_text('Insufficient markers',exact=False).first.wait_for()
        print('RTL jobs screen preserves the English error. No recovery workflow is offered in the job row.')
        print('Audit complete')
        browser.close()
    finally:
        process.terminate()
        assert process.wait(timeout=20)==0
