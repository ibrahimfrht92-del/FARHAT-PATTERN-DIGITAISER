from editor_v131 import main
from editor_d import Workspace

def scenario(p):
    p.goto('http://127.0.0.1:18731')
    p.locator('.hero button[onclick="newManualPattern()"]').click()
    w=Workspace(p)
    for name in ['Seat A','Seat B']:
        p.locator('#name').fill(name)
        w.draw('rectangle',[(0,0),(25,15)])
        p.locator('#cad-visible').wait_for(state='attached')
        if name=='Seat A':
            p.locator('#seam-width').fill('0.5')
            p.locator('#seam-width').blur()
            assert w.saved()['offset']==5
            p.keyboard.press('Control+n')
    p.keyboard.press('Control+o')
    p.locator('#results .tile').filter(has_text='Seat A').first.click()
    p.locator('#documents strong').filter(has_text='Seat A').wait_for()
    p.keyboard.press('Control+z')
    assert not w.saved().get('offset')
    p.locator('#documents button').first.click()
    assert w.saved()['name']=='Seat B' and not p.evaluate('undo.length')
    p.locator('#documents button').first.click()
    p.keyboard.press('Control+y')
    assert w.saved()['offset']==5
    print('PASS tab switching, library, independent persisted history')
if __name__=='__main__':
    main(scenario)
