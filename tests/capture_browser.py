"""Run with python tests/capture_browser.py .venv/bin/python from project root."""
import sys, subprocess, hashlib, os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

base='http://127.0.0.1:18732/capture/'
fixture=subprocess.check_output([sys.argv[1],'-c',"""
from calibration import *
import sys
g=np.full((800,800),200,np.uint8)
for i,(x,y) in enumerate(centers):
 x,y=x//2+25,y//2+25
 g[y-18:y+18,x-18:x+18]=A.generateImageMarker(D,i,36)
sys.stdout.buffer.write(cv.imencode('.jpg',g)[1])
"""])
with subprocess.Popen([sys.argv[1],'tests/servers.py'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as server, sync_playwright() as pw:
 try:
  assert server.stdout.readline().strip()==b'ready'
  browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
  page=browser.new_page(viewport={'width':390,'height':844})
  page.set_default_timeout(8000)
  errors=[]
  page.on('pageerror',lambda err:errors.append(str(err)))
  page.goto(base+'#test-only')
  assert page.url==base
  assert page.request.get(base+"app.webmanifest").json()["scope"]=="./"
  assert not page.request.post(base+'inspect',data=fixture).ok
  result=page.request.post(base+'inspect',data=fixture,headers={'X-Capture':'test-only'}).json()
  assert result['visible'] and result['ids']==list(range(12)),result
  print('12/12 synthetic OpenCV markers, full frame and unauthorized denial OK')
  page.click('#start')
  expect(page.locator('#info')).to_contain_text('×')
  page.click('#level')
  expect(page.locator("#angles")).to_contain_text("Waiting")
  page.evaluate("dispatchEvent(new DeviceOrientationEvent('deviceorientation',{beta:1,gamma:2}))")
  expect(page.locator('#angles')).to_contain_text('1.0')
  page.fill('#session','Workshop')
  page.fill('#piece','Test')
  if os.getenv("CAPTURE_SHOTS"):
   page.screenshot(path=Path(os.getenv("SCREEN_DIR","docs/extended"))/"capture-en.png",full_page=True)
  page.click('#shoot')
  expect(page.locator('#items')).to_contain_text('Test')
  page.once("dialog",lambda d:d.accept())
  original=page.evaluate("store('getAll').then(r=>r[0].time)")
  page.get_by_text("Retake",exact=True).click()
  page.wait_for_function("async t=>(await store('getAll'))[0].time>t",arg=original)
  page.click('#end')
  page.reload()
  expect(page.locator('#items')).to_contain_text('Pending')
  page.set_input_files('#files',dict(name='board.jpg',mimeType='image/jpeg',buffer=fixture))
  expect(page.locator('#items section')).to_have_count(2)
  page.fill('#link',base+'#test-only')
  page.click('#pair')
  page.context.set_offline(True)
  page.click('#batch')
  expect(page.locator('#status')).to_contain_text('unconfirmed')
  page.context.set_offline(False)
  page.click('#batch')
  expect(page.locator('#items section').filter(has_text='SHA-256')).to_have_count(2)
  assert hashlib.sha256(fixture).hexdigest() in page.evaluate("store('getAll').then(rs=>rs.map(r=>r.sha))")
  print('Simulated camera, orientation, reload, offline failure, retry and two SHA-256 receipts OK')
  page.click('header button')
  page.wait_for_function("document.documentElement.dir==='rtl'")
  expect(page.locator('#items section')).to_have_count(2)
  if os.getenv('CAPTURE_SHOTS'):
   page.screenshot(path=Path(os.getenv('SCREEN_DIR','docs/extended'))/'capture-ar.png',full_page=True)
  page.evaluate("navigator.serviceWorker.ready.then(()=>true)")
  page.wait_for_function("!!navigator.serviceWorker.controller")
  page.context.set_offline(True)
  page.reload()
  expect(page.locator("#items section")).to_have_count(2)
  assert page.evaluate("caches.open(\x27farhat-shell-1\x27).then(async c=>(await c.keys()).length)") == 8
  print("Arabic RTL, offline reload, static-only cache and persisted records OK")
  assert not errors,errors
  browser.close()
 finally:
  server.stdin.write(b'\n')
  server.stdin.flush()
