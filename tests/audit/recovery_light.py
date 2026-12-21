from editor_v131 import main
from pathlib import Path
import os
def scenario(p):
 output=Path(os.environ['PRIVATE_PHOTOS']).resolve()/'light-review'
 assert not output.is_relative_to(Path(__file__).resolve().parents[2])
 output.mkdir(exist_ok=True)
 assert len(list(Path(os.environ['PRIVATE_PHOTOS']).glob('*.jpg')))==2
 for i,file in enumerate(sorted(Path(os.environ['PRIVATE_PHOTOS']).glob('*.jpg'))):
    p.goto('http://127.0.0.1:18731')
    p.locator('nav').get_by_role('button',name='New digitization').click()
    count=len(p.request.get('http://127.0.0.1:18731/jobs').json())
    p.locator('#files').set_input_files(str(file))
    p.locator('#queue > section').first.wait_for()
    for _ in range(160):
        jobs=p.request.get("http://127.0.0.1:18731/jobs").json()
        if len(jobs)>count:
            j=max(jobs.values(),key=lambda x:x["created"])
            if j["state"] in ("error","done"):break
        p.wait_for_timeout(250)
    print(i,j['state'],j.get('reason'),len(j['ids']))
    p.wait_for_timeout(1800)
    p.screenshot(path=output/f'queue{i}.png')
    print(p.locator('#queue > section').first.inner_text()[:300])
    p.locator('#queue > section').first.get_by_role('button',name='Assisted correction',exact=False).click()
    svg=p.locator('#mask')
    svg.scroll_into_view_if_needed()
    def drag(start,end):
        for k,pt in enumerate([start,end]):
            x,y=svg.evaluate('(n,pt)=>{const v=new DOMPoint(...pt).matrixTransform(n.getScreenCTM());return [v.x,v.y]}',pt)
            p.mouse.move(x,y,steps=7)
            if not k:p.mouse.down()
        p.mouse.up()
    def preview(label):
        p.locator('#preview-mask').click()
        p.locator('#preview-mask:enabled').wait_for(timeout=40000)
        print(label,p.locator('#mask-result').inner_text(),p.locator('#outlines polygon').count())
        p.screenshot(path=output/f'{label}{i}.png')
    p.locator('#region').click()
    drag(*([(80,100),(1160,3400)] if not i else [(12,180),(590,3880)]))
    preview('region')
    for value in ['128','185','215']:
        p.locator('#paper-level').fill(value)
        preview('level'+value)
        assert p.locator('#outlines polygon').count()==1
        assert p.locator('#apply').is_disabled() and p.locator('#use-auto').is_visible()
        p.locator('#use-auto').click()
        assert p.locator('#paper-level').input_value()=='' and p.locator('#apply').is_enabled()
    p.locator('#paper-level').fill('')
    p.locator('#whole').click()
    p.locator('#fg').click()
    drag(*([(815,2050),(815,2110)] if not i else [(145,900),(145,980)]))
    p.locator('#bg').click()
    drag(*([(1000,800),(1010,880)] if not i else [(555,800),(555,890)]))
    preview('brush')
    assert p.locator('#outlines polygon').count()==1
    p.locator('#region').click()
    drag(*([(400,400),(880,3100)] if not i else [(130,500),(460,3300)]))
    p.locator('#paper-level').fill('128')
    preview('clipped')
    assert not p.locator('#outlines polygon').count() and p.locator('#apply').is_disabled()
main(scenario)
