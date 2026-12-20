"""Phase D workflows using Chromium over an isolated loopback library."""
from xml.etree import ElementTree
import math
import os
from pathlib import Path
import subprocess
import sys

from playwright.sync_api import sync_playwright


class Workspace:
    def __init__(self, page):
        self.page = page

    def saved(self):
        return self.page.evaluate('async()=>{await chain;return api("get",{id:part.id})}')

    def point(self, xy):
        x, y = xy
        for field, value in (("x", x), ("y", y)):
            self.page.locator(f'#cad-{field}').fill(str(value))
        self.page.get_by_role('button', name='Place point', exact=True).click()

    def draw(self, kind, points, finish=False):
        p = self.page
        if not p.locator('#cad-panel').evaluate('(panel)=>panel.open'):
            p.locator('#cad-panel > summary').click()
        p.locator('#cad-kind').select_option(kind)
        p.get_by_role('button', name='Start drawing').click()
        for point in points:
            self.point(point)
        if finish:
            p.get_by_role('button', name='Finish drawing').click()

    def select(self, entity, index=0):
        self.page.locator('[data-tool=move]').click()
        self.choose(entity, index)

    def choose(self, entity, index=0):
        hit = self.page.locator(f'[data-cad-id="{entity["id"]}"][data-cad-segment="{index}"]:not([data-cad-key])')
        x, y = hit.evaluate("""p=>{
            const v=p.getPointAtLength(p.getTotalLength()*.38).matrixTransform(p.getScreenCTM())
            return [v.x,v.y]
        }""")
        self.page.mouse.click(x, y)

    def action(self, key):
        if not self.page.locator('#cad-modify').evaluate('(panel)=>panel.open'):
            self.page.locator('#cad-modify summary').click()
        self.page.locator(f'[data-cad-action="{key}"]').click()

    def get(self, entity):
        return next(x for x in self.saved()['construction'] if x['id'] == entity['id'])


def create_manual(work):
    p = work.page
    p.goto('http://127.0.0.1:18731')
    p.evaluate("localStorage.cadUnit = 'mm'")
    p.locator('nav').get_by_role('button',name='Pattern library').click()
    p.get_by_role('button', name='New manual pattern').click()
    p.locator('#name').fill('Manual test outline')
    work.draw('polygon', [(10,10),(40,40),(10,40),(40,10)], finish=True)
    p.get_by_text('Invalid geometry', exact=False).first.wait_for()
    assert not p.evaluate('()=>part.id')
    p.keyboard.press('Escape')
    work.draw('rectangle', [(5,5),(185,125)])
    p.locator('#cad-visible').wait_for(state='attached')
    saved = work.saved()
    assert saved['origin']=='manual' and saved['calibration'] is None and saved['source'] is None
    assert saved['raw'] is None and saved['metrics']['status']=='unverified'
    assert saved['metrics']['width']==180 and saved['metrics']['height']==120
    assert saved['metrics']['area']==21600 and saved['metrics']['perimeter']==600
    print('PASS invalid scratch contour remains unsaved; manual rectangle is exact and has no photo provenance')
    return saved


def draw_entities(work, baseline):
    p = work.page
    rows = [
        ('line',[(30,30),(60,30)],False,2,{'L'}),
        ('polyline',[(10,15),(20,18),(25,15)],True,3,{'L'}),
        ('rectangle',[(75,20),(95,38)],False,4,{'L'}),
        ('polygon',[(108,18),(128,18),(119,35)],True,3,{'L'}),
        ('circle',[(145,30),(153,30)],False,4,{'A'}),
        ('arc',[(20,65),(30,55),(40,65)],False,2,{'A','L'}),
        ('quadratic',[(52,65),(62,54),(72,65)],False,2,{'C','L'}),
        ('cubic',[(85,62),(94,48),(105,72),(114,62)],False,2,{'C','L'}),
    ]
    entities = {}
    for kind, points, finish, size, types in rows:
        work.draw(kind, points, finish)
        saved = work.saved()
        entity = saved['construction'][-1]
        assert len(entity['nodes'])==size and {n['k'] for n in entity['nodes']}==types,(kind,entity)
        assert entity['closed']==(kind in ('rectangle','polygon','circle'))
        assert saved['paths']==baseline['paths'] and saved['metrics']['area']==21600
        entities[kind]=entity
    assert len({v['id'] for v in entities.values()})==8
    circle = entities['circle']['nodes']
    assert circle[0]['p']==[153,30] and abs(circle[0]['b']-math.tan(math.pi/8))<1e-12
    assert entities['cubic']['nodes'][0]['d']==[105,72]
    p.locator('#cad-kind').select_option('polyline')
    p.get_by_role('button', name='Start drawing').click()
    work.point((70,85))
    p.keyboard.press('Escape')
    assert len(work.saved()['construction'])==8
    p.locator('#cad-kind').select_option('line')
    p.get_by_role('button',name='Start drawing').click()
    start,end=p.evaluate("""()=>{
       const m=document.querySelector('#cad').getScreenCTM()
       return [[30,90],[60,90]].map(([x,y])=>{
         const p=new DOMPoint(x,y).matrixTransform(m);return [p.x,p.y]
       })
    }""")
    p.mouse.click(*start)
    p.mouse.move(*end)
    p.locator('#cad-preview path').wait_for(state='attached')
    assert len(work.saved()['construction'])==8
    p.mouse.click(*end)
    line=work.saved()['construction'][-1]
    assert math.dist(line['nodes'][0]['p'],[30,90])<.5
    assert math.dist(line['nodes'][1]['p'],[60,90])<.5
    p.get_by_role('button',name='Undo',exact=True).click()
    assert len(work.saved()['construction'])==8
    print('PASS eight native shapes, typed coordinates, mouse preview and placement, and unchanged cut geometry')
    return entities


def modify(work, e):
    p = work.page
    line=e['line']
    work.select(line)
    work.action('toCurve')
    assert work.get(line)['nodes'][0]['k']=='C'
    work.action('toLine')
    assert work.get(line)['nodes'][0]['k']=='L'
    work.action('split')
    assert work.get(line)['nodes'][1]['p']==[45,30]
    p.get_by_role('button',name='Undo',exact=True).click()
    assert work.get(line)==line
    p.get_by_role('button',name='Redo',exact=True).click()
    assert len(work.get(line)['nodes'])==3
    p.get_by_role('button',name='Undo',exact=True).click()
    assert work.get(line)==line

    work.draw('line', [(48,26),(48,34)])
    reference=work.saved()['construction'][-1]
    work.select(line)
    work.action('trim')
    work.choose(reference)
    assert work.get(line)['nodes'][-1]['p']==[48,30]
    work.draw('line', [(57,26),(57,34)])
    reference=work.saved()['construction'][-1]
    work.select(line)
    work.action('extend')
    work.choose(reference)
    assert work.get(line)['nodes'][-1]['p']==[57,30]
    work.draw('line', [(57,30),(65,37)])
    adjoining=work.saved()['construction'][-1]
    work.select(line)
    work.action('join')
    work.choose(adjoining)
    assert work.get(line)['nodes'][-1]['p']==[65,37]
    assert all(x['id']!=adjoining['id'] for x in work.saved()['construction'])

    work.select(e['polyline'])
    work.action('close')
    assert work.get(e['polyline'])['closed']

    shape=e['rectangle']
    work.select(shape)
    if not p.locator('#cad-modify').evaluate('(panel)=>panel.open'):
        p.locator('#cad-modify summary').click()
    p.locator('#cad-dx').fill('5')
    p.locator('#cad-dy').fill('10')
    work.action('move')
    assert work.get(shape)['nodes'][0]['p']==[80,30]
    work.action('rotate')
    assert work.get(shape)['nodes'][1]['p']==[80,50]
    work.action('mirror')
    assert work.get(shape)['nodes'][2]['p']==[98,50]
    work.action('duplicate')
    duplicate=work.saved()['construction'][-1]
    assert duplicate['id']!=shape['id'] and duplicate['nodes'][0]['p']==[85,40]
    work.action('delete')
    assert all(x['id']!=duplicate['id'] for x in work.saved()['construction'])

    curve=e['cubic']
    work.select(curve)
    handle=p.locator(f'[data-cad-id="{curve["id"]}"][data-cad-key="c"]').bounding_box()
    x=handle['x']+handle['width']/2
    y=handle['y']+handle['height']/2
    p.mouse.move(x,y)
    p.mouse.down()
    p.mouse.move(x+5,y+3)
    assert work.get(curve)==curve
    p.mouse.up()
    assert work.get(curve)['nodes'][0]['c']!=curve['nodes'][0]['c']
    print('PASS construction trim, extend, join, close, split, undo/redo, transforms, conversions and Bézier handle drag')


def export_and_reopen(work, baseline):
    p=work.page
    saved=work.saved()
    assert saved['paths']==baseline['paths']
    key=saved['id']
    p.locator('nav').get_by_role('button',name='Pattern library').click()
    p.get_by_role('button',name='Manual test outline',exact=False).click()
    p.locator('#cad').wait_for()
    assert work.saved()['construction']==saved['construction']
    root=f'http://127.0.0.1:18731/export/'
    assert p.request.get(root+'json?id='+key).status==400
    p.get_by_role('button',name='Review pattern').click()
    p.locator('#review-details').click()
    p.locator('#manual-reviewed').check()
    with p.expect_response(lambda r:r.url.endswith('/api/save')) as response:
        p.get_by_role('button',name='Save review').click()
    assert response.value.ok
    data=p.request.get(root+'json?id='+key).json()
    assert data['schema']==3 and data['construction']==saved['construction']
    assert data['metrics']['status']=='unverified'
    dxf=p.request.get(root+'dxf?id='+key)
    assert dxf.ok and b'CONSTRUCTION' not in dxf.body() and b'LWPOLYLINE' in dxf.body()
    svg=p.request.get(root+'svg?id='+key)
    assert svg.ok and float(ElementTree.fromstring(svg.body()).get('width').removesuffix('mm'))==190
    print('PASS reopen, manual review gate, native JSON, and construction excluded from production DXF')
    if os.getenv('FARAHAT_AUDIT_SCREENSHOTS'):
        p.locator('nav').get_by_role('button',name='Pattern editor').click()
        p.locator('#cad .cad-construction').first.wait_for()
        p.screenshot(path=Path(os.environ['FARAHAT_AUDIT_SCREENSHOTS'])/'phase-d-construction.png')
    p.get_by_role('button',name='العربية',exact=True).click()
    p.locator('nav').get_by_role('button',name='مكتبة الباترونات').click()
    p.get_by_role('button',name='Manual test outline',exact=False).click()
    p.get_by_text('الرسم الإنشائي',exact=True).click()
    p.get_by_role('button',name='ابدأ الرسم').click()
    assert p.locator('html').get_attribute('dir')=='rtl'
    assert p.locator('#hint').inner_text().startswith('الرسم الإنشائي')
    p.keyboard.press('Escape')
    print('PASS Arabic construction controls and cancellation in RTL')



def main():
    with subprocess.Popen([sys.argv[1],'tests/servers.py'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as server:
        try:
            assert server.stdout.readline().strip()==b'ready'
            with sync_playwright() as pw:
                browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'))
                page=browser.new_page(viewport={'width':1366,'height':768})
                page.set_default_timeout(12000)
                errors=[]
                page.on('pageerror',lambda exc:errors.append(str(exc)))
                work=Workspace(page)
                baseline=create_manual(work)
                entities=draw_entities(work,baseline)
                modify(work,entities)
                export_and_reopen(work,baseline)
                assert not errors,errors
                browser.close()
        finally:
            server.stdin.close()
            server.wait(timeout=10)


if __name__=='__main__':
    main()
