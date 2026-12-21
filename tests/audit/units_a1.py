"""Exercise free drawing in a fresh profile through the visible editor."""
import os
from math import isclose
from editor_d import Workspace
from editor_e import click_point, exact, tool
from editor_v131 import main


def drawing(page):
    work = Workspace(page)
    page.goto('http://127.0.0.1:18731')
    library = page.locator('nav').get_by_role('button', name='Pattern library')
    library.click()
    page.get_by_role('button', name='New manual pattern').click()
    unit = page.locator('#drawing-unit')
    assert unit.input_value() == 'cm'
    page.locator('#name').fill('A1 rectangle')
    work.draw('rectangle', [(0, 0), (125, 50)])
    page.locator('#cad-visible').wait_for(state='attached')
    original = work.saved()
    assert original['calibration'] is None and original['source'] is None
    labels = {'cm':'125.00 × 50.00', 'mm':'1250.00 × 500.00', 'in':'49.21 × 19.69'}
    page.get_by_text('Visual reference (temporary)').click()
    page.locator('.manual input[type=file]').set_input_files('tests/sample.png')
    page.locator('#cad-scene image').wait_for(state='attached')
    page.locator('#ref-opacity').press('Home')
    assert page.locator('#cad-scene image').get_attribute('opacity')=='0'
    assert page.locator('#cad-scene [data-seg]').count()>=4
    page.get_by_role('button',name='Remove image').click()
    assert page.locator('#cad-scene image').count() == 0
    assert work.saved()['source'] is None
    previous = None
    for key in ['cm','mm','in'] * 3:
        unit.select_option(key)
        assert isclose(page.evaluate('gridSpacing()'), 1)
        assert labels[key] in page.locator('#metrics').inner_text()
        ticks = [page.locator('#ruler-'+axis+' text').all_text_contents() for axis in 'xy']
        if previous:
            assert all(x != y for x,y in zip(previous,ticks)), ticks
        previous = ticks
        assert work.saved()['paths'] == original['paths']
    print('PASS cm default, rectangle, repeated changes and both rulers')
    if screenshot_dir := os.getenv("FARAHAT_RELEASE_SCREENSHOTS"):
        page.screenshot(path=f"{screenshot_dir}/units-and-rulers.png")
    for key, value, mm in [('mm',5,5),('cm',0.5,5),('in',0.5,12.7),('in',0.75,19.05)]:
        unit.select_option(key)
        seam = page.locator('#seam-width')
        seam.fill(str(value))
        seam.press('Tab')
        saved = work.saved()
        assert isclose(saved['offset'], mm), saved['offset']
        axes = zip(*saved['metrics']['seams'][0])
        sizes = [max(axis)-min(axis) for axis in axes]
        assert all(isclose(size,base+2*mm) for size,base in zip(sizes,[1250,500])), sizes
        print('PASS',value,key,sizes)
    page.reload()
    library.click()
    page.get_by_role('button',name='A1 rectangle').click()
    assert unit.input_value() == 'in'
    assert work.saved()['paths'] == original['paths']
    assert work.saved()['metrics']['seams'] == saved['metrics']['seams']
    print('PASS reopen and preference')
    unit.select_option('cm')
    assert '6250.0 cm²' in page.locator('#metrics').inner_text()
    page.locator('#seam-width').fill('0')
    page.locator('#seam-width').press('Tab')
    work.saved()
    page.locator('#notchWidth').fill('1')
    page.locator('#notchDepth').fill('2')
    unit.select_option('mm')
    assert page.locator('#notchDepth').input_value() == '20'
    tool(page, 'vcut')
    click_point(page, [600,500])
    exact(page,600,490)
    points = [node['p'] for node in work.saved()['paths'][0]]
    assert all(p in points for p in [[595,500],[600,480],[605,500]]), points
    print('PASS square units and 10 x 20 mm V notch')


if __name__ == '__main__':
    main(drawing)
