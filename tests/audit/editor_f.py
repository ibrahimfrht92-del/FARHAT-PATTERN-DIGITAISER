"""Phase F acceptance against an isolated application database."""
import io
import math
import os
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile

from playwright.sync_api import expect, sync_playwright

from editor_d import Workspace, create_manual

ROOT = 'http://127.0.0.1:18731'
HEADERS = {'X-Farahat': '1'}


def api(page, action, **data):
    response = page.request.post(f'{ROOT}/api/{action}', headers=HEADERS, data=data)
    assert response.ok, response.text()
    return response.json()


def navigate(page, label):
    page.locator('nav').get_by_role('button', name=label, exact=True).click()


def create_fixture(page, name, code, piece, model='Transit', reviewed=True):
    nodes = [{'p': [x, y], 'k': 'L'} for x, y in [(10, 10), (100, 10), (100, 60), (10, 60)]]
    item = api(page, 'manual', name=name, nodes=nodes)
    api(page, 'save', id=item['id'], expected_version=item['version'],
        reviewed=reviewed, meta={'make': 'Ford', 'model': model, 'year': '2020',
                                 'seat': 'Front', 'component': 'Bolster',
                                 'code': code, 'piece': piece, 'revision': 'A'})
    return item['id']


def catalog(page):
    work = Workspace(page)
    create_manual(work)
    navigate(page, 'Quality inspection')
    for field, value in {'make': 'Ford', 'model': 'Transit', 'year': '2020', 'seat': 'Front',
                         'component': 'Bolster', 'code': 'FT20', 'piece': '01', 'revision': 'B'}.items():
        page.locator(f'#{field}').fill(value)
    page.locator('#manual-reviewed').check()
    with page.expect_response(lambda r: r.url.endswith('/api/save')) as result:
        page.get_by_role('button', name='Save review').click()
    assert result.value.ok
    edited = work.saved()
    assert edited['meta']['piece'] == '01' and edited['meta']['revision'] == 'B'
    assert edited['reviewed']
    other = create_fixture(page, 'Right side', 'FT20', '02')
    dupe = create_fixture(page, 'Left backup', 'FT20', '01', reviewed=False)
    create_fixture(page, 'Another model', 'FT20', '01', model='Ranger')
    navigate(page, 'Pattern library')
    expect(page.locator('.duplicate-hint')).to_have_count(2)
    page.locator('#filter-make').select_option('ford')
    page.locator('#filter-model').select_option('transit')
    page.locator('#filter-year').select_option('2020')
    page.locator('#catalog-more:not([open]) > summary').click()
    page.locator('#filter-revision').select_option('b')
    expect(page.locator('#results article')).to_have_count(1)
    page.locator(f'#results [value="{edited["id"]}"]').check()
    page.locator('#filter-revision').select_option('a')
    page.locator('#search').fill('right front ft20')
    expect(page.locator('#results article')).to_have_count(1)
    page.locator(f'#results [value="{other}"]').check()
    expect(page.locator('#catalog-count')).to_contain_text('2 selected')
    page.locator('.catalog-options').get_by_role('button', name='Export center').click()
    expect(page.locator('.cards article')).to_have_count(2)
    with page.expect_download() as downloaded:
        page.get_by_role('button', name='DXF', exact=True).click()
    page.locator("dialog").get_by_role("button",name="Continue",exact=True).click()
    with ZipFile(downloaded.value.path()) as archive:
        assert set(archive.namelist()) == {edited['id']+'.dxf', other+'.dxf'}
        assert all(b'LWPOLYLINE' in archive.read(name) for name in archive.namelist())
    blocked = page.request.get(f'{ROOT}/export/dxf?id={other}&id={dupe}')
    assert blocked.status == 400
    navigate(page, 'Pattern library')
    expect(page.locator(f'#results [value="{other}"]')).to_be_checked()
    page.get_by_role('button', name='Clear selection').click()
    expect(page.locator('#catalog-count')).to_contain_text('0 selected')
    print('PASS metadata, combined filters, duplicate hints, retained selections, actual DXF ZIP and batch review gate')
    return edited['id']


def practice(page, original):
    before = api(page, 'get', id=original)
    records = api(page, 'list')
    backup = page.request.get(f'{ROOT}/backup').body()
    writes = []
    page.on('request', lambda request: writes.append(request.url.rsplit('/', 1)[-1])
            if request.method == 'POST' else None)
    navigate(page, 'Editor help')
    expect(page.locator('.tool-help details')).to_have_count(40)
    expect(page.locator('.tool-help')).to_contain_text('drag a box across edges')
    page.get_by_text('Circular hole', exact=True).click()
    expect(page.locator('.tool-help')).to_contain_text('an 8 mm hole')
    page.get_by_role('button', name='Open practice workspace').click()
    expect(page.locator('#metrics')).to_contain_text('180.00 × 120.00 mm')
    handle=page.locator('#cad [data-node][data-key=p]').first
    width=handle.bounding_box()['width']
    page.evaluate("()=>window.firstPracticeHandle=document.querySelector('#cad [data-node]')")
    drawing=page.locator('#cad').bounding_box()
    page.mouse.move(drawing['x']+drawing['width']/2,drawing['y']+drawing['height']/2)
    zoom=page.locator('#cad').get_attribute('viewBox')
    page.mouse.wheel(0,-120)
    page.wait_for_function("(old)=>document.querySelector('#cad').getAttribute('viewBox')!==old",arg=zoom)
    assert abs(width-handle.bounding_box()['width'])<.05
    assert page.evaluate("()=>window.firstPracticeHandle===document.querySelector('#cad [data-node]')")
    page.get_by_text('Active tool help', exact=True).click()
    page.locator('#tools [data-tool=CIRCLE_HOLE]').click()
    expect(page.locator('#active-tool-help')).to_contain_text('8 mm')
    page.locator('#precision-panel > summary').click()
    for x in ('30','34'):
        page.locator('#precision-first').fill(x)
        page.locator('#precision-second').fill('30')
        page.get_by_role('button', name='Enter exact point').click()
    expect(page.locator('#saved')).to_contain_text('temporary')
    expect(page.locator('#metrics')).to_contain_text('625.13 mm')
    area=float(page.locator('#metrics .mono').inner_text().split(' ')[0])
    assert abs(area-(21600-math.pi*4**2))<.5
    page.get_by_role('button', name='Undo', exact=True).click()
    expect(page.locator('#metrics')).to_contain_text('21600.0')
    page.get_by_role('button', name='Redo', exact=True).click()
    expect(page.locator('#metrics')).to_contain_text('625.13 mm')
    navigate(page, 'Export center')
    expect(page.locator('#toast')).to_contain_text('no saved pattern')
    page.get_by_role('button', name='Reset', exact=True).click()
    expect(page.locator('#metrics')).to_contain_text('21600.0')
    navigate(page, 'Pattern library')
    assert 'practice' in writes and not {'manual', 'save', 'duplicate'}.intersection(writes)
    assert records == api(page, 'list') and before == api(page, 'get', id=original)
    with ZipFile(io.BytesIO(backup)) as first, ZipFile(io.BytesIO(page.request.get(f'{ROOT}/backup').body())) as second:
        assert first.read('library.db') == second.read('library.db')
    print('PASS real editor help, practice hole/undo/redo/reset, export disabled, customer database byte-identical')
    print('PASS mouse-wheel zoom retains scene node identity and handle screen size')


def main():
    with subprocess.Popen([sys.argv[1], 'tests/servers.py'], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE) as server:
        try:
            assert server.stdout.readline().strip() == b'ready'
            with sync_playwright() as tools:
                browser = tools.chromium.launch(executable_path=os.getenv('CHROMIUM', '/usr/bin/chromium'))
                page = browser.new_page(viewport={'width': 1366, 'height': 768})
                errors = []
                page.on('pageerror', lambda error: errors.append(str(error)))
                practice(page, catalog(page))
                page.get_by_role('button', name='العربية', exact=True).click()
                navigate(page, 'دليل المحرر')
                expect(page.locator('html')).to_have_attribute('dir', 'rtl')
                page.get_by_role('button', name='افتح مساحة التدريب').click()
                expect(page.locator('.practice-banner')).to_contain_text('تدريب مؤقت')
                print('PASS Arabic RTL library and help navigation')
                if os.getenv('FARAHAT_AUDIT_SCREENSHOTS'):
                    page.screenshot(path=Path(os.environ['FARAHAT_AUDIT_SCREENSHOTS'])/'practice-ar.png')
                assert not errors, errors
                browser.close()
        finally:
            server.stdin.close()
            server.wait(timeout=10)


if __name__ == '__main__':
    main()
