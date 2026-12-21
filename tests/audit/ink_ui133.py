"""Ground truth geometry is specified independently before import."""
from editor_v131 import main
import base64

def scenario(p):
    p.goto('http://127.0.0.1:18731')
    p.locator('nav').get_by_role('button',name='New digitization').click()
    encoded=p.evaluate("""()=>{
        const c=document.createElement('canvas')
        c.width=480;c.height=650
        const q=c.getContext('2d')
        q.fillStyle='#b4b4b4';q.fillRect(0,0,480,650)
        q.fillStyle='rgb(219,207,188)';q.fillRect(60,80,360,500)
        q.fillStyle='#1e1e1e';q.fillRect(130,80,10,190)
        q.fillStyle='#b4b4b4';q.fillRect(260,80,10,125)
        q.beginPath();q.arc(300,350,22,0,2*Math.PI);q.fill()
        return c.toDataURL().split(',')[1]
    }""")
    p.locator('#files').set_input_files(dict(name='ink.png',mimeType='image/png',buffer=base64.b64decode(encoded)))
    queue=p.locator('#queue > section').first
    queue.get_by_role('button',name='Edit piece',exact=False).first.click(timeout=20000)
    p.locator('#compare-photo').check()
    p.locator('#mark-review').check()
    doc=p.evaluate('part')
    assert len(doc['rings'])==2
    assert doc['calibration']['units']=='px'
    assert p.request.get('http://127.0.0.1:18731/export/dxf?id='+doc['id']).status==400
    outer,hole=doc['rings']
    def top_edge(x):
        return min(y+(v-y)*(x-a)/(b-a) for (a,y),(b,v) in zip(outer,outer[1:]+outer[:1])
                   if min(a,b)<=x<max(a,b))
    top=top_edge(135)
    depth=top_edge(265)-top_edge(210)
    diameter=max(x for x,y in hole)-min(x for x,y in hole)
    print('Top at pen',top,'slot depth',depth,'diameter',diameter,'px')
    assert top<90 and abs(depth-125)<=4 and abs(diameter-44)<=4
    print('PASS compared photo, mark review, slot, punch, export gate')
if __name__=='__main__':
    main(scenario)
