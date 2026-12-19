"""Synthetic acquisition and review through the real editor and calibration screens."""
import base64
import os
from pathlib import Path
import tempfile

from editor_v131 import main


def point(page, selector, x, y):
    page.locator(selector).scroll_into_view_if_needed()
    sx,sy=page.locator(selector).evaluate('''(node, xy)=>{
        const p=new DOMPoint(...xy).matrixTransform(node.getScreenCTM())
        return [p.x,p.y]
    }''',[x,y])
    page.mouse.click(sx,sy)


def source(page,path):
    encoded=page.evaluate('''()=>{
        const c=document.createElement('canvas'); c.width=800;c.height=600;
        const ctx=c.getContext('2d');
        ctx.fillStyle='#202020';ctx.fillRect(0,0,800,600)
        ctx.fillStyle='#f5f5ed';ctx.beginPath()
        for(const [x,y] of [[125,120],[380,120],[382,155],[395,155],[395,120],
                            [650,120],[645,386],[550,450],[150,460],[100,410]])ctx.lineTo(x,y)
        ctx.closePath();ctx.fill();return c.toDataURL().split(',')[1]
    }''')
    path.write_bytes(base64.b64decode(encoded))


def save_screen(page,name):
    if os.environ.get('FARAHAT_SCREENSHOTS'):
        page.screenshot(path=Path(os.environ['FARAHAT_SCREENSHOTS'])/name)


def acquire(page,path,method):
    page.locator('nav').get_by_role('button',name='New digitization').click()
    page.locator('#import-method').select_option(method)
    page.locator('#files').set_input_files(str(path))


def scenario(page):
    page.goto('http://127.0.0.1:18731')
    with tempfile.TemporaryDirectory() as temp:
        path=Path(temp)/'synthetic-upholstery.png'
        source(page,path)
        acquire(page,path,'manual')
        page.get_by_role('button',name='Place calibration references').first.click()
        page.locator("#calibration-image image").wait_for(state="attached")
        page.wait_for_function("""async () => {
          const image = new Image()
          image.src = document.querySelector('#calibration-image image').getAttribute('href')
          await image.decode()
          return image.naturalWidth === 800 && image.naturalHeight === 600
        }""")
        page.locator('#ref-width').fill('390')
        page.locator('#ref-height').fill('290')
        points=[(10,10,0,0),(790,10,390,0),(790,590,390,290),(10,590,0,290),
                (200,300,95,145),(620,220,305,105)]
        for i,(x,y,u,v) in enumerate(points,1):
            point(page,'#calibration-image',x,y)
            page.get_by_label(f'X {i}',exact=True).fill(str(u))
            page.get_by_label(f'Y {i}',exact=True).fill(str(v))
            if i>4: page.get_by_label(f'Check {i}',exact=True).check()
        save_screen(page,'D-manual-reference-en.png')
        page.get_by_role('button',name='Calibrate and extract').click()
        try:
            page.locator('#queue > section').first.get_by_role('button',name='Edit piece',exact=False).first.click(timeout=25000)
        except Exception:
            print(page.locator('main').inner_text())
            print(page.request.get('http://127.0.0.1:18731/jobs').json())
            raise
        page.locator('#cad').wait_for()
        saved=page.evaluate('()=>part')
        assert page.request.get('http://127.0.0.1:18731/original/'+saved['id']).body()==path.read_bytes()
        assert saved['calibration']['method']=='manual'
        assert saved['calibration']['units']=='mm'
        assert saved['calibration']['check_max']<1
        assert abs(saved['metrics']['width']-275)<2
        denied=page.request.get('http://127.0.0.1:18731/export/dxf?id='+saved['id'])
        assert denied.status==400
        print('PASS markerless photo, manual homography, independent residuals, automatic outline and review gate')
        acquire(page,path,'free')
        try:
            page.locator('#queue > section').first.get_by_role('button',name='Edit piece',exact=False).first.click(timeout=25000)
        except Exception:
            print(page.locator('main').inner_text())
            print(page.request.get('http://127.0.0.1:18731/jobs').json())
            raise
        page.locator('#cad').wait_for()
        draft=page.evaluate('()=>part')
        assert draft['calibration']['units']=='px'
        assert abs(draft['metrics']['width']-550)<2
        assert page.request.get('http://127.0.0.1:18731/export/pdf?id='+draft['id']).status==400
        assert page.request.get('http://127.0.0.1:18731/export/json?id='+draft['id']).json()['units']=='px'
        save_screen(page,'D-free-draft-en.png')
        page.locator('nav').get_by_role('button',name='Quality inspection').click()
        page.get_by_role('button',name='Reject extracted piece').click()
        page.get_by_role('button',name='Restore rejected piece').wait_for()
        assert page.request.get('http://127.0.0.1:18731/export/json?id='+draft['id']).status==400
        page.get_by_role('button',name='Restore rejected piece').click()
        page.get_by_role('button',name='Reject extracted piece').wait_for()
        page.get_by_role('button',name='Start calibration').click()
        page.get_by_role('button',name='Place calibration references').first.wait_for()
        print('PASS pixel draft in px, reject/restore, export gate and recalibration from original')
        page.locator('nav').get_by_role('button',name='New digitization').click()
        page.locator('#import-method').select_option('free')
        page.locator('#import-trace').select_option('manual')
        page.locator('#files').set_input_files(str(path))
        page.locator('#queue > section').first.get_by_role('button',name='Trace outline in pixels').click()
        page.locator('#cad').wait_for()
        for x,y in [(125,120),(650,120),(550,450),(150,460)]:
            point(page,'#cad',x,y)
        page.get_by_role('button',name='Finish drawing',exact=True).click()
        page.locator('#cad-visible').wait_for(state='attached')
        traced=page.evaluate('()=>part')
        assert traced['calibration']['units']=='px' and traced['source']==draft['source']
        page.get_by_role('button',name='العربية',exact=True).click()
        page.locator('nav').get_by_role('button',name='مكتبة الباترونات').click()
        page.get_by_role('button',name=traced['name'],exact=False).click()
        assert page.locator('html').get_attribute('dir')=='rtl'
        page.locator('#editor-review').filter(has_text='اسطمبة لم تُحدد مقاساتها بعد').wait_for()
        save_screen(page,'E-pixel-review-ar.png')
        print('PASS manual silhouette traced with clicks, saved from original and reopened in Arabic')


if __name__=='__main__':
    main(scenario)
