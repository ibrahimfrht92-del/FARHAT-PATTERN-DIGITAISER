"""Exercise the desktop pair/revoke UI without LAN binding or saved access codes."""
import os, sys, subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
with subprocess.Popen([sys.argv[1],'tests/servers.py'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as server, sync_playwright() as pw:
    try:
        assert server.stdout.readline().strip()==b'ready'
        browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'))
        page=browser.new_page(viewport={'width':1366,'height':768})
        page.set_default_timeout(7000)
        page.goto('http://127.0.0.1:18731')
        page.locator('nav').get_by_role('button',name='New digitization').click()
        page.fill('#ip','192.168.1.20')
        pair=page.get_by_role('button',name='Farhat Capture · HTTPS')
        pair.scroll_into_view_if_needed()
        if os.getenv('CAPTURE_SHOTS'):
            page.screenshot(path=Path('docs/extended/pair.png'))
        pair.click()
        expect(page.locator('#qr small')).to_contain_text('https://192.168.1.20:8743/capture/#')
        assert page.locator('#qr img').evaluate('img=>img.naturalWidth')>100
        assert page.request.get('http://127.0.0.1:8733/capture/').ok
        assert not page.request.get('http://127.0.0.1:8733/backup').ok
        page.get_by_role('button',name='Revoke').click()
        expect(page.locator('#qr img')).to_have_count(0)
        import socket
        with socket.socket() as s:
            assert s.connect_ex(('127.0.0.1',8733))!=0
        print('Desktop pairing, QR, no mobile backup access and revoke OK')
        browser.close()
    finally:
        server.stdin.close()
