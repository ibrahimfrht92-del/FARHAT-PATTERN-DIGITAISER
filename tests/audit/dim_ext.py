from editor_v131 import main
from editor_d import Workspace
from editor_e import tool,click_point


def scenario(p):
    p.goto('http://127.0.0.1:18731')
    p.locator('.hero button[onclick="newManualPattern()"]').click()
    w=Workspace(p)
    w.draw('rectangle',[(0,0),(25,15)])
    p.locator('#cad-visible').wait_for(state='attached')
    before=w.saved()
    tool(p,'move')
    click_point(p,[125,0])
    p.locator('#dim-panel summary').click()
    p.locator('#dim-add').click()
    assert len(w.saved()['dimensions'])==1
    assert '25.000 cm' in p.locator('#dimensions text').text_content()
    p.locator('#dim-on').uncheck()
    assert not p.locator('#dimensions').count()
    p.locator('#tools button[aria-label=Undo]').click()
    assert not w.saved().get('dimensions')
    p.locator('#tools button[aria-label=Redo]').click()
    assert w.saved()['paths']==before['paths']
    p.reload()
    p.locator('nav').get_by_role('button',name='Pattern library').click()
    p.locator('.tile').first.click()
    p.locator('#dimensions text').wait_for(state='attached')
    print('PASS dimension, visibility, undo, redo and reopen')
if __name__=='__main__':
    main(scenario)
