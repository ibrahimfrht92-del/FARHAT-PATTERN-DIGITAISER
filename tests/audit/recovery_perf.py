"""Compare installed UI event latencies. Includes Playwright and frame pacing."""
from playwright.sync_api import sync_playwright
from time import perf_counter
import statistics,sys,subprocess,os
from pathlib import Path

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'))
    for label,base in [('4e5e57e',sys.argv[1]),(sys.argv[3],sys.argv[2])]:
        page=browser.new_page(viewport={'width':1366,'height':768})
        page.goto(base)
        page.locator('nav').get_by_role('button',name='Pattern library').click()
        page.locator('#results article .tile').first.click()
        page.locator('#cad image').wait_for()
        page.wait_for_timeout(450)
        bbox=page.locator('#cad').bounding_box()
        x=bbox['x']+bbox['width']/2
        y=bbox['y']+bbox['height']/2
        original=page.evaluate('JSON.stringify(part.paths)')
        times=[]
        for i in range(4):
            page.mouse.move(x,y)
            start=perf_counter()
            page.mouse.down(button='middle')
            page.mouse.move(x+20,y+20,steps=12)
            page.mouse.up(button='middle')
            page.mouse.wheel(0,(-1)**i*120)
            page.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))')
            times.append(round(1000*(perf_counter()-start)))
        assert page.evaluate('JSON.stringify(part.paths)')==original
        print(label,page.evaluate('mode'),'12 pan steps + wheel + two frames ms',times,'median',statistics.median(times),'nodes',page.evaluate('part.paths[0].length'))
        page.close()
    browser.close()
