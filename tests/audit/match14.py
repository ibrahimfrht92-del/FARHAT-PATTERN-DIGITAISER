import math
from editor_v131 import main


def scenario(p):
    p.goto('http://127.0.0.1:18731')
    pieces=[]
    for i in range(2):
        nodes=[dict(p=[0,0],k='A',b=1) if i else dict(p=[0,0],k='L'),
               dict(p=[100,0],k='L'),dict(p=[100,80],k='L'),dict(p=[0,80],k='L')]
        pieces.append(p.evaluate("d=>api('manual',d)",dict(nodes=nodes,name='Pair '+str(i))))
    p.locator('nav').get_by_role('button',name='Pattern library').click()
    for a in pieces:
        p.locator('.pick[value="'+a['id']+'"]').check()
    p.locator('#pair-edges').click()
    p.locator('#pair-distance').fill(str(25*math.pi))
    p.locator('#pair-preview').click()
    p.locator('#pair-save:enabled').wait_for()
    assert '57.080 mm' in p.locator('#pair-result').inner_text()
    for i in range(2):
        mark=p.locator('#map'+str(i)+' circle')
        x,y=[float(mark.get_attribute(k)) for k in ('cx','cy')]
        assert math.dist([x,y],[[25*math.pi,0],[50,-50]][i])<1e-6
    import os
    if os.environ.get('GRAFIS_SHOTS'):
        p.screenshot(path=os.path.join(os.environ['GRAFIS_SHOTS'],'match.png'))
    for i in range(2):
        p.locator('#chain'+str(i)).fill('2')
        p.locator('#reverse'+str(i)).check()
    p.locator('#pair-distance').fill('30')
    p.locator('#pair-preview').click()
    p.locator('#pair-save:enabled').wait_for()
    assert '180.000 / 237.080' in p.locator('#pair-result').inner_text()
    for i in range(2):
        mark=p.locator('#map'+str(i)+' circle')
        assert abs(float(mark.get_attribute('cy'))-50)<1e-6
    p.locator('#pair-save').click()
    p.locator('#pair-history button').wait_for()
    p.locator('dialog form button').click()
    a=p.evaluate("id=>api('get',{id})",pieces[0]['id'])
    assert a['linked_marks']
    nodes=a['paths'][0]
    def inspect(path):
        return p.evaluate("d=>api('change-preview',d)",dict(id=a['id'],expected_version=a['version'],paths=[path]))['marks'][0]
    before=inspect(nodes)
    assert not before['changed'] and inspect(nodes[1:]+nodes[:1])==before
    assert inspect([dict(k='L',p=[5,0])]+nodes[1:])['changed']
    assert p.evaluate("id=>api('get',{id})",a['id'])['version']==a['version']
    print('PASS stable span identity, preview without commit, changed edge detection')
    p.evaluate("id=>api('save',{id,name:'Changed'})",pieces[0]['id'])
    p.locator('#pair-edges').click()
    p.locator('#pair-history button:disabled').wait_for()
    print('PASS arc vs chord, actual mark coordinates, persistence and stale revision')


if __name__=='__main__':
    main(scenario)
