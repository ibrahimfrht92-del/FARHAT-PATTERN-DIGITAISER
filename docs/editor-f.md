# Phase F · Library, editor help and rendering

## الاستخدام

1. افتح الباترون، ثم **فحص الجودة**. أدخل الشركة والطراز والسنة والمقعد والمكوّن، واكتب كود الباترون ورقم القطعة ومراجعة الورشة. رقم نسخة الحفظ الذي يبدأ بـ v يظل رقمًا منفصلًا تديره قاعدة البيانات. اضغط **حفظ المراجعة**.
2. في **مكتبة الباترونات**، اكتب أكثر من كلمة للبحث، أو اجمع فلاتر الشركة والطراز والسنة والمقعد والمكوّن والمراجعة. علامة «تكرار محتمل» تحتاج مراجعتك. الباترونات المشتبه بتكرارها تظل مستقلة.
3. حدّد الباترونات المطلوبة من أكثر من صفحة أو فلتر، ثم افتح **مركز التصدير**. يظهر العدد الإجمالي للمحددات حتى لو اختفت من النتائج المعروضة. الحد الأقصى ٥٠ باترونًا للدفعة. يطبّق التصدير شروط المراجعة على كل باترون.
4. افتح **دليل المحرر** لعرض طريقة استخدام أدوات الرسم والتعديل باللغتين. أثناء الرسم افتح **مساعدة الأداة النشطة** بجوار مساحة الرسم. استخدم **افتح مساحة التدريب** للتجربة على مستطيل ١٨٠ × ١٢٠ مم. التعديلات مؤقتة، ويمكن مسحها بزر **إعادة الضبط**.

## Data and interaction behavior

- Pattern code, piece number and workshop revision are optional metadata in the existing SQLite revision documents. A blank existing field can be cleared. Metadata-only edits preserve geometry and keep existing physical evidence. Duplicate hints match code and piece in the same vehicle, or name and rounded dimensions within the same vehicle and component placement. These hints do not establish geometric equality. Archived records are excluded from matching.
- The catalog builds one normalized client-side index per library visit. It renders at most 36 SVG thumbnails per page and maintains a selection of up to 50 IDs across page and filter changes until reload or clear. Large libraries still fetch the complete set of summaries from local SQLite.
- The toolbar and contextual help use the same command keys. The practice rectangle uses the real editor and geometry validation through an isolated stateless API call. It has no library ID, physical review or export. Undo and redo operate on the temporary document.
- Wheel zoom updates the viewBox, handle scale and transient preview while preserving the current scene nodes. Hit-test strokes remain screen sized. The OS-specific desktop WebViews still need validation.

## Evidence and remaining gates

- [Browser acceptance](../evidence/v130-f/editor-ui.log) covers metadata, combined filters, duplicate hints, persistent selection, batch DXF and review rejection, practice geometry and undo/redo, byte-identical SQLite after practice, zoom handle scaling, and Arabic RTL. [Arabic practice screenshot](../evidence/v130-f/practice-ar.png)
- [43 Python regression tests](../evidence/v130-f/python.log) · [Release data restore](../evidence/v130-f/storage.log) · [Synthetic engineering results](../evidence/v130-f/accuracy.jsonl)
- [Phase E baseline benchmark](../evidence/v130-f/before.json) · [Phase F benchmark](../evidence/v130-f/after.json). The harness supplies 600 synthetic library summaries and a separate 1,000-span editor fixture. It measures filter or wheel dispatch plus forced layout in headless Chromium at 1366 × 768. Run each checkout with `python3 tests/audit/phase_f_benchmark.py PATH_TO_CHECKOUT ABSOLUTE_PATH_TO_PINNED_PYTHON`. It does not measure SQLite throughput, peak RSS, compositor frames or target workshop hardware. The results describe this Cloud Linux run.

Calibration and the 1 mm synthetic target are unchanged. Native Windows and Mint XFCE verification, the full illustrated evidence catalog and physical validation remain pending.
