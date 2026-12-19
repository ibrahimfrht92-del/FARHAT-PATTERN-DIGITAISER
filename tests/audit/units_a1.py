"""Exercise free drawing in a fresh profile through the visible editor."""
from math import isclose
from editor_d import Workspace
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
    previous = None
    for key in ['cm','mm','in'] * 3:
        unit.select_option(key)
        assert labels[key] in page.locator('#metrics').inner_text()
        ticks = [page.locator('#ruler-'+axis+' text').all_text_contents() for axis in 'xy']
        if previous:
            assert all(x != y for x,y in zip(previous,ticks)), ticks
        previous = ticks
        assert work.saved()['paths'] == original['paths']
    print('PASS cm default, rectangle, repeated changes and both rulers')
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


if __name__ == '__main__':
    main(drawing)
