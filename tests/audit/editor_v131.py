"""V1.3.1 UI checks with isolated storage and real keyboard and mouse input."""
import os
from pathlib import Path
import subprocess
import sys

from playwright.sync_api import sync_playwright


def keyboard(page):
    page.goto('http://127.0.0.1:18731')
    page.get_by_role('button', name='Editor help').click()
    page.get_by_role('button', name='Open practice workspace').click()
    canvas=page.locator('#cad')
    canvas.focus()
    page.keyboard.press('l')
    assert page.locator('#cad-kind').input_value()=='line'
    assert '0 / 2' in page.locator('#hint').inner_text()
    bounds=canvas.bounding_box()
    x,y=bounds['x']+250,bounds['y']+230
    page.mouse.click(x,y)
    page.mouse.move(x+80,y+40)
    page.locator('#cad-preview path').last.wait_for()
    page.keyboard.press('Escape')
    assert not page.locator('#cad-scene .cad-construction').count()
    page.mouse.click(x,y)
    page.mouse.click(x+80,y+40)
    page.locator('#cad-scene .cad-construction').first.wait_for()
    page.get_by_text('Practice edit · temporary').wait_for()
    page.keyboard.press('Control+z')
    page.locator('#cad-scene .cad-construction').first.wait_for(state='detached')
    page.get_by_text("Practice edit · temporary").wait_for()
    page.keyboard.press('Control+y')
    page.locator('#cad-scene .cad-construction').first.wait_for()
    page.get_by_text('Practice edit · temporary').wait_for()
    page.keyboard.press('F1')
    assert page.locator('#editor-help').evaluate('(e)=>e.open')
    page.get_by_role('button',name='Keyboard shortcuts').click()
    dialog=page.locator('#shortcuts-dialog')
    dialog.locator('[data-binding="line"]').press('Alt+m')
    assert 'Ctrl' in dialog.locator('#shortcut-error').inner_text()
    dialog.locator('[data-binding="line"]').press('Control+s')
    dialog.get_by_role('button',name='Apply shortcuts').click()
    assert 'already in use' in dialog.locator('#shortcut-error').inner_text()
    dialog.get_by_role('button',name='Restore defaults').click()
    dialog.get_by_role('button',name='Apply shortcuts').click()
    name=page.locator('#name')
    name.focus()
    name.press('Control+a')
    name.press('m')
    assert name.input_value()=='m'
    assert page.locator('#cad-kind').input_value()=='line'
    if os.environ.get('FARAHAT_SCREENSHOTS'):
        page.get_by_role('button',name='Keyboard shortcuts').click()
        page.screenshot(path=Path(os.environ['FARAHAT_SCREENSHOTS'])/'B-shortcuts-en.png')
    print('PASS shortcut activation, preview/cancel, creation, undo, redo, existing help, conflict/reset and text focus')


def main(scenario):
    with subprocess.Popen([sys.argv[1],'tests/servers.py'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as server:
        try:
            assert server.stdout.readline().strip()==b'ready'
            with sync_playwright() as pw:
                browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'))
                page=browser.new_page(viewport={'width':1366,'height':768})
                page.set_default_timeout(12000)
                errors=[]
                page.on('pageerror',lambda error:errors.append(str(error)))
                scenario(page)
                assert not errors,errors
                browser.close()
        finally:
            server.stdin.close()
            server.wait(timeout=10)


if __name__=='__main__':
    main(keyboard)
