from editor_v131 import main

def scenario(p):
    p.goto('http://127.0.0.1:18731')
    p.locator('nav').get_by_role('button',name='Pattern library').click()
    p.get_by_role('button',name='New manual pattern').click()
    p.locator('#cad-kind').select_option('polygon')
    p.get_by_role('button',name='Start drawing').click()
    for x,y in [(100,100),(200,100),(200,200)]:
        p.locator('#cad').click(position=dict(x=x,y=y))
    points=p.evaluate('pending')
    assert len(points)==3
    for key,n in [('Undo',2),('Control+z',1),('Redo',2),('Control+y',3)]:
        if '+' in key:
            p.keyboard.press(key)
        else:
            p.locator('#tools').get_by_role('button',name=key,exact=True).click()
        assert p.evaluate('pending')==points[:n]
    p.locator("#documents button").last.click()
    assert p.evaluate("pending")==[]
    p.locator("#documents button").first.click()
    assert p.evaluate("pending")==points
    print('PASS point history')

if __name__=='__main__':
    main(scenario)
