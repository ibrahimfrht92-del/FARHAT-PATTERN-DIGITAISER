from editor_v131 import main
from pathlib import Path
import tempfile

def scenario(p):
    p.goto('http://127.0.0.1:18731')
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
if __name__=='__main__': main(scenario)
