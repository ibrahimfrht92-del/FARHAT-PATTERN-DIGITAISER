from editor_v131 import main


def scenario(p):
    p.goto('http://127.0.0.1:18731')
    for seat in ('Left','Right'):
        a=p.evaluate("d=>api('manual',d)",dict(name=seat,nodes=[dict(k='L',p=v) for v in [[0,0],[40,0],[40,60],[0,60]]]))
        p.evaluate("d=>api('save',d)",dict(id=a['id'],meta=dict(make='Ford',model='Focus',seat=seat,requiredQty='2')))
    p.locator('nav').get_by_role('button',name='Pattern library').click()
    p.locator('#piece-tree > summary').click()
    parent=p.locator('#piece-tree input').first
    parent.check()
    assert '4 pieces required' in p.locator('#catalog-count').inner_text()
    p.locator('#results .pick').first.uncheck()
    assert parent.evaluate('el=>el.indeterminate')
    p.locator('#catalog-more:not([open]) > summary').click()
    p.locator('#filter-seat').select_option('Left'.lower())
    assert p.locator('#piece-tree input').first.evaluate('el=>el.groupIds.length')==1
    print('PASS parent, partial, quantities and filtered groups')


if __name__=='__main__':
    main(scenario)
