"""Private acceptance only. Never check image inputs or recording into git."""
import os,sys,subprocess,base64
from playwright.sync_api import sync_playwright
from pathlib import Path
root=Path(sys.argv[1]).resolve()
base=sys.argv[2]
assert root.is_dir() and not root.is_relative_to(Path.cwd())
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'))
    p=browser.new_page(viewport={'width':1366,'height':768})
    p.set_default_timeout(15000)
    pipe=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','image2pipe','-framerate','8','-c:v','mjpeg','-i','-','-threads','2','-pix_fmt','yuv420p',str(root/'auto.mp4')],stdin=subprocess.PIPE)
    c=p.context.new_cdp_session(p)
    def frame(e):
        if pipe.stdin.closed:return
        pipe.stdin.write(base64.b64decode(e['data']))
        c.send('Page.screencastFrameAck',{'sessionId':e['sessionId']})
    c.on('Page.screencastFrame',frame)
    c.send('Page.startScreencast',{'format':'jpeg','quality':77})
    try:
        files=sorted(root.glob('*.jpg'))
        assert files
        for i,file in enumerate(files):
            p.goto(base)
            p.locator('nav').get_by_role('button',name='New digitization').click()
            assert p.locator('#import-method').input_value()=='auto'
            before=p.request.get(base+'/jobs').json()
            p.locator('#files').set_input_files(file)
            for _ in range(160):
                jobs=p.request.get(base+'/jobs').json()
                new=[j for k,j in jobs.items() if k not in before]
                if new and new[0]['state'] in ('done','error'):break
                p.wait_for_timeout(250)
            assert new
            j=new[0]
            print(i,j['state'],j.get('reason'),len(j['ids']),j['method'])
            if j['state']=='done':
                p.locator('#queue section').first.get_by_role('button',name='Edit piece 1',exact=False).first.click()
                p.locator('#cad image').wait_for()
                p.wait_for_timeout(700)
                print(p.evaluate('[part.calibration.units,part.rings.length,part.metrics.width,part.metrics.height,part.calibration.warnings]'))
            p.screenshot(path=root/f'auto-{i}.png')
    finally:
        c.send('Page.stopScreencast')
        pipe.stdin.close()
        assert pipe.wait()==0
        browser.close()
