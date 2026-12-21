from editor_v131 import main


def scenario(p):
    p.goto('http://127.0.0.1:18731')
    nodes=[dict(k='L',p=point) for point in [[0,0],[90,0],[90,20],[40,20],[40,60],[0,60]]]
    a=p.evaluate("d=>api('manual',d)",dict(nodes=nodes,name='Armrest'))
    p.evaluate("id=>api('save',{id,reviewed:true,meta:{requiredQty:'2'}})",a['id'])
    p.locator('nav').get_by_role('button',name='Pattern library').click()
    p.locator('.pick[value="'+a['id']+'"]').check()
    p.locator('#layout-study').click()
    p.locator('#study-rows .placed').first.wait_for()
    p.locator('#auto-place').click()
    p.get_by_text('Study fits',exact=False).wait_for()
    assert p.locator('#study-map path').count()==2
    p.locator('#study-rows .x').last.fill('10')
    p.locator('#check-place').click()
    p.get_by_text('Overlap, spacing or bounds #1',exact=False).wait_for()
    p.locator('#auto-place').click()
    p.get_by_text('Study fits',exact=False).wait_for()
    p.locator('#save-place').click()
    p.locator('dialog form button').click()
    p.locator('#layout-study').click()
    p.get_by_text('Study fits',exact=False).wait_for()
    assert p.evaluate("id=>api('get',{id})",a['id'])['paths']==[nodes]
    print('PASS two L shapes, overlap, replan, reopen, source unchanged')


if __name__=='__main__':
    main(scenario)
