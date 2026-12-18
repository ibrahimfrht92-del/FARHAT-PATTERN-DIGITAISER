"""Measure the same library and editor interactions against two checkouts."""
import json
import math
import os
from pathlib import Path
import platform
import statistics
import subprocess
import sys

from playwright.sync_api import expect, sync_playwright


def fixtures():
    preview = [[[(i % 20) * 3, (i // 20) * 4 + (i % 2)] for i in range(48)]]
    return [dict(id=f'{i:032x}', name=f'Piece {i:03}', bounds=[0, 0, 120, 80],
                 width=120, height=80, preview=preview, version=3, archived=False,
                 status='reviewed', meta={'make': 'Ford', 'model': f'Model {i % 10}', 'piece': str(i)})
            for i in range(600)]


def report(samples):
    return dict(p50_ms=round(statistics.median(samples), 2),
                p95_ms=round(sorted(samples)[int((len(samples)-1)*.95)], 2))


def run(page):
    rows = fixtures()
    page.route('**/api/list', lambda route: route.fulfill(json=rows))
    page.goto('http://127.0.0.1:18731')
    page.locator('nav').get_by_role('button', name='Pattern library', exact=True).click()
    page.locator('#results article').first.wait_for()
    mounted = page.locator('#results article').count()
    durations = page.evaluate("""async () => {
        const samples = [], field = document.getElementById('search');
        for (let run = 0; run < 24; run++) {
            field.value = run % 2 ? '' : 'Model 4';
            const start = performance.now();
            field.dispatchEvent(new Event('input', {bubbles: true}));
            document.querySelector('#results').getBoundingClientRect();
            samples.push(performance.now() - start);
            await new Promise(requestAnimationFrame);
        }
        return samples.slice(4);
    }""")
    if mounted < len(rows):
        first=page.locator('#results .pick').first
        original=first.get_attribute('value')
        first.check()
        page.locator('#catalog-next').click()
        expect(page.locator('#catalog-count')).to_contain_text('2/17')
        assert page.locator('#results .pick').first.get_attribute('value') != original
        page.locator('#results .pick').first.check()
        page.locator('#catalog-prev').click()
        expect(page.locator(f'#results .pick[value="{original}"]')).to_be_checked()
        expect(page.locator('#catalog-count')).to_contain_text('2 selected')
    circle=[[round(300+250*math.cos(math.tau*i/700),5),round(300+250*math.sin(math.tau*i/700),5)] for i in range(700)]
    nodes=lambda points:[dict(p=p,k='L') for p in points]
    marks=[dict(id=f'{i:032x}',closed=False,nodes=nodes([[100+i,230],[100+i,360]])) for i in range(300)]
    part=dict(id=rows[0]['id'],name='Editor benchmark',rings=[circle],paths=[nodes(circle)],
              construction=marks,lines=[],origin='manual',offset=0,version=1,tolerance=1,
              metrics=dict(seams=[],width=500,height=500,area=196347,perimeter=1570.8,hausdorff=None))
    page.route('**/api/get',lambda route:route.fulfill(json=part))
    page.locator('#results .tile').first.click()
    page.locator('#cad [data-seg]').first.wait_for()
    zoom=page.evaluate("""async () => {
        const svg = document.getElementById('cad'), bounds = svg.getBoundingClientRect(), samples = [];
        for (let run = 0; run < 24; run++) {
            const start = performance.now();
            svg.dispatchEvent(new WheelEvent('wheel', {
                deltaY: run % 2 ? 100 : -100, clientX: bounds.x + bounds.width / 2,
                clientY: bounds.y + bounds.height / 2, bubbles: true, cancelable: true
            }));
            document.querySelector('#cad [data-seg]').getBoundingClientRect();
            samples.push(performance.now() - start);
            await new Promise(requestAnimationFrame);
        }
        return samples.slice(4);
    }""")
    return dict(fixture_rows=len(rows), mounted_thumbnail_cards=mounted,
                filter_and_layout=report(durations), editor_spans=1000, wheel_and_layout=report(zoom))


def main():
    tree = Path(sys.argv[1]).resolve()
    with subprocess.Popen([sys.argv[2], 'tests/servers.py'], cwd=tree,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE) as server:
        try:
            assert server.stdout.readline().strip() == b'ready'
            with sync_playwright() as p:
                browser = p.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'))
                page = browser.new_page(viewport={'width': 1366, 'height': 768})
                memory_limit=Path('/sys/fs/cgroup/memory.max')
                print(json.dumps(dict(platform=platform.platform(), chromium=browser.version,
                                      processors=os.cpu_count(),
                                      cgroup_memory_bytes=memory_limit.read_text().strip() if memory_limit.exists() else None,
                                      **run(page)), indent=2))
                browser.close()
        finally:
            server.stdin.close()
            server.wait(timeout=10)


if __name__ == '__main__':
    main()
