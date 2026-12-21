"""Render local verified examples to illustrated guides without network calls."""
from pathlib import Path
import base64
from playwright.sync_api import sync_playwright

folder=Path(__file__).resolve().parent
pages=[
('dxf','مراجعة ملف متعدد القطع','Review a multi-piece DXF',
'افتح مكتبة الاسطمبات ثم معاينة DXF. حدّد طبقة المحيط وطبقة الفتحات. استخدم الوحدة المكتوبة في الملف، أو اخترها بعد التحقق إذا كانت مفقودة. راجع عدد القطع ومقاسات كل قطعة والعناصر المستبعدة، ثم أكّد الحفظ.',
'Open Pattern library → DXF preview. Choose the exterior and hole layers. Use the file units or supply verified units when missing. Check each size, hole count and excluded layer before confirming.',
'حتى ٥٠ محيطًا منفصلًا. لو ظهرت فتحة خارج القطع، صحّح المصدر. يظل اعتماد القص معلّقًا.',
'Up to 50 separate outlines. Correct orphan holes in the source file. Cutting review remains pending.'),
('library','تجميع قطع السيارة','Organize vehicle pieces',
'استخدم تعديل المجموعة لتحديد الشركة والطراز والمقعد والمجموعة الفرعية والكمية. الحقول المحددة وحدها تستبدل القيم السابقة. افتح شجرة السيارة بعد التصفية واضغط المربع بجوار المجموعة لتحديد قطعها.',
'Use Edit group to set make, model, seat, subassembly and quantity. Checked fields replace prior values. Filter the library, expand the tree and check the group to select its pieces.',
'عدد الاسطمبات غير إجمالي القطع المطلوبة. أي مراجعة جديدة تستلزم إعادة فحص روابط الخياطة.',
'Pattern count differs from required copies. Recheck seam links after a new revision.'),
('dimension','حفظ الأبعاد على الرسم','Keep dimensions on the drawing',
'افتح القطعة، واختر تحريك النقاط واضغط منتصف ضلع. افتح الأبعاد، وحدد نوع القياس، واضغط قياس الضلع المحدد. لتغيير مكان الكتابة استخدم الموضع وأدخل إزاحة أفقية ورأسية بوحدة العرض. أخفِ الطبقة لمراجعة الحد وحده.',
'Open a piece. Use Move nodes and click a span. Under Dimensions choose the measurement and click Dimension selected edge. Position takes horizontal and vertical offsets from the midpoint in display units. Toggle the layer for a clean view.',
'الزاوية بين وترين. نصف القطر للقوس الدائري. إذا تغيّر المرجع أعد القياس. الأبعاد ليست أوامر قص.',
'Angles use chords. Radius needs an arc. Replace a stale dimension. Dimensions are excluded from cutting paths.'),
('rules','ضبط أطوال مترابطة','Set related lengths',
'من الأبعاد افتح علاقات الطول. أدخل في كل سطر رقم الضلع ثم المرجع ثم المعامل ثم الإضافة بالمليمتر. المثال 1,0,0,235 يثبت طول الضلع الأول عند ٢٣٥ مم. عاين الخطين القديم والجديد وراجع كل الأضلاع المجاورة قبل التطبيق.',
'Open Length rules in Dimensions. Each row is edge, reference, factor, addition in mm. Enter 1,0,0,235 to set the first edge to 235 mm. Compare both outlines and neighboring edges before applying.',
'ينطبق على أضلاع مستقيمة يتلوها خط. اترك ضلع إغلاق حرًا. التطبيق يدوي، والتراجع متاح.',
'Use straight exterior spans followed by lines. Leave a free closing span. Recompute explicitly and use Undo when needed.'),
('match','علامات تجميع متطابقة','Pair seams and marks',
'حدد قطعتين ثم مطابقة ضلعين. اضغط الضلع الأول لكل سلسلة وأدخل عدد الأضلاع المتتالية. غيّر الاتجاه إن لزم، وحدد الرمز والمسافة والفرق المقصود والفرق المسموح بالمليمتر. اضغط مقارنة ثم حفظ الربط.',
'Select two pieces and Match two edges. Pick a start span and a chain count on each side. Set direction, mark code, travel distance, intended difference and tolerance in mm. Compare before saving.',
'القياس على المحيط الأصلي. لا تتغير القطعة تلقائيًا. تصدير العلامات يرفض اختلافًا خارج السماحية.',
'Lengths follow original outlines. Pieces are never reshaped by matching. Out-of-tolerance marks block mark export.'),
('roll','ترتيب الرول والجلد وحفظ المشروع','Arrange stock and save a study',
'حدد القطع المراجعة ثم تجربة ترتيب. أدخل عرض الرول وعرض التشغيل والطول والهامش والفاصل بالمليمتر. استخدم ترتيب غير المثبت، ثم عدّل المواضع وثبّت القطع وافحص من جديد. سمّ المشروع واحفظ نسخة جديدة. افتحه من مشروعات الترتيب.',
'Select reviewed pieces. Enter roll width, working width, length, margins and spacing in mm. Arrange unlocked copies, edit positions, lock and recheck. Name the study and save a snapshot. Reopen from Saved layouts.',
'للجلد أدخل رؤوس المحيط أولاً وكل عيب في سطر مستقل. يمكن حفظ تجربة ناقصة، لكن تصديرها ممنوع.',
'For hides enter the outer vertices first, then a defect per line. An incomplete study may be saved but cannot be exported.'),
('sheet','ورقة تجميع القطع','Prepare a technical sheet',
'حدد القطع ثم افتح ورقة البيانات. راجع كود القطعة والكمية والاتجاه والمراجعة والبدلات والعلامات. اطبع أو اختر حفظ PDF إن كانت الطباعة مدعومة على النظام.',
'Select pieces and open Technical sheet. Check codes, quantity, grain, revision, allowances and assembly marks. Use Print or Save PDF where the system supports it.',
'الصور مصغّرة للتعريف بالقطع فقط. لا تستخدم هذه الورقة قالبًا للقص.',
'Thumbnails identify pieces. Never cut from this sheet.'),
('export','التصدير والطباعة بالمقاس الحقيقي','Export or print at actual size',
'بعد مراجعة الحدود اختر الطباعة والتصدير. تفعيل البدل الخارجي المغلق ينقل الأصل إلى طبقة الخياطة. علامات المطابقة اختيارية. اطبع PDF على ١٠٠٪ دون ملاءمة وقِس مرجعي ١٠٠ مم. PLT العام للرسم فقط، قلم ١ للحدود وقلم ٢ للأدلة.',
'Review outlines before export. A confirmed outer allowance becomes CUT and the original becomes STITCH. Matching marks are optional. Print PDF at 100% without fitting and measure both 100 mm rulers. Generic PLT uses pen 1 for outlines and pen 2 for guides.',
'تحقق من وحدات الراسم وحدود الحركة قبل أي تجربة. لا يوجد اعتماد لماكينة بعينها.',
'Verify plotter units and travel limits independently. No machine is qualified.'),
('settings','النسخ الاحتياطي والرجوع','Back up before changes',
'نزّل نسخة المكتبة من الإعدادات واحفظها خارج مجلد التثبيت. تشمل مشروعات الترتيب المحفوظة في قاعدة البيانات. أغلق التطبيق واختبر الاسترجاع في حساب مستقل. قارن الصور والمقاسات والمراجعات والروابط قبل استخدام المكتبة.',
'Download a library backup from Settings outside the installation folder. It includes named SQLite studies. Close the application and test Restore Library in a separate account. Compare photos, dimensions, revisions and links.',
'احفظ الأعمال المفتوحة أولًا. لا تعتمد على ذاكرة المتصفح لاستعادة التعديلات المؤقتة أو تفضيلات الجهاز.',
'Save open work first. Temporary browser state and device preferences are outside the library archive.')]
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium')
    for lang in ('ar','en'):
        a=lang=='ar'
        chunks=[]
        for i,(name,ar,en,ta,te,na,ne) in enumerate(pages,1):
            pic=f'images/{lang}-{name}.png'
            assert (folder/pic).exists()
            chunks.append(f'''<section><header>FARAHAT PATTERN DIGITIZER &nbsp; / &nbsp; 61ec822 <b>{i:02} / 09</b></header>
<h1>{ar if a else en}</h1><img src="{pic}" alt="{ar if a else en}"><p>{ta if a else te}</p><aside>{na if a else ne}</aside></section>''')
        doc=f'''<!doctype html><html lang="{lang}" dir="{'rtl' if a else 'ltr'}"><meta charset="utf-8"><title>Farahat · {lang}</title>
<style>@font-face{{font-family:Cairo;src:url('../../web/Cairo.ttf')}}@page{{size:A4;margin:14mm}}
body{{font:15px/1.85 Cairo,Arial,sans-serif;color:#192d32;max-width:850px;margin:auto}}
section{{break-after:page;margin-bottom:30px}}header{{direction:ltr;color:#08746d;letter-spacing:1.2px;border-bottom:2px solid;padding:10px 0}}b{{float:right}}
h1{{font-size:25px;margin:16px 0}}img{{width:100%;display:block}}p{{font-size:16px}}aside{{border-inline-start:4px solid #128578;padding:12px;background:#edf6f5}}
</style>{''.join(chunks)}</html>'''
        path=folder/f'guide-{lang}.html'
        path.write_text(doc)
        page=browser.new_page()
        for source in ['../../web/Cairo.ttf',*[f'images/{lang}-{entry[0]}.png' for entry in pages]]:
            mime='font/ttf' if source.endswith('ttf') else 'image/png'
            doc=doc.replace(source,f'data:{mime};base64,'+base64.b64encode((folder/source).read_bytes()).decode())
        page.set_content(doc)
        page.evaluate('document.fonts.ready')
        assert page.evaluate('Array.from(document.images).every(i=>i.naturalWidth===1440)')
        page.pdf(path=path.with_suffix('.pdf'),prefer_css_page_size=True,print_background=True)
    browser.close()
