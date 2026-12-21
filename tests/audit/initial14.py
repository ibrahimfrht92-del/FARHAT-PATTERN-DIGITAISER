from editor_v131 import main
from editor_d import Workspace


def scenario(p):
    p.goto('http://127.0.0.1:18731')
    p.locator('.hero button[onclick="newManualPattern()"]').click()
    w=Workspace(p)
    w.draw('rectangle',[(0,0),(25,15)])
    p.locator('#cad-visible').wait_for(state='attached')
    first=w.saved()
    p.locator('#seam-width').fill('0.5')
    p.locator('#seam-width').blur()
    assert w.saved()['offset']==5
    p.keyboard.press('Control+z')
    assert w.saved()['offset']==0
    p.keyboard.press('Control+z')
    assert p.evaluate('part.scratch && !part.paths.length')
    assert p.evaluate("async()=> (await api('list')).filter(a=>a.id==='"+first['id']+"').length")==1
    p.keyboard.press('Control+y')
    assert w.saved()['paths']==first['paths']
    p.keyboard.press('Control+y')
    assert w.saved()['offset']==5
    print('PASS initial undo, retained library copy and redo chain')


if __name__=='__main__':
    main(scenario)
