"""Acceptance for pending-state preservation and unsupported camera fallback."""
import os,sys,subprocess
from playwright.sync_api import sync_playwright, expect
with subprocess.Popen([sys.argv[1],'tests/servers.py'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as server, sync_playwright() as pw:
    try:
        assert server.stdout.readline().strip()==b'ready'
        browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
        p=browser.new_page()
        p.set_default_timeout(6000)
        p.add_init_script('window.ImageCapture=undefined')
        p.goto('http://127.0.0.1:18732/capture/#test-only')
        p.click('#start')
        expect(p.locator('#status')).to_contain_text('original file')
        expect(p.locator('#shoot')).to_be_disabled()
        p.check('#auto')
        p.wait_for_timeout(3100)
        expect(p.locator('#items section')).to_have_count(0)
        p.click('#end')
        p.fill('#session','One')
        p.set_input_files('#files','tests/sample.png')
        expect(p.locator('#items section')).to_have_count(1)
        p.fill('#session','Two')
        p.locator('#session').blur()
        expect(p.locator('#items section')).to_have_count(0)
        p.fill('#session','One')
        p.locator('#session').blur()
        expect(p.locator('#items section')).to_have_count(1)
        p.route('**/capture/send',lambda route:route.fulfill(json={'sha':'wrong'}))
        p.click('#batch')
        expect(p.locator('#status')).to_contain_text('unconfirmed')
        expect(p.locator('#items')).to_contain_text('Pending')
        assert not p.request.post('http://127.0.0.1:18732/capture/send',headers={'X-Capture':'test-only','X-Digest':'bad'},data=b'bad').ok
        assert not p.request.post('http://127.0.0.1:18732/capture/send',headers={'X-Capture':'expired'},data=b'bad').ok
        assert not p.evaluate("JSON.stringify(localStorage).includes('test-only')")
        print('No ImageCapture: auto blocked, file fallback OK. Session isolation, mismatched SHA pending, missing authorization and wrong digest rejected.')
        browser.close()
    finally:
        server.stdin.close()
