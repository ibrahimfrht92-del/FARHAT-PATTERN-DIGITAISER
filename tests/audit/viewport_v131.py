"""Engineering viewport regression checks through visible browser interactions."""
import os
from pathlib import Path

from editor_v131 import main


def viewport(page):
    page.goto('http://127.0.0.1:18731')
    page.evaluate("localStorage.cadUnit = 'mm'")
    page.get_by_role('button',name='Editor help').click()
    page.get_by_role('button',name='Open practice workspace').click()
    cad=page.locator('#cad')
    cad.focus()
    page.locator('#ruler-x text').first.wait_for()
    assert 'mm' in page.locator('#ruler-x').text_content()
    assert page.locator('#world-grid').get_attribute('data-unit')=='mm'
    x,y=cad.evaluate('(e)=>{const r=e.getBoundingClientRect();return [r.x+r.width*.61,r.y+r.height*.56]}')
    x,y=round(x),round(y)
    world=lambda: cad.evaluate('(e,p)=>{const q=new DOMPoint(...p).matrixTransform(e.getScreenCTM().inverse());return [q.x,q.y]}',[x,y])
    page.mouse.move(x,y)
    page.mouse.down(button='middle')
    page.mouse.move(x+230,y,steps=5)
    page.mouse.up(button='middle')
    page.wait_for_function("document.querySelector('#ruler-x').textContent.includes('-')")
    before=world()
    basis=cad.get_attribute('viewBox')
    header=page.locator('header').bounding_box()
    page.mouse.move(x,y)
    page.keyboard.down('Control')
    page.mouse.wheel(0,-110)
    page.keyboard.up('Control')
    page.wait_for_function("(basis)=>document.querySelector('#cad').getAttribute('viewBox')!==basis",arg=basis)
    assert max(abs(p-q) for p,q in zip(before,world()))<.001
    assert page.locator('header').bounding_box()==header
    page.keyboard.press('g')
    assert cad.locator('#world-grid').get_attribute('visibility')=='hidden'
    assert page.locator('#ruler-x').is_visible()
    page.keyboard.press('r')
    assert not page.locator('#ruler-x').is_visible()
    page.keyboard.press('g')
    page.keyboard.press('r')
    basis=cad.get_attribute('viewBox')
    page.keyboard.press('m')
    page.mouse.click(x,y)
    page.keyboard.down('Space')
    page.mouse.move(x+10,y+20)
    page.mouse.down()
    page.mouse.move(x+100,y+70,steps=6)
    page.mouse.up()
    page.keyboard.up('Space')
    assert cad.get_attribute('viewBox')!=basis
    assert page.locator('[data-tool=measure]').get_attribute('aria-pressed')=='true'
    assert 'second' in page.locator('#hint').inner_text()
    page.keyboard.press('Escape')
    if os.environ.get('FARAHAT_SCREENSHOTS'):
        page.screenshot(path=Path(os.environ['FARAHAT_SCREENSHOTS'])/'C-rulers-en.png')
    print('PASS signed engineering ticks, real grid units, independent toggles, Ctrl wheel, Space pan and tool retention')


if __name__=='__main__':
    main(viewport)
