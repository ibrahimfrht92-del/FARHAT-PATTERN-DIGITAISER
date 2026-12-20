from editor_v131 import main

def scenario(p):
    p.goto('http://127.0.0.1:18731')
    p.locator('.hero button[onclick="newManualPattern()"]').click()
    p.locator('#cad-kind').select_option('polygon')
    for x,y in [(100,100),(250,100),(220,230)]:
        p.locator('#cad').click(position=dict(x=x,y=y))
    pts=p.evaluate('pending')
    p.locator('.workmenus summary').first.click()
    p.get_by_text('Save free drafts').click()
    p.keyboard.press('Escape')
    p.reload()
    p.get_by_text('Recover drawing').click()
    assert len(pts)==3 and p.evaluate('pending')==pts
    print('PASS free draft recovery')

if __name__=='__main__':
    main(scenario)
