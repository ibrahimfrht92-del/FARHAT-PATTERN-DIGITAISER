"""Capture bilingual catalog evidence from the installed or frozen application."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright


SCREENS = {
    'home': ('Dashboard','الرئيسية'), 'new': ('New digitization','رقمنة جديدة'),
    'process': ('Image processing','معالجة الصور'), 'editor': ('Pattern editor','محرر الباترون'),
    'quality': ('Quality inspection','فحص الجودة'), 'library': ('Pattern library','مكتبة الباترونات'),
    'export': ('Export center','مركز التصدير'), 'board': ('Calibration board','لوحة المعايرة'),
    'camera': ('Camera calibration','معايرة الكاميرا'), 'settings': ('Settings','الإعدادات'),
    'help': ('Editor help','دليل المحرر'),
}
VIEWPORT = {'width':1440,'height':1000}
VERSION = (Path(__file__).resolve().parents[1] / 'VERSION').read_text().strip()


class Catalog:
    def __init__(self, page, output, locale, manifest):
        self.page=page
        self.output=output
        self.locale=locale
        self.language=locale=='ar'
        self.manifest=manifest

    def go(self, key):
        name=SCREENS[key][self.language]
        self.page.locator('nav').get_by_role('button',name=name,exact=True).click()
        expect(self.page.locator('main header b')).to_have_text(name)

    def capture(self, screen, action):
        name=f'v{VERSION}_{self.locale}_{screen}_{action}.png'
        self.page.screenshot(path=self.output/name,animations='disabled')
        self.manifest.append(dict(file=name,locale=self.locale,screen=screen,operation=action,
                                  test='packaged-catalog',viewport=VIEWPORT,
                                  fixture='bundled synthetic sample or temporary practice rectangle'))

    def run(self, url):
        p=self.page
        p.goto(url)
        p.locator('.hero').wait_for()
        if self.language:
            p.get_by_role('button',name='العربية',exact=True).click()
            expect(p.locator('html')).to_have_attribute('dir','rtl')
            p.locator('.hero').wait_for()
        self.capture('home','first-run')
        for key in ('new','board','camera','settings','help'):
            self.go(key)
            self.capture(key,'overview')
        self.go('settings')
        with p.expect_download() as download:
            p.locator('a[href="/backup"]').click()
        assert download.value.path().read_bytes().startswith(b'PK')
        self.capture('settings','backup')
        self.go('home')
        with p.expect_response(lambda response:urlsplit(response.url).path=='/upload') as upload:
            p.locator('button[onclick="sample()"]').click()
        assert upload.value.ok,upload.value.text()
        try:
            p.locator('button[onclick^="loadPart("]').first.wait_for(timeout=40000)
        except Exception:
            print('Sample job diagnostics:',p.request.get(url+'/jobs').text())
            raise
        self.capture('process','synthetic-results')
        p.locator('button[onclick^="loadPart("]').first.click()
        p.locator('#cad [data-seg]').first.wait_for()
        self.capture('editor','synthetic-overlay')
        self.go('library')
        p.locator('#results article').first.wait_for()
        self.capture('library','five-pieces')
        self.go('quality')
        p.locator('#total, #confirmed').first.wait_for()
        if not p.locator('#confirmed').count():
            p.locator('#total').fill('5')
            p.locator('#separate').check()
            p.locator('#confirmCount').click()
        p.locator('#confirmed').wait_for()
        if p.locator('#fineReview').count():
            p.locator('#review').check()
            p.locator('#fineReview').check()
            with p.expect_response(lambda response:response.url.endswith('/api/save')) as review:
                p.locator('button[onclick="review()"]').click()
            assert review.value.ok
        self.capture('quality','count-reviewed')
        self.go('export')
        with p.expect_download() as exported:
            p.get_by_role('button',name='SVG',exact=True).click()
        assert b'<svg' in exported.value.path().read_bytes()
        self.capture('export','svg-download')

        self.go('help')
        p.locator('button[onclick="startPractice()"]').click()
        p.locator('.practice-banner').wait_for()
        self.capture('editor','practice-before')
        p.locator('summary').filter(has_text=('مساعدة الأداة النشطة' if self.language else 'Active tool help')).click()
        for button in p.locator('#tools [data-tool]').all():
            button.click()
            expect(button).to_have_attribute('aria-pressed','true')
            self.capture('editor','tool-'+button.get_attribute('data-tool').lower())
        p.locator('#cad-panel > summary').click()
        for option in p.locator('#cad-kind option').all():
            key=option.get_attribute('value')
            p.locator('#cad-kind').select_option(key)
            p.locator('#cad-start').click()
            self.capture('editor','draw-'+key)
        p.locator('#tools [data-tool=CIRCLE_HOLE]').click()
        p.locator('#precision-panel > summary').click()
        for x in ('35','39'):
            p.locator('#precision-first').fill(x)
            p.locator('#precision-second').fill('35')
            p.locator('#precision-form button').click()
        expect(p.locator('#metrics')).to_contain_text('625.13')
        self.capture('editor','practice-after-hole')
        p.locator('#upholstery-panel > summary').click()
        p.locator('#upholstery-panel').scroll_into_view_if_needed()
        self.capture('editor','upholstery-and-layers')


def main():
    binary=Path(sys.argv[1]).resolve()
    output=Path(sys.argv[2]).resolve()
    output.mkdir(exist_ok=True,parents=True)
    revision=os.environ.get('FARAHAT_BUILD_REVISION') or subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    manifest=[]
    scratch=Path(os.getenv('FARAHAT_EVIDENCE_SCRATCH','.build')).resolve()
    with tempfile.TemporaryDirectory(dir=scratch) as data, sync_playwright() as pw:
        server=subprocess.Popen([binary,'--serve-only'],stdout=subprocess.PIPE,text=True,
                                env=dict(os.environ,XDG_DATA_HOME=data))
        try:
            url=server.stdout.readline().strip()
            assert url.startswith('http://127.0.0.1:'),url
            browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM') or (None if os.getenv('PLAYWRIGHT_BROWSERS_PATH') else '/usr/bin/chromium'))
            for locale in ('en','ar'):
                context=browser.new_context(viewport=VIEWPORT)
                page=context.new_page()
                errors=[]
                page.on('pageerror',lambda error:errors.append(str(error)))
                Catalog(page,output,locale,manifest).run(url)
                assert not errors,errors
                if locale=='en':
                    entries=page.evaluate("""() => ({
                        shortcuts:editorBindings,
                        toolbar:Object.entries(toolGuide).map(([id,[en,ar,steps,example]])=>
                            ({id,en,ar,steps,example,icon:cadIcons[id],cancel:'Escape'})),
                        drawing:Object.entries(drawingModes).map(([id,[en,ar,points]])=>
                            ({id,en,ar,points,steps:shapeGuide[id],cancel:'Escape'})),
                        modification:Object.entries(constructionActions).map(([id,[en,ar]])=>
                            ({id,en,ar,steps:modificationGuide[id],cancel:'Escape'}))
                    })""")
                    (output/'TOOL-REFERENCE.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2),encoding='utf-8')
                context.close()
            info=dict(version=VERSION,revision=revision,browser=browser.version,screens=manifest)
            (output/'manifest.json').write_text(json.dumps(info,indent=2),encoding='utf-8')
            print(f'Captured {len(manifest)} packaged application screenshots in English and Arabic.')
        finally:
            server.terminate()
            assert server.wait(timeout=20)==0


if __name__=='__main__':
    main()
