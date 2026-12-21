from editor_v131 import main
from editor_d import Workspace


def scenario(p):
    p.goto('http://127.0.0.1:18731')
    p.locator('.hero button[onclick="newManualPattern()"]').click()
    w=Workspace(p)
    w.draw('rectangle',[(0,0),(25,15)])
    p.locator('#cad-visible').wait_for(state='attached')
    old=w.saved()
    p.locator('#dim-panel summary').click()
    p.locator('#length-rules').click()
    p.locator('#length-input').fill('1,2,1,0\n2,1,1,0')
    p.locator('#length-check').click()
    p.get_by_text('Circular or missing',exact=False).wait_for()
    assert w.saved()['version']==old['version']
    p.locator('#length-input').fill('1,0,0,300\n2,1,0.5,0')
    p.locator('#length-check').click()
    p.locator('#length-view svg').wait_for()
    p.locator('#length-apply').click()
    a=w.saved()
    assert a['metrics']['width']==300 and len(a['rules'])==2
    p.locator('#tools button[aria-label=Undo]').click()
    assert w.saved()['paths']==old['paths']
    p.locator('#tools button[aria-label=Redo]').click()
    assert w.saved()['paths']==a['paths']
    print('PASS rule cycle rejected, preview, apply, undo, redo')
if __name__=='__main__':
    main(scenario)
