"""A generated camera stream exercises the opt-in preview and one-shot gate."""
import os,sys,tempfile,subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
with tempfile.TemporaryDirectory() as folder:
    stream=Path(folder)/'board.y4m'
    subprocess.run([sys.argv[1],'-c',"""
from calibration import *
import sys
g=np.full((800,800),200,np.uint8)
for i,(x,y) in enumerate(centers):
 x,y=x//2+25,y//2+25
 g[y-18:y+18,x-18:x+18]=A.generateImageMarker(D,i,36)
frame=cv.cvtColor(cv.cvtColor(g,cv.COLOR_GRAY2BGR),cv.COLOR_BGR2YUV_I420)
with open(sys.argv[1],'wb') as f:
 f.write(b'YUV4MPEG2 W800 H800 F5:1 Ip A1:1 C420jpeg\\n')
 for _ in range(5): f.write(b'FRAME\\n'+frame.tobytes())
""",str(stream)],check=True)
    with subprocess.Popen([sys.argv[1],'tests/servers.py'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as server,sync_playwright() as pw:
        try:
            assert server.stdout.readline().strip()==b'ready'
            browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream',f'--use-file-for-fake-video-capture={stream}'])
            p=browser.new_page(viewport={'width':390,'height':844})
            p.set_default_timeout(6000)
            p.goto('http://127.0.0.1:18732/capture/#test-only')
            p.click('#start')
            expect(p.locator('#shoot')).to_be_enabled()
            p.click('#level')
            p.check('#inspect')
            p.check('#auto')
            expect(p.locator('#markers')).to_contain_text('10,11')
            expect(p.locator('#items section')).to_have_count(0)
            p.evaluate("setInterval(()=>dispatchEvent(new DeviceOrientationEvent('deviceorientation',{beta:0,gamma:0})),200)")
            try:
                expect(p.locator('#items section')).to_have_count(1,timeout=9500)
            finally:
                print(p.locator('#quality').inner_text(),p.locator('#markers').inner_text())
            expect(p.locator('#auto')).not_to_be_checked()
            if os.getenv('CAPTURE_SHOTS'): p.screenshot(path='docs/extended/auto.png',full_page=True)
            p.click('#end')
            print('One-shot gate on synthetic Y4M stream with 12 markers and simulated level OK')
            browser.close()
        finally:
            server.stdin.close()
