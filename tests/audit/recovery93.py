from editor_v131 import main
from pathlib import Path
import tempfile

def scenario(p,base="http://127.0.0.1:18731"):
    p.goto(base)
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'empty.png'
        path.write_bytes(bytes(p.evaluate("""()=>{let c=document.createElement('canvas');c.width=800;c.height=600;return Array.from(atob(c.toDataURL().split(',')[1]),c=>c.charCodeAt(0))}""")))
        p.locator('nav').get_by_role('button',name='New digitization').click()
        p.locator('#files').set_input_files(path)
        p.get_by_role('button',name='Retry',exact=True).click()
        p.wait_for_function("async()=>Object.values(await (await fetch('/jobs')).json()).filter(j=>j.state==='error').length===2")
        p.get_by_role('button',name='Dismiss',exact=True).click()
        p.locator('#clear-failed').wait_for(state='detached')
        assert not p.locator('#queue section').count()
        print('PASS failed extraction, retry and dismissal')
        from calibration_v131 import point
        from editor_d import Workspace
        work=Workspace(p)
        nav=p.locator('nav')
        nav.get_by_role('button',name='New digitization').click()
        p.locator('#import-trace').select_option('manual')
        p.locator('#files').set_input_files(path)
        p.locator('#cad').wait_for()
        for x,y in [(100,110),(600,110),(600,410),(100,410)]:
            point(p,'#cad',x,y)
        p.get_by_role('button',name='Finish drawing',exact=True).click()
        p.wait_for_function('()=>!!part.id')
        draft=work.saved()
        assert draft['calibration']['units']=='px'
        assert p.request.get(base+'/export/pdf?id='+draft['id']).status==400
        p.locator('#set-size').click()
        p.locator('#two-point').click()
        for x in (100,600): point(p,'#distance-photo',x,210)
        p.locator('#distance-value').fill('25')
        assert p.locator('#apply-size').is_disabled()
        p.locator('#distance-flat').check()
        p.locator('#apply-size').click()
        p.locator('#drawing-unit').wait_for()
        sized=work.saved()
        assert abs(sized['metrics']['width']-250)<2
        assert sized['calibration']['distance_reference']['mm']==250
        p.locator('#undo-size').click()
        p.wait_for_function("()=>part.calibration.units==='px'")
        assert work.saved()['paths']==draft['paths']
        p.locator('#set-size').click()
        p.locator('#size-unit').select_option('mm')
        for field,prop in [('length','width'),('width','height')]:
            p.locator('#size-'+field).fill(str(draft['metrics'][prop]/2))
        p.locator('#apply-size').click()
        p.locator('#drawing-unit').select_option('mm')
        p.locator('#drawing-unit').select_option('cm')
        saved=work.saved()
        assert abs(saved['metrics']['width']-draft['metrics']['width']/2)<.01
        nav.get_by_role('button',name='Pattern library').click()
        p.get_by_role('button',name=saved['name']).first.click()
        p.locator('#drawing-unit').wait_for()
        assert work.saved()['paths']==saved['paths']
        nav.get_by_role('button',name='New digitization').click()
        p.locator('#files').set_input_files(path)
        p.get_by_role('button',name='Manual pixel tracing').click()
        p.locator('#cad').wait_for()
        assert p.evaluate('part.scratch&&!!part.pixelJob')
        nav.get_by_role('button',name='New digitization').click()
        p.locator('#files').set_input_files([path,path])
        p.wait_for_function("async()=>Object.values(await (await fetch('/jobs')).json()).filter(j=>!j.dismissed&&j.state==='error').length===2")
        p.locator('#clear-failed').click()
        p.locator('#clear-failed').wait_for(state='detached')
        assert not p.locator('#queue').get_by_text('Retry',exact=True).count()
        assert p.evaluate('id=>api("get",{id})',saved['id'])['paths']==saved['paths']
        assert p.request.get(base+'/original/'+saved['id']).body()==path.read_bytes()
        print('PASS fallback and clear two failures without losing original or drawing')
        print('PASS direct manual, no px PDF, two points, undo, uniform resize, units and reopen')
        return saved
if __name__=='__main__': main(scenario)
