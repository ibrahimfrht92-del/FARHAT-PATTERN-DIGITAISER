import os,time
from pathlib import Path
from editor_v131 import main

def scenario(p):
    out=Path(os.environ.get('SCREEN_DIR','/tmp'))
    for lang,w,h in [('en',1366,768),('ar',1366,768),('ar',1920,1080),('en',1920,1080)]:
        p.set_viewport_size(dict(width=w,height=h))
        p.goto('http://127.0.0.1:18731')
        p.evaluate('lang=>localStorage.lang=lang',lang)
        start=time.perf_counter()
        p.reload()
        p.locator('.hero button[onclick="newManualPattern()"]').click()
        p.locator('#documents').wait_for()
        p.evaluate('document.fonts.ready')
        assert p.evaluate("document.fonts.check('14px '+document.body.style.fontFamily)")
        p.locator('#cad-kind').select_option('polygon')
        for x,y in [(150,120),(400,130),(460,320),(200,350)]:
            p.locator('#cad').click(position=dict(x=x,y=y))
        assert p.evaluate('pending.length')==4
        print(lang,w,p.locator('#cad').bounding_box(),round(time.perf_counter()-start,3))
        p.screenshot(path=str(out/f'{lang}-{w}.png'))
        p.keyboard.press('Escape')

if __name__=='__main__':
    main(scenario)
