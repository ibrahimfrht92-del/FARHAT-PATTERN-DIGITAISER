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
    import os
    if os.environ.get('GRAFIS_SHOTS'):
        p.screenshot(path=os.path.join(os.environ['GRAFIS_SHOTS'],'roll.png'))
    p.locator('#undo-place').click()
    p.get_by_text('Overlap, spacing or bounds #1',exact=False).wait_for()
    p.locator('#redo-place').click()
    p.get_by_text('Study fits',exact=False).wait_for()
    p.locator('details:has(#stock-rings) summary').click()
    p.locator('#stock-rings').fill('0,0 400,0 400,300 0,240\n20,20 80,20 80,60 20,60')
    p.locator('#check-place').click()
    p.get_by_text('Overlap, spacing or bounds #1',exact=False).wait_for()
    p.locator('#auto-place').click()
    p.get_by_text('Study fits',exact=False).wait_for()
    p.locator('#study-name').fill('Bench roll')
    with p.expect_response('**/api/save-study') as saved:
        p.locator('#save-place').click()
    assert saved.value.ok
    p.evaluate("Object.keys(localStorage).filter(k=>k.startsWith('study:')).forEach(k=>localStorage.removeItem(k))")
    p.locator('dialog form button').click()
    p.locator('#open-studies').click()
    p.get_by_role('button',name='Bench roll',exact=False).click()
    assert '20,20' in p.locator('#stock-rings').input_value()
    p.get_by_text('Study fits',exact=False).wait_for()
    assert p.evaluate("id=>api('get',{id})",a['id'])['paths']==[nodes]
    p.locator("dialog form button").click()
    p.locator("#sheet-study").click()
    p.locator("#technical-sheet article").wait_for()
    assert "Quantity 2" in p.locator("#technical-sheet").inner_text()
    import os
    if os.environ.get('GRAFIS_SHOTS'):
        p.screenshot(path=os.path.join(os.environ['GRAFIS_SHOTS'],'sheet.png'))
    import subprocess, shutil
    pdf=p.pdf(format="A4")
    if shutil.which("pdftotext"):
        text=subprocess.check_output(["pdftotext","-","-"],input=pdf)
        assert b"Armrest" in text and b"Quantity 2" in text and b"Dashboard" not in text, text
        print("PASS Chromium sheet PDF text readback")
    print('PASS two L shapes, overlap, replan, reopen, source unchanged')


if __name__=='__main__':
    main(scenario)
