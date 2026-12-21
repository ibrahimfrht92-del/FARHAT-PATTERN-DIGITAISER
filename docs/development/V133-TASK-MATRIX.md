# V1.3.3 · سجل المهام
## A5 · Blocked
Synthetic colour and assisted UI passed after reproducing frame error. Original photo files unavailable for real acceptance.
Files: app.py,candidates.py,tests/audit/colour133.py,web/main.js
Commit 6172fc0
## A6 · In Progress
Point undo and redo before closure via buttons and keyboard. history133, editor_d and editor_e passed. Initial saved outline removal still pending.
Files: tests/audit/history133.py,web/cad.js,web/editor.js
Commit 6e096a5
## A7 · In Progress
Signed mitre offsets, limit 5, separate preview dialog. units_a1 and test_allowance133 passed. Check dialog and extreme corner clipping manually.
Files: geometry.py,tests/test_allowance133.py,web/editor.js
Commit 39040b2
## B1 · In Progress
Header menus and navigation, direct new drawing. Chromium history133 passed. Full navigation review pending.
Files: web/index.html,web/main.js,web/style.css,web/workspace.js
Commit c80049b
## B2 · In Progress
Parked tabs with isolated pending points/history, local zero and step. history133, viewport_v131 and integrity_a4 passed in Chromium. Side by side and native wheel checks pending.
Files: tests/audit/history133.py,web/editor.js,web/main.js,web/precision.js,web/style.css,web/viewport.js,web/workspace.js
Commit c401484
## B3 · In Progress
Resizable grouped tool names, layers, photo visibility and opacity, snaps moved. history133 passed. Construction regrouping incomplete.
Files: web/cad.js,web/editor.js,web/style.css,web/workspace.js
Commit 3c67c30
## B4 · In Progress
Local OFL fonts, terms and settings. workspace133 passed two sizes and languages. Adjusted narrow layout after editor_bc failure. Further settings grouping pending.
Files: tests/audit/calibration_v131.py,tests/audit/editor_bc.py,tests/audit/editor_d.py,tests/audit/editor_e.py,tests/audit/workspace133.py,web/Cairo-OFL.txt,web/Cairo.ttf,web/Inter-OFL.txt,web/Inter.ttf,web/Roboto-OFL.txt,web/Roboto.ttf,web/Tajawal-OFL.txt,web/Tajawal.ttf,web/editor.js,web/help.js,web/main.js,web/style.css,web/upholstery.js,web/workspace.js
Commit b215ffb
## B5 · In Progress
Extended shortcut registry and Ctrl commands. history133 Ctrl+N and editor_v131 passed. Legacy tool keys retained. Native interception pending.
Files: tests/audit/history133.py,web/shortcuts.js,web/workspace.js
Commit 97659ee
## B6 · In Progress
Scratch autosnapshot and opt-in recovery, review approval, generated-file dialog. recover133 and integrity_a4 passed. Image drafts and OS folder access pending.
Files: tests/audit/recover133.py,web/cad.js,web/editor.js,web/main.js,web/workspace.js
Commit efc40bc
## B7 · Blocked
No Farhat-Carbon.mp4 in workspace. Existing identity retained. Await original file.
Files: 
Commit 717b502
## B8 · In Progress
Chromium EN/AR screenshots, second drawing comparison, step alignment and approval checks. 47 baseline tests passed. Wheel p50 12.4 to 17 ms. Native platform tests pending.
Files: evidence/v133-workspace/allowance.png,evidence/v133-workspace/ar-1366.png,evidence/v133-workspace/ar-1920.png,evidence/v133-workspace/assisted_a3.log,evidence/v133-workspace/browser.log,evidence/v133-workspace/calibration_v131.log,evidence/v133-workspace/colour133.log,evidence/v133-workspace/dimensions_a2.log,evidence/v133-workspace/edge.log,evidence/v133-workspace/editor_bc.log,evidence/v133-workspace/editor_d.log,evidence/v133-workspace/editor_e.log,evidence/v133-workspace/editor_f.log,evidence/v133-workspace/editor_v131.log,evidence/v133-workspace/en-1366.png,evidence/v133-workspace/en-1920.png,evidence/v133-workspace/extraction.log,evidence/v133-workspace/grid_v131.log,evidence/v133-workspace/history133.log,evidence/v133-workspace/integrity_a4.log,evidence/v133-workspace/mitre.log,evidence/v133-workspace/perf.log,evidence/v133-workspace/recover133.log,evidence/v133-workspace/seam133.log,evidence/v133-workspace/units_a1.log,evidence/v133-workspace/unittest.log,evidence/v133-workspace/viewport_v131.log,evidence/v133-workspace/workspace133.log,evidence/v133-workspace/zoom132.log,evidence/v133-workspace/zoom133.log,tests/audit/editor_f.py,tests/audit/history133.py,tests/audit/perf133.py,tests/audit/seam133.py,tests/browser.py,web/cad.js,web/editor.js,web/style.css,web/viewport.js,web/workspace.js
Commit a8d4d55

## نقطة الاستكمال بعد اختبارات الدمج

المرجع 6cd7967. الفرع تجريبي ولا يصلح للاعتماد الميداني. حالة كل صف أعلاه تشمل الأجزاء المتبقية التالية.

|مهمة|الدليل والتالي|
|---|---|
|A5|colour133 وassisted_a3. الاستيراد الرمادي رفض خلفية متدرجة اصطناعية بسبب ملامسة الإطار، ثم نجح البديل اللوني. لا دليل على أن هذا سبب فشل صور الورشة. استورد الملفات الأصلية محليًا قبل أي قبول، وافحص القناع والفرشاة والمنطقة والنتائج الجزئية.|
|A6|history133 وeditor_bc/d/e. اختبر إلغاء أول قطعة بعد الحفظ واستقلال تاريخ التعديلات المحفوظة بين التبويبات.|
|A7|mitre وunits_a1 وseam133 وedge. اختُبرت المعاينة والاعتماد. تحقق لاحقًا من الأطراف المقتطعة بسبب حد الوصلة ومنحنيات الإزاحة الممثلة بمضلعات. لم يتغير تعيين طبقات القص في التصدير.|
|B1|workspace133. افحص التنقل المتكرر وقوائم الشاشات الفرعية.|
|B2|history133 تحقق من التدريج والصفر على المحورين والتبديل والمقارنة للقراءة فقط. راجع فتح أكثر من قطعة من المكتبة وحالة كل مستند.|
|B3|editor_bc وworkspace133. تحقق من شفافية المرجع المؤقت وإعادة توزيع الأدوات الإنشائية.|
|B4|ملفات TTF وأذونات OFL من google/fonts تحت ofl/cairo وtajawal وinter وroboto. بقي تبويب الإعدادات والشرح الكامل.|
|B5|editor_v131 وhistory133. بقي توحيد الاختصارات القديمة وإظهارها في كل القوائم والتحقق على سطح المكتب.|
|B6|recover133 وseam133 وbrowser وeditor_f. الاسترجاع يخص نقاط رسم حر أولي باستخدام تخزين المتصفح وليس صورة المرجع أو كل التعديلات المؤقتة. لا يوجد فتح مجلد الحفظ أو تأكيد كتابة المتصفح للملف. راجع الحفظ الشامل.|
|B7|الملف الأصلي مطلوب. لم تُنشأ هوية بديلة.|
|B8|أعد اختبار بطء التكبير وقس ذاكرة المستندات وإغلاقها وزمن حفظ التعديلات على جهاز الورشة. لا يوجد اختبار تثبيت أو ترقية أو تشغيل أصلي على Mint أو Windows.|

### أدلة القياس

مجلد evidence/v133-workspace يحوي سجلات الاختبارات النهائية ولقطات Chromium على بيانات اختبار فقط. ملفات ar وen حسب عرض الشاشة لرسم مضلع، وallowance لمعاينة البدل. لا توجد صور عملاء. اختبارات Python الأساسية 47 ناجحة، واختبار إضافي للبدل. شغّل اختبارات المتصفح بواسطة Python المزود بـ Playwright مع مسار Python الخاص بالبرنامج كأول وسيط. عيّن SCREEN_DIR إلى مجلد أدلة موجود. شغّل extraction_a3.py after بمفسر المشروع مع PYTHONPATH لجذر المشروع ومجلد إخراج evidence/a3 معزول.

تم تصحيح عرض المحرر بعد فشل اختبار 1024، وتحديث تفاعل اختبار تنزيل DXF لإغلاق نافذة الملف، وانتظار إغلاق المعاينة قبل قراءة البدل وإعادة الاختبارات المتأثرة. تشغيل extraction_a3 بمفسر المتصفح فشل لغياب OpenCV، ونجح بمفسر المشروع. لم تعد اختبارات Python بعد التعديلات الأخيرة في الواجهة فقط.

قياس منفرد على Linux بحد ذاكرة 8 GiB وبالتزامن مع اختبارات أخرى. ترتيب perf.log لكل دقة هو النسخة الأساسية ثم الفرع. الزمن من رفع JPEG تجريبي إلى نتيجة المعالجة بخمس قطع، والذاكرة ذروة عملية الخادم فقط. القياس لا يمثل بدء نافذة سطح المكتب أو دقة الحدود ولا يكفي لإثبات تسريع.

|حالة|V1.3.2|فرع V1.3.3|
|---|---|---|
|12MP|2.399 s / 250.3 MiB|2.118 s / 249.9 MiB|
|48MP|5.805 s / 566.7 MiB|4.566 s / 566.4 MiB|
|ذاكرة الخادم بعد التحميل|82.3–82.4 MiB|82.2–82.3 MiB|
|عجلة وتخطيط 1000 مقطع، وسيط / مئين 95|12.4 / 14.9 ms|17.0 / 20.6 ms|

## A5 · In Progress · private JPG follow-up

app.py, candidates.py, web/main.js, web/editor.js, tests/audit/warm133.py.
Before: Chromium default import rejected both real JPEGs (1278×3559, 673×4000) with Outline touches frame. Any thresholded pixel at the rim was sufficient. The metal background and reflections also passed the paper threshold.
After: one exterior draft per file by automatic import, one outline each in ROI preview and separately after two sample strokes. The first image has 254 unresolved regions and the second 209 including ink, possible holes and other marks. No independent boundary or scale reference. No proof of cut accuracy. No customer files in Git.
The bounded fallback tests the Lab yellow channel with a 5-pixel median window for low chroma paper. Components below 1% of the largest (10% at the frame) and interior candidates remain unresolved, with their locations recorded. Selected contours touching frame still fail. Inspect all narrow features, holes, extra pieces and reflective edges manually. Synthetic warm133 passed including clipped regions. Still need owner comparison and manual review of marks. Brush and ROI checked in preview only.
Commit a7724f4. Visual limitation: ink lines meeting the ends of the second strip appear as deep inward paths in the brush overlay. Do not approve these automatically. Compare the bend of the first piece and both ends of the second against the physical originals.

## B7 · In Progress · owner animation supplied
web/farhat.webm (silent 192 square VP9 derivative), web/farhat.png (frame at 4 seconds), web/index.html, web/main.js, web/workspace.js, packaging/icon.png and icon.ico. tests/audit/brand133.py verified playback, mute, loop setting and persisted pause in Chromium. Native playback, transition between loops and resource use while hidden still need verification. No original MP4 or workshop photos published.
Commit e691e7c

## Follow-up A5 · In Progress
app.py, candidates.py, tests/audit/ink_ui133.py. A mixed test at 480×650 first exposed a missed branch: successful brightness segmentation traced a dark pen line down to y=269.47 rather than y=80. The warm paper screen now runs on successful automatic brightness masks too. UI readback at y=80, slot depth 124.897 (reference 125), punch diameter 45.177 (reference 44), all in pixels. Export rejected for unscaled draft. The ±4 px synthetic slot/punch check is a feature-presence test only, not a metric accuracy gate.
Real originals retested locally: each generated one draft, one ROI preview and one brush preview. First mask two largest convexity depths unchanged (249.93, 125.55 px); second 549.59/471 to 23.19/19.16 px. This checks removal of two long pen incursions, not physical accuracy. Review boxes group 288 and 224 raw candidates into 82 and 45 groups in the editor. Some dark openings can resemble ink. All ambiguous proposals need visual review. The original and overlays remain private.

## V1.3.3 test build · e55db5a · supersedes the prior checkpoints

|Task|Status|Evidence and continuation|
|---|---|---|
|A5|In Progress|4f9ba87, 6cba48e. Real images and ink_ui133 as above. Dark slots, printed lines and weak colour separation still require inspection. A region box is a review aid, not an independent measurement.|
|A6|In Progress|b9cb7ba, tests/audit/tabs133.py. Undo and redo of seam on the saved A document did not affect saved B. Undo of the initial save into an empty document remains open.|
|A7|In Progress|Signed offset dialog, mitred exterior and preview tested. Verify extreme corners and native curve offset fidelity before production use.|
|B1|In Progress|Editor over original and navigation exercised in real imports. Audit all forward/back histories before release.|
|B2|In Progress|b9cb7ba. Library tab history and view-only comparison verified. Native XFCE wheel and guide alignment need owner verification.|
|B3|In Progress|8872317. New zero-opacity test preserves editable spans. Full construction tool regrouping remains.|
|B4|In Progress|b9cb7ba. Advanced extraction folded, shortcuts in settings, local OFL fonts. Review remaining Arabic tool terms and categories.|
|B5|In Progress|Keyboard manager remains configurable. Legacy tool bindings retained. Check reserved OS/browser command interception natively.|
|B6|In Progress|ed89e5b. Manual image scratch points restored after reload using a new job and original SHA-256. Unscaled status retained. Storage scoped to browser origin; this does not protect unsaved work during browser profile deletion or a port change. Generated file dialog cannot confirm the user's final path or open its folder.|
|B7|In Progress|e691e7c. Browser test passed muted playback, loop flag, persistent pause. Measure hidden window resource usage on native targets.|
|B8|In Progress|7304cc9. See evidence/v133-acceptance. Native hardware measurements and the previous wheel regression remain open.|

### Performance evidence
Comparative Chromium synthetic single runs, milliseconds including input and readback. Rectangle 252 to 392, node 160 to 161, curve handle 161 to 192, pan 234 to 216. Four additional tabs including drawing took 1062 ms. No general speedup is claimed. Older V1.3.2 had no tab comparison. The first tab memory test retained elements through automation handles. A Chromium heap snapshot implicated the locator for cad-visible. Replacing that wait with an awaited save in tests/audit/tab_memory133.py left 1358 DOM nodes and 162 JS listeners after each of three close cycles, compared with 1357 and 162 before. Heap 2.517 to 2.871 MiB; no claim of complete memory release. The 12/48 MP runs above predate the final ink screen.
Local unpacked DEB smoke and recovery logs apply to intermediate 4f9ba87 only. Original private photos and screenshots are excluded from the repository, source and Actions artifacts.

## Packaging and acceptance · test artifacts only

- Passed: Windows x64 and Linux DEB CI build, clean install, V1.3.2 upgrade, data preservation, uninstall. Runtime e55db5a79f8083570b4d3c3c693fc6893834971c. GitHub run 50701594613 passed 47 baseline tests per runner but failed overall during colour133 when its async wait returned while the job was tracing.
- Run 50702191029 with test-only correction ceff7b1 passed colour133 through editor_d and failed waiting for editor_e snap marker. Local replay passed. Run 50702501087 at 2a048aa waited for persisted construction geometry and font layout and used stepped pointer input. Passed editor_e through grid_v131 including visual snap and numeric assertions. Both resumes compared runtime sources to the original build. This is a staged acceptance record, not a single all-green original run.
- Final CI downloaded both original native artifacts, checked SHA256SUMS and assembled test artifact 17397226742 with four files and matching checksums. Direct artifact storage access returned Forbidden in the development shell. Local source archive SHA-256 matched CI. See evidence/v133-acceptance. No GitHub Release, tag or stable branch change. No native Mint XFCE or Windows 10 hardware test.
- Final local single-run server test: 12 MP 1.378 s, 250.0 MiB peak; 48 MP 3.718 s, 566.4 MiB peak. Synthetic JPEGs, five pieces each. No claim of improved speed or physical accuracy. Owner action: inspect outline comparisons, test native input and rollback on copies using V133-TEST-INSTALL-AR.md. Do not cut from an unverified draft.

## متابعة F01 بعد 5ca8da8
- A5 إعادة تشغيل محلية خاصة لصورتين من الورشة. أعطت كل منهما قطعة واحدة تلقائيًا ومضلعًا واحدًا في معاينتي المنطقة والفرشاة. لا مقارنة مرجعية مستقلة. لم تُرفع الصور ولا اللقطات الخاصة. بقي 288 و224 موضعًا غير محسوم في 82 و45 مجموعة. لا قبول تلقائي.
- A6 عند 7d40572 نجح الرجوع عن أول رسم حر والإعادة مع نسخة واحدة في المكتبة ونجح tabs133. لا تنطبق هذه الوظيفة على أول استيراد صورة.
- A7 نجحت معاينة البدل في seam133 وفحص الحالات التحليلية في layout_clearance. لا اعتماد لزوايا شديدة الحدة أو أقواس حقيقية خارج الحالات المدروسة.
- B1–B5 جُمعت أوامر الرسم والتحويل، ونجحت واجهة Chromium في اختبارات الشاشات وRTL وتعديل الأشكال. لا اعتماد لاختصارات النظام الأصلية أو جميع مسارات التنقل. احتُفظ باختصارات الأدوات القديمة للتوافق.
- B6–B8 نجح استرجاع المسودة والربط وصورة المصدر واختبار ذاكرة التبويبات وتشغيل الشعار وإيقافه في Chromium. عند آخر إغلاق انخفض عدد عقد DOM من 5919 إلى 1363، والكومة البرمجية المقاسة من 2.883 إلى 2.878 MiB. هذه ليست ذاكرة النظام ولا تثبت خلو التطبيق من تسرب الذاكرة. لا اختبار جديد على عتاد الورشة أو لتوقف استهلاك الموارد في نافذة سطح مكتب مخفية.
