"""Run acceptance against a native test binary and isolated, disposable data."""
import base64,os,sys,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
import recovery02,recovery93
binary=Path(sys.argv[1]).resolve()
output=Path(sys.argv[2]).resolve()
output.mkdir(exist_ok=True,parents=True)
assert sys.platform=='linux'
with tempfile.TemporaryDirectory() as home, sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'))
    for case in [recovery93,recovery02]:
        process=subprocess.Popen([str(binary),'--serve-only'],stdout=subprocess.PIPE,env=dict(os.environ,XDG_DATA_HOME=home))
        try:
            base=process.stdout.readline().decode().strip()
            assert base.startswith('http://127.0.0.1:')
            page=browser.new_page(viewport={'width':1366,'height':768})
            errors=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.set_default_timeout(12000)
            pipe=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','image2pipe','-framerate','8','-c:v','mjpeg','-i','-','-threads','2','-pix_fmt','yuv420p',str(output/(case.__name__+'.mp4'))],stdin=subprocess.PIPE)
            c=page.context.new_cdp_session(page)
            def frame(e):
                if pipe.stdin.closed:return
                pipe.stdin.write(base64.b64decode(e['data']))
                c.send('Page.screencastFrameAck',{'sessionId':e['sessionId']})
            c.on('Page.screencastFrame',frame)
            c.send('Page.startScreencast',{'format':'jpeg','quality':75})
            try:
                saved=case.scenario(page,base)
                assert not errors,errors
                if case==recovery93:
                    prior=[saved["id"],saved["paths"],saved["metrics"]["width"]]
                else:
                    page.locator('nav').get_by_role('button',name='Pattern library').click()
                    page.locator('#results article button').first.click()
                    page.locator('#cad').wait_for()
                    assert page.evaluate('[part.id,part.paths,part.metrics.width]')==prior
                    print('PASS native restart and library geometry')
            finally:
                c.remove_listener('Page.screencastFrame',frame)
                c.send('Page.stopScreencast')
                c.send('Page.getFrameTree')  # Flush outstanding frame acknowledgments before detach.
                c.detach()
                pipe.stdin.close()
                assert pipe.wait()==0
                page.close()
        finally:
            process.terminate()
            process.wait(timeout=15)
    browser.close()
