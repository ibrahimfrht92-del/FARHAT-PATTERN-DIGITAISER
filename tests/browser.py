from playwright.sync_api import sync_playwright
import hashlib,os
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),headless=True)
    p=browser.new_page(viewport=dict(width=1350,height=820))
    errors=[]
    p.on('pageerror',lambda e:(print(e),errors.append(str(e))))
    p.set_default_timeout(8000)
    p.goto('http://127.0.0.1:18731')
    assert p.evaluate('digest(new TextEncoder().encode("abc").buffer)')==hashlib.sha256(b'abc').hexdigest()
    p.get_by_text('Run synthetic sample').click()
    p.get_by_text('Edit piece 1').first.click()
    p.wait_for_selector('#cad [data-seg]')
    assert not p.locator('#raw').is_checked()
    p.locator('#raw').check()
    p.wait_for_selector('#cad polygon')
    p.locator('#raw').uncheck()
    p.evaluate("""async ()=>{
        const before=JSON.stringify(part.paths)
        const path=part.paths[0],i=path.findIndex(n=>n.k==='B'||n.k==='C')
        if(i<0)throw Error('Expected native curve')
        change(()=>splitSegment(path,i))
        await chain
        joinSegment(path,i+1)
        await chain
        if(JSON.stringify(part.paths)!==before)throw Error('Join mismatch')
        historyStep(undo,redo); await chain
        historyStep(redo,undo); await chain
        const a=await api('get',{id:part.id})
        if(JSON.stringify(a.paths)!==before)throw Error('Reload mismatch')
    }""")
    p.locator('#tools [data-tool=move]').click()
    handle=p.locator('#cad [data-key=c]').first
    handle.wait_for()
    pos=handle.bounding_box()
    p.mouse.move(pos['x']+pos['width']/2,pos['y']+pos['height']/2)
    prev=p.evaluate("JSON.stringify(part.paths)")
    p.mouse.down()
    p.mouse.move(pos['x']+pos['width']/2+2,pos['y']+pos['height']/2+1)
    p.mouse.up()
    p.evaluate('()=>chain')
    assert p.evaluate("JSON.stringify(part.paths)")!=prev
    assert p.evaluate("async ()=>JSON.stringify((await api('get',{id:part.id})).paths)")!=prev
    print('PASS native curve split, exact join, undo, redo, handle drag and reload')
    p.locator('[data-tool=measure]').click()
    p.locator('#cad').click(position={'x':100,'y':100})
    p.locator('#cad').click(position={'x':160,'y':130})
    assert 'ΔX' in p.locator('#hint').inner_text()
    p.locator('[data-tool=move]').click()
    p.locator('#tools button[title=Undo]').click()
    p.get_by_text('Mirror').click()
    p.locator('#saved').filter(has_text='Saved').wait_for()
    p.get_by_text('Review pattern').click()
    p.locator('#review-details').click()
    p.locator('#total').fill('5')
    p.locator('#separate').check()
    p.locator('#confirmCount').click()
    p.locator('#confirmed').wait_for()
    p.locator('#width').fill('25')
    p.locator('#height').fill('25')
    p.locator('#limit').fill('1')
    p.get_by_text('Save review').click()
    p.get_by_text('Check failed',exact=False).wait_for()
    p.locator('nav').get_by_text('Export center').click()
    with p.expect_download() as d:p.get_by_text('DXF',exact=True).click()
    p.locator("dialog").get_by_role("button",name="Continue",exact=True).click()
    assert b'LWPOLYLINE' in d.value.path().read_bytes()
    # The release sample's long rectangle includes a V. Other pieces
    # without candidates retain the ordinary count-only export workflow.
    ident=p.evaluate('''async ()=>{
        for (const item of await api('list')){
            const a=await api('get',{id:item.id})
            if(a.fine_features?.some(f=>f.kind==='cut'))return item.id
        }
    }''')
    assert ident
    p.evaluate('async id=>{await loadPart(id);await go("quality")}',ident)
    p.locator('#fineReview').wait_for()
    url='http://127.0.0.1:18731/export/dxf?id='+ident
    assert p.request.get(url).status==400
    p.locator('#review').check()
    p.locator('#fineReview').check()
    p.get_by_text('Save review').click()
    p.get_by_text('✓ Contour review',exact=True).wait_for()
    assert p.request.get(url).status==200
    print('PASS flagged V export blocked until explicit fine and contour review')
    p.get_by_text('العربية').click()
    p.wait_for_selector('.hero')
    assert p.locator('html').get_attribute('dir')=='rtl'
    p.evaluate('async id=>{await loadPart(id);await go("quality")}',ident)
    p.get_by_text('المراجعة اليدوية مطلوبة').wait_for()
    assert p.locator('#fineReview').is_checked()
    print('PASS persisted manual review and Arabic warning')
    for k in ['new','camera','board','settings','library']:
        p.evaluate('(k)=>go(k)',k)
    m=browser.new_page(viewport={'width':390,'height':820})
    m.goto('http://127.0.0.1:18732/test-only/')
    m.locator('#files').set_input_files('tests/sample.png')
    m.get_by_text('Transfer originals').click()
    m.locator('#log').filter(has_text='done').wait_for(timeout=15000)
    print('PASS phone viewport transfer and processing')
    print('JS errors' ,errors)
    assert not errors
    print('PASS synthetic import, editor measurement, mirror autosave, failed dimension check, DXF, RTL navigation, SHA256')
    browser.close()
