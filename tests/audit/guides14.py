from editor_v131 import main
from editor_e import click_point,tool
from editor_d import Workspace
import math


def scenario(p):
    p.goto('http://127.0.0.1:18731')
    nodes=[dict(k='A',p=[0,50],b=1),dict(k='L',p=[100,50]),
           dict(k='L',p=[100,130]),dict(k='L',p=[0,130])]
    for name in ('Left','Right'):
        p.evaluate("a=>api('manual',a)",dict(name=name,nodes=nodes))
    p.locator('nav').get_by_role('button',name='Pattern library').click()
    for name in ('Left','Right'):
        p.locator('article').filter(has_text=name).locator('.pick').check()
    p.locator('#pair-edges').click()
    p.locator('#pair-preview').click()
    p.locator('#pair-save').click()
    p.locator('#pair-history button').wait_for()
    p.locator('dialog form button').click()
    p.locator('.tile').filter(has_text='Left').click()
    tool(p,'move')
    click_point(p,[50,0])
    p.locator('#upholstery-panel > summary').click()
    p.locator('#edge-width').fill('0.5')
    work=Workspace(p)
    for accept in (False,True):
        with p.expect_event('dialog') as event:
            p.once('dialog',lambda d:d.accept() if accept else d.dismiss())
            p.locator('#apply-edge-seam').click()
        assert 'A1' in event.value.message
        a=work.saved()
        assert a['paths']==[nodes]
        if not accept:
            assert a['version']==1 and a['linked_marks']
            click_point(p,[50,0])
        else:
            assert a['version']==2 and not a.get('linked_marks')
            for point in a['metrics']['edge_seams'][0]:
                assert abs(math.dist(point,[50,50])-55)<.01
    print('PASS pointer arc selection, preview warning, dismiss and apply, preserved original')


if __name__=='__main__':
    main(scenario)
