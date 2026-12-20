from editor_v131 import main

def scenario(p):
    p.goto('http://127.0.0.1:18731')
    logo=p.locator('#brand-motion')
    logo.wait_for()
    p.wait_for_timeout(1100)
    assert logo.evaluate('v=>v.currentTime>0 && v.muted && v.loop && !v.paused')
    p.locator('nav').get_by_role('button',name='Settings',exact=True).click()
    p.locator('#animate-brand').uncheck()
    assert logo.evaluate('v=>v.paused')
    p.reload()
    logo.wait_for()
    assert logo.evaluate('v=>v.paused')
    print('PASS local muted playback, loop flag and persistent pause')

if __name__=='__main__':
    main(scenario)
