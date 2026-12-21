from editor_v131 import main
from editor_e import screen_point

def scenario(p,base="http://127.0.0.1:18731"):
    p.goto(base)
    p.get_by_role('button',name='Editor help').click()
    p.get_by_role('button',name='Open practice workspace').click()
    def tool(name): p.locator('#tools [data-tool='+name+']').click()
    def drag(a,b):
        p.mouse.move(*screen_point(p,a))
        p.mouse.down()
        p.mouse.move(*screen_point(p,b),steps=8)
        p.mouse.up()
    def snapshot(): return p.evaluate('async()=>{await chain;return [part.paths,view,[...selection]]}')
    tool('select')
    drag((80,6),(95,15))
    assert snapshot()[2]==['0/0'],snapshot()[2]
    drag((7,7),(18,16))
    assert sorted(snapshot()[2])==['0/0','0/3'],snapshot()[2]
    p.mouse.dblclick(*screen_point(p,(100,10)))
    assert len(snapshot()[2])==4
    print('PASS partial crossing, two adjacent edges and whole pattern')
    tool('pan')
    before=snapshot()
    drag((100,10),(105,15))
    moved=snapshot()
    assert moved[0]!=before[0] and moved[1]==before[1],moved
    assert not p.locator('.moving-outline').count()
    drag((80,80),(82,83))
    after=snapshot()
    assert after[0]==moved[0] and after[1]!=moved[1]
    p.keyboard.press('Control+z')
    assert snapshot()[0]==before[0]
    print('PASS piece drag, pan and single undo')
    for kind in ['arc','curve']:
        tool(kind)
        p.mouse.click(*screen_point(p,(100,10)))
        p.mouse.click(*screen_point(p,(100,40)))
        assert snapshot()[0][0][0]['k']!='L'
        tool('select')
        x,y=p.locator('[data-seg="0"]').first.evaluate('n=>{const p=n.getPointAtLength(n.getTotalLength()/2);return [p.x,p.y]}')
        drag((x-4,y-6),(x+4,y+6))
        assert snapshot()[2]==['0/0'],snapshot()[2]
        if kind=="arc":
            p.mouse.click(*screen_point(p,(190,70)))
            assert snapshot()[2]==["0/1"]
            tool("pan")
            original=snapshot()
            drag((190,70),(194,70))
            assert snapshot()[:2]==original[:2]
            print("PASS unsafe adjacent arc displacement blocked")
        p.keyboard.press('Control+z')
        assert snapshot()[0]==before[0]
    print('PASS crossing curved and circular edges')
    tool('select')
    drag((7,7),(18,16))
    assert sorted(snapshot()[2])==['0/0','0/3']
    tool('pan')
    drag((100,10),(104,14))
    shifted=snapshot()[0][0]
    assert shifted[2]==before[0][0][2]
    for i in (0,1,3):
        for old,new in zip(before[0][0][i]['p'],shifted[i]['p']):
            assert abs(new-old-4)<.4,(old,new)
    p.keyboard.press('Control+z')
    assert snapshot()[0]==before[0]
    p.keyboard.press('Control+y')
    assert snapshot()[0][0]==shifted
    p.keyboard.press('Control+z')
    assert snapshot()[0]==before[0]
    print('PASS two selected edges move together, opposite corner fixed, undo and redo')
    tool('curve')
    p.mouse.click(*screen_point(p,(100,10)))
    p.mouse.click(*screen_point(p,(100,40)))
    original=snapshot()[0][0]
    tool('select')
    p.mouse.click(*screen_point(p,(190,70)))
    tool('pan')
    p.locator('#piece-x').fill('1')
    p.get_by_role('button',name='Move selection or piece').click()
    result=snapshot()[0][0]
    dx=result[1]['p'][0]-original[1]['p'][0]
    assert dx==10 and result[0]['d'][0]-original[0]['d'][0]==dx
    assert result[0]['c']==original[0]['c']
    print('PASS exact 1 cm shift with attached cubic handle')
if __name__=='__main__': main(scenario)
