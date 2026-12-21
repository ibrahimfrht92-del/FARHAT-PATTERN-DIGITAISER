"""Render the audited Capture steps with actual browser screenshots."""
import os, base64, html
from pathlib import Path
from playwright.sync_api import sync_playwright
here=Path(__file__).resolve().parent
text=(here.parent/'development/CAPTURE.md').read_text()
def embed(path,mime='image/png'):
    return f'data:{mime};base64,'+base64.b64encode((here/path).read_bytes()).decode()

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'))
    for ar in [True,False]:
        steps=text.split('## تشغيل الهاتف' if ar else '## Start and install | التثبيت')[1].split('##')[0].strip().split('\n\n')
        groups=[steps[:2],steps[2:3],steps[3:]] if ar else [steps[:2],steps[2:4],steps[4:]]
        doc='<html dir="'+('rtl' if ar else 'ltr')+'"><style>@font-face{font-family:Cairo;src:url('+embed('../../web/Cairo.ttf','font/ttf')+')}'
        doc+='''@page{size:A4;margin:15mm}body{font:14px/1.55 Cairo;color:#143137}
        article{break-before:page}article:first-of-type{break-before:auto}
        h1{font-size:21px;color:#00635e}img{display:block;max-width:100%;max-height:126mm;margin:4mm auto}
        footer{font-size:13px;color:#435159}</style>'''
        labels=['الربط والتثبيت','التصوير والميزان','المراجعة والنقل'] if ar else ['Pair and install','Camera and level','Review and transfer']
        for title,group,img in zip(labels,groups,['pair','capture-en','capture-ar']):
            doc+='<article><h1>Farhat Capture · '+title+'</h1>'
            if img=='pair':
                doc+='<p>'+('ابدأ بإعداد شهادة موثوقة ووكيل Caddy المحلي على المنفذ 8743 كما في docs/development/CAPTURE.md. البرنامج لا يتضمن الوكيل.' if ar else 'First set up a trusted certificate and local Caddy proxy on 8743 per docs/development/CAPTURE.md. Proxy not bundled.')+'</p>'
            doc+=''.join('<p>'+html.escape(p.replace('**',''))+'</p>' for p in group)
            doc+='<img src="'+embed(img+'.png')+'"><footer>'+('لقطات اختبار Chromium بكاميرا وحساسات محاكاة. لم يُختبر هاتف حقيقي.' if ar else 'Chromium test screenshots with simulated camera and sensor. No field phone yet.')+'</footer></article>'
        page=browser.new_page()
        page.set_content(doc)
        page.evaluate('document.fonts.ready')
        page.pdf(path=here/('capture-'+('ar' if ar else 'en')+'.pdf'),prefer_css_page_size=True)
    browser.close()
