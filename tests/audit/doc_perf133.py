"""Interactive timings; Chromium heap is not total system RAM."""
from time import perf_counter
from editor_d import Workspace
from editor_v131 import main

def scenario(p):
    p.goto('http://127.0.0.1:18731')
    p.locator('nav').get_by_role('button',name='Pattern library').click()
    p.get_by_role('button',name='New manual pattern').click()
    legacy=not p.locator('#documents').count()
    session=p.context.new_cdp_session(p)
    def heap():
        session.send('HeapProfiler.collectGarbage')
        return round(session.send('Runtime.getHeapUsage')['usedSize']/1048576,2)
    work=Workspace(p)
    start=perf_counter()
    work.draw('rectangle',[(10,10),(90,45)])
    p.locator('#cad-visible').wait_for(state='attached')
    before=work.saved()
    print('Rectangle input and save ms',round((perf_counter()-start)*1000))
    def drag(locator):
        b=locator.bounding_box()
        x,y=b['x']+b['width']/2,b['y']+b['height']/2
        p.mouse.move(x,y)
        start=perf_counter()
        p.mouse.down()
        p.mouse.move(x+15,y+10,steps=8)
        p.mouse.up()
        saved=work.saved()
        print('Drag + persisted readback ms',round((perf_counter()-start)*1000))
        return saved
    changed=drag(p.locator('.cad-native-handle[data-key=p]').first)
    assert changed['version']==before['version']+1
    p.locator('#tools [data-tool=curve]').click()
    edge=p.locator('[data-ring="0"][data-seg="0"]').first
    b=edge.bounding_box()
    x,y=b['x']+b['width']/2,b['y']+b['height']/2
    p.mouse.click(x,y)
    p.mouse.click(x+16,y+16)
    curve=work.saved()
    p.locator('#tools [data-tool=move]').click()
    edited=drag(p.locator('.cad-native-handle[data-key=c]').first)
    assert edited['version']==curve['version']+1
    mat=p.locator('#cad')
    basis=mat.get_attribute('viewBox')
    start=perf_counter()
    p.mouse.move(x,y)
    p.keyboard.down('Space')
    p.mouse.down()
    p.mouse.move(x+30,y+30,steps=12)
    p.mouse.up()
    p.keyboard.up('Space')
    assert mat.get_attribute('viewBox')!=basis
    print('Pan 12 events ms',round((perf_counter()-start)*1000))
    if legacy:
        print('Legacy: no tabs')
        return
    print('1 doc JS MiB',heap())
    start=perf_counter()
    for _ in range(4):
        p.keyboard.press('Control+n')
        work.draw('rectangle',[(10,10),(90,45)])
        p.locator('#cad-visible').wait_for(state='attached')
    print('4 additional docs with input ms',round((perf_counter()-start)*1000))
    assert p.evaluate('parked.length')==4
    print('5 docs JS MiB',heap())
    for _ in range(4):
        p.keyboard.press('Control+w')
    assert p.evaluate('parked.length')==0 and work.saved()['id']==edited['id']
    print('1 doc after closing JS MiB',heap())

if __name__=='__main__':
    main(scenario)
