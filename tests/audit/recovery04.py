from editor_v131 import main
import os
from pathlib import Path

def scenario(p):
    for rtl in (False,True):
        p.goto('http://127.0.0.1:18731')
        p.evaluate("rtl=>{localStorage.lang=rtl?'ar':'en';localStorage.removeItem('toolWidth')}",rtl)
        p.reload()
        p.locator('nav').get_by_role('button',name='دليل المحرر' if rtl else 'Editor help').click()
        p.locator('[onclick="startPractice()"]').click()
        for w,h in [(1366,768),(1920,1080)]:
            p.set_viewport_size(dict(width=w,height=h))
            grip=p.locator('#rail-grip')
            box=grip.bounding_box()
            x,y=box['x']+3,box['y']+80
            before=p.locator('#tools').bounding_box()
            assert (x>w/2)==rtl
            p.mouse.move(x,y)
            p.mouse.down()
            p.mouse.move(x+(-1 if rtl else 1)*(30 if w==1366 else -110),y,steps=8)
            p.mouse.up()
            current=p.locator('#tools').bounding_box()['width']
            assert abs(current-before['width'])>20
            assert abs(int(p.evaluate('localStorage.toolWidth'))-current)<2
            layers=p.locator('details.layers').first
            layers.locator('summary').click()
            assert not layers.evaluate('d=>d.open')
            layers.locator('summary').click()
            p.locator('#cad').hover()
            p.keyboard.down('Control')
            p.mouse.wheel(0,-200)
            p.keyboard.up('Control')
            assert current==p.locator('#tools').bounding_box()['width']
            if target:=os.getenv('RECOVERY_SHOTS'):
                p.screenshot(path=Path(target)/f'workspace-{rtl}-{w}.png')
            print('PASS',rtl,w,'rail resize, layers, stable toolbar on zoom')
if __name__=='__main__': main(scenario)
