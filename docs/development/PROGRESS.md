# A1 — الرسم الحر ووحدات القياس

الفرع `feature/v1.3.2-foundation` من `7ef0ae6`. دفعتا التنفيذ `3bc9317` و`51d7140`.

- من المكتبة افتح «رسم حر»، ثم أغلق أول شكل لإتاحة تعديلات القطعة. المرجع البصري اختياري ومؤقت. التخزين بالملليمتر والعرض الافتراضي سم، مع حفظ الاختيار محليًا. مسودات الصور غير المعايرة تبقى بالبكسل.
- الملفات في web هي library.js وcad.js وeditor.js وmain.js وviewport.js وprecision.js وnative.js وupholstery.js. تشمل المدخلات والمساطر والشبكة والقياسات والشقوق والبدلات.
- اختبارات tests/audit المعدلة هي editor_bc.py وeditor_d.py وviewport_v131.py لاختيار مم في سيناريوهات المليمتر، وcalibration_v131.py لانتظار تحميل عنصر الصورة بعد فشل التوقيت. أضيف units_a1.py.
- نجحت 47 من 47 في Python بعد إعادة التشغيل مع TMPDIR=/dev/shm. فشل رفع الهاتف أولًا بسبب انخفاض مساحة القرص عن الحد المطلوب.
- نجحت جولات Chromium للأدوات editor_bc وeditor_d وeditor_e وeditor_f وeditor_v131 وviewport_v131 وcalibration_v131 وunits_a1. شملت التراجع والحفظ والمكتبة والاستخراج والمسودات. أُعيد اختبار A1 بعد إضافة عمق الشق والمرجع المؤقت.
- مستطيل 125 × 50 سم احتفظ بمساراته بعد تسعة تبديلات وإعادة الفتح. بدل 5 مم و0.5 سم أعطى 1260 × 510 مم، و0.5 و0.75 إنش أعطيا 1275.4 × 525.4 و1288.1 × 538.1 مم. نجح شق V بعرض 10 وعمق 20 مم.
- لم يُختبر التشغيل الأصلي على Mint XFCE أو Windows 10 أو القص الفعلي. لا ترحيل لبيانات المكتبة. نقطة الاستكمال هي مراجعة المالك قبل أي مهمة تالية.

## A2 — تحديد مقاسات الاسطمبة مع حفظ الرسم

الفرع `feature/v1.3.2-foundation`. دفعتا التنفيذ `8c6482b` و`2add5d7`.

- في المحرر يمكن إدخال المقاسات قبل رسم حدود الصورة ومراجعتها بعد الإغلاق أو إدخالها لاحقًا. المعاينة من حدود القطعة، وتغيير النسب يحتاج موافقة صريحة. يُحفظ التحويل في مراجعة بنفس معرّف القطعة، وتُستعاد النسخة السابقة من سجل النسخ. تُلغى الاعتمادات المتأثرة.
- الملفات المعدلة هي app.py وlibrary.py وdimensions.py، وفي web ملفات cad.js وcalibrate-image.js وeditor.js وmain.js وshortcuts.js، وفي tests/audit ملفا calibration_v131.py وdimensions_a2.py.
- نجح 47/47 في Python خلال 45.662 ثانية. نجحت اختبارات Chromium التالية باستخدام TMPDIR=/dev/shm وبيانات منفصلة لكل تشغيل.
  - dimensions_a2 اختبر التحديد المسبق والإلغاء وتحريك نقطة ومنحنى وفتحة وتغيير الوحدات والبدل والحفظ وإعادة الفتح وتغيير النسب بموافقة صريحة إلى 300 × 170 مم ثم استرجاع الأصل وتحويل منظور مائل بنفس المعرّف. رفض المحرك نقاط اختبار خارج مجال العمل في المحاولة الأولى، ثم نجح بعد تصحيح مواضع مراجع الاختبار.
  - units_a1 للرسم المستقل وcalibration_v131 للاستخراج والصور ومسودات البكسل وgrid_v131 للشبكة. اختبارات ArUco ضمن مجموعة Python.
  - جولة واجهة إضافية لقطعة مستخرجة تلقائيًا بمقاس 10 × 7 إنش تحققت من طول 254 مم ومنع DXF قبل المراجعة.
- الحدود الحالية تشمل اتجاهين أفقي ورأسي. المقاسات اليدوية لا تصحح العدسة أو المنظور. التحويل المتقدم لمسودة الصورة يستخدم نقاط القياس الأصلية، وقد يحوّل المنحنيات إلى أضلاع بسماحية تقريب 0.02 مم. يرفض ضبط الأبعاد عند تجاوز فرق الامتداد 0.05 مم. هذه حدود حسابية فقط. لا توجد صور ورشة أصلية متاحة، والاختبارات اصطناعية. لم يُختبر التشغيل الأصلي على Windows 10 أو Mint XFCE.
- نقطة الاستكمال هي مراجعة صاحب المشروع. التوقف عند A2.

## A3 — استخراج الاسطمبات

الفرع `feature/v1.3.2-foundation`، خط الأساس `b78de01`، التنفيذ `6feef01` و`6ac4a66`.

- التشخيص الاصطناعي أعاد إنتاج رفض التباين المنخفض قبل التقسيم ورفض الظلال، وتداخل الشبكة مع عتبة 145، ورفض فاصل بكسل واحد. تعذّر تشخيص صور المالك تحديدًا لغياب الأصل.
- في app.py وgeometry.py وcandidates.py وweb/main.js أصبح الاختيار التلقائي يفحص العلامات ويفصل الصور العادية دون إسناد مقياس. يُقدّر حد فصل الورق من توزيع الإضاءة والحواف، ويُستخدم كامل وضوح الصورة لتحديد الحدود. يمكن تحديد منطقة وضبط العتبة وتصحيح القناع بالفرشاة ومعاينة النتيجة ثم استخراج نسخ جديدة. تظل النقاط الملتبسة للمراجعة. تحديد المقاسات متاح عبر A2.
- [المقارنات والقياسات](../../evidence/a3/README.md) من tests/audit/extraction_a3.py. نجحت حالتان كاملتان قبل التعديل وسبع بعده بأقصى انحراف 0.595 بكسل عن مرجع اصطناعي مستقل. فشل فصل الشبكة المساوية للورق في السطوع، ورُفضت القطعة المقطوعة كما هو مطلوب. في الضوضاء ظهرت تسع فتحات زائفة في تجربة وسيطة، ثم ظهرت 12 علامة ملتبسة للمراجعة وفتحة حقيقية واحدة. التباين الشديد الضعف والظلال الحادة والطباعة الملتصقة بالورق قد تتطلب تصحيحًا أو إعادة تصوير.
- زمن حالة الخلفية الداكنة 401.1 ثم 423.1 مللي ثانية والقطعتين 313.5 ثم 361.8. أعلى ذاكرة للعملية 77776 ثم 77892 KiB. المقارنة لجولة واحدة على صور 1080 × 720. لم تتوفر صور ورشة أصلية ولا اعتماد ميداني.
- نجح 47/47 في Python خلال 45.586 ثانية. نجحت اختبارات واجهة Chromium وهي assisted_a3 وunits_a1 وdimensions_a2 وcalibration_v131 وgrid_v131 وeditor_f. تأكد اختبار tests/audit/assisted_a3.py من المعاينة دون حفظ، وإنشاء نسخة عند التطبيق وحظر تصدير DXF مجهول المقاس. شملت الاختبارات الرسم والبدلات وطرق الضبط والمكتبة. أعيد فحص الضوضاء والشبكة والقطع المتعددة بعد التعديل الأخير.
- التوقف عند A3 للمراجعة. الخطوة المتبقية للقبول الواقعي هي اختبار الصور الأصلية للورشة عند توفرها.

## A4 — سلامة الرسم والمراجعة داخل المحرر

الفرع `feature/v1.3.2-foundation`. دفعتا التنفيذ `af39725` و`71995a2`.

- الإغلاق يلتقط أول رأس بعد ثلاث نقاط ضمن 10 وحدات شاشة CSS باستخدام تحويل SVG. تتغير علامة البداية ويظهر ضلع الإغلاق. يرجع المحرر إلى التحديد بعد الإغلاق بالمؤشر. يبقى الإنهاء بالزر متاحًا.
- التنقل يحتفظ بالمحرر داخل الجلسة ويحذّر قبل استبدال الرسم المعلّق. تعرض مراجعة الاسطمبة نتيجة محرك الهندسة وشروط التصدير نفسها وتتيح الرجوع للتعديل أو فتح تفاصيل الاعتماد. يُعرض موضع التقاطع عندما يتوفر.
- الملفات البرمجية هي app.py وgeometry.py وملفات web التالية: cad.js وprecision.js وeditor.js وmain.js وcalibrate-image.js وhelp.js. اختبارات الواجهة المعدّلة هي tests/browser.py وملفات tests/audit التالية: editor_bc.py وeditor_d.py وeditor_e.py وintegrity_a4.py.
- نجح 47/47 في Python خلال 45.320 ثانية. نجحت جولات Chromium لمجموعات integrity_a4 وeditor_bc وeditor_d وeditor_e وeditor_f وeditor_v131 وviewport_v131 وunits_a1 وdimensions_a2 وassisted_a3 وcalibration_v131 وgrid_v131 وrun_browser. فشل اختبار فتحة صغيرة في الجولة الأولى بسبب التقاط مبكر، ونجح بعد اشتراط ثلاث نقاط للإغلاق.
- اختُبرت نقرة تبعد 8 عن البداية ومؤشر يبعد 14 عند العرض الأولي وبعد أربع خطوات تكبير وثلاث تصغير. تطابقت الرؤوس بعد الحفظ دون رأس مكرر. اختُبر رفض التقاطع وتمييزه والعودة للرسم المفتوح ومراجعة صورة مجهولة المقياس وحظر DXF. شملت الجولات إعادة الفتح والتراجع والإعادة.
- الحالة غير المكتملة محفوظة في ذاكرة الجلسة فقط. لا استرداد تلقائي لها بعد إغلاق التطبيق. الاختبارات عبر Chromium على Linux، دون اختبار أصلي على Mint XFCE أو Windows 10 أو تحقق ميداني.
- التوقف عند A4 وانتظار مراجعة المالك قبل تجهيز V1.3.2.

## V1.3.2 — قبول ونشر الإصدار التجريبي

- بُنيت الحزم من `c49567016ff328d1cfaec60220b2575257e35526` على `feature/v1.3.2-foundation`. يشير الوسم `v1.3.2` إلى نفس المصدر. أُضيف اختبار الترقية من V1.3.1 إلى نظام البناء الحالي.
- نجحت 47/47 في Linux. نجحت 45 على Windows Server 2022 وتُخطي اختبارا PDF لأن Poppler غير متاح على المشغّل. نجحت 13 مجموعة Chromium تشمل A1–A4 واختبارات الانحدار. [سجل البناء والقبول](https://github.com/ibrahimfrht92-del/FARHAT-PATTERN-DIGITAISER/actions/runs/50567335169)
- نجح التثبيت النظيف والترقية من V1.3.1 في Debian دون شبكة وعلى Windows Server 2022 عبر الاتصال المحلي. بقيت المكتبة والإعدادات والصور الأصلية. نجح اختبار مستقل لاستعادة نسخة V1.3.1 ورفض نسخة تالفة. حزمة الأدلة تتضمن التقرير العربي والسجلات وخمس لقطات واجهة ومقارنات الاستخراج.
- أُعيد تنزيل الملفات الخمسة من روابط الإصدار بعد النشر. تطابقت بصمات الحزم الأربع مع SHA-256 المنشور وطابق ملف البصمات النسخة المولّدة. ظل V1.2.0 أحدث إصدار مستقر. [الإصدار التجريبي](https://github.com/ibrahimfrht92-del/FARHAT-PATTERN-DIGITAISER/releases/tag/v1.3.2) · [سجل تحقق النشر](https://github.com/ibrahimfrht92-del/FARHAT-PATTERN-DIGITAISER/actions/runs/50567833473)
- اختبار الورشة والدقة الفعلية بالمليمتر والقبول على Windows 10 وLinux Mint XFCE معلق. تظل الصور ضعيفة التباين بحاجة للتصحيح أو إعادة التصوير حسب الحالة. الرسم غير المحفوظ يبقى في الجلسة فقط. التوقف عند V1.3.2 انتظارًا لاختبار المالك.
- V1.3.3 A5 · Blocked — Synthetic colour and assisted UI passed after reproducing frame error. Original photo files unavailable for real acceptance.
- V1.3.3 A6 · In Progress — Point undo and redo before closure via buttons and keyboard. history133, editor_d and editor_e passed. Initial saved outline removal still pending.
- V1.3.3 A7 · In Progress — Signed mitre offsets, limit 5, separate preview dialog. units_a1 and test_allowance133 passed. Check dialog and extreme corner clipping manually.
- V1.3.3 B1 · In Progress — Header menus and navigation, direct new drawing. Chromium history133 passed. Full navigation review pending.
- V1.3.3 B2 · In Progress — Parked tabs with isolated pending points/history, local zero and step. history133, viewport_v131 and integrity_a4 passed in Chromium. Side by side and native wheel checks pending.
- V1.3.3 B3 · In Progress — Resizable grouped tool names, layers, photo visibility and opacity, snaps moved. history133 passed. Construction regrouping incomplete.
- V1.3.3 B4 · In Progress — Local OFL fonts, terms and settings. workspace133 passed two sizes and languages. Adjusted narrow layout after editor_bc failure. Further settings grouping pending.
- V1.3.3 B5 · In Progress — Extended shortcut registry and Ctrl commands. history133 Ctrl+N and editor_v131 passed. Legacy tool keys retained. Native interception pending.
- V1.3.3 B6 · In Progress — Scratch autosnapshot and opt-in recovery, review approval, generated-file dialog. recover133 and integrity_a4 passed. Image drafts and OS folder access pending.
- V1.3.3 B7 · Blocked — No Farhat-Carbon.mp4 in workspace. Existing identity retained. Await original file.
- V1.3.3 B8 · In Progress — Chromium EN/AR screenshots, second drawing comparison, step alignment and approval checks. 47 baseline tests passed. Wheel p50 12.4 to 17 ms. Native platform tests pending.
- V1.3.3 checkpoint a8d4d55 — see V133-TASK-MATRIX.md and evidence/v133-workspace. No release. Resume A5 using private originals, then remaining gates.
- A5 reopened: two owner JPEGs produced provisional exterior drafts in Chromium. See matrix; no physical accuracy claim.
- A5 a7724f4. B7 animation and static icons wired. Chromium brand133, colour133, assisted_a3, integrity_a4 passed. Next: inspect edge-connected ink before signing off A5.
- B7 checkpoint e691e7c.
- B2/B4: saved-library tabs and independent undo/redo passed tests/audit/tabs133.py. Advanced extraction folded and shortcut settings exposed.
- B6: photo_recovery133 restored a new job from hash-checked source and preserved draft points, unknown units. recover133 and brand133 passed.
- A5: warm133 dark ink vs same-width neutral slot and round punch passed. Updated overlay of original JPEG and grouped review regions. Real-image edge-connected artefacts addressed provisionally; inspect dark slots and tight corners.
- A5: real image repeat plus mixed pen/slot/hole regression. See V133-TASK-MATRIX.md. Unknown units remain blocked.
- B3: temporary reference opacity now adjustable to zero; units_a1 verified paths remain visible and source unchanged.
- B8: measured point/curve edits, save and pan on both builds. Four additional tabs created and closed in Chromium. Heap recovery inconclusive.
- e55db5a is the installer input. V133-TASK-MATRIX.md records the remaining release gates. tab_memory133 removed automation references and measured three close cycles.
- Test candidate e55db5a. CI 50701594613, 50702191029 and 50702501087. Verified checksums and packaged artifacts. No release tag. See matrix and V133-TEST-INSTALL-AR.md for limitations and next checks.

## V1.4 — خطة الدمج الهندسي المعتمدة (هدف متوسط 8 يناير)
- [الخطة المحدثة](ROADMAP-2027-01-08-AR.md) مبنية على أحدث V1.3.3 ولا تلغي بنود القبول المفتوحة.
- F02a تطوير معاينة DXF غير مدمرة على فرع مستقل: لا حفظ، لا اعتماد، لا تغيير للبيانات أو مهام V1.3.3. تشمل ستة اختبارات وحدات ناجحة محليًا واختبار API ناجحًا. اختبار الواجهة جاهز لـ CI؛ المتصفح المحلي غير متاح.

### F02b — مراجعة وحفظ DXF
نجح فحص 6 حالات DXF وdxf_api14 وdxf_preview14 في Chromium بعد إصلاح انتظار المحرر في الاختبار دون تغيير سياسة الأمان. تُعاد القراءة من المصدر عند الحفظ وتُربط الموافقة بالملف والطبقات والوحدات. المصدر الأصلي داخل SQLite ويمكن تنزيله من المراجعة. القص يتطلب مراجعة جديدة. النطاق الحالي محيط LWPOLYLINE مغلق وفتحات، UTF-8، حتى 4 MiB. لا اعتماد ميداني.

### F03 — مجموعات المكتبة
بعد bedecca. أضيف فلتر الجيل والمجموعة الفرعية والخامة وتحديد النتائج عبر الصفحات وحد 50 اسطمبة. الكمية الافتراضية 1 والدوران والعكس ممنوعان افتراضياً. نجح اختبار Chromium dxf_preview14 لحفظ القيود وتحديد مجموعة مرتين مع احتساب 3 قطع مرة واحدة. القيود بيانات للتحقق عند الترتيب ولا تكرر ملفات التصدير.

### F04 — أدلة البدل
بعد d28aabb. إزاحة مستقلة لأقواس ومنحنيات خارجية بتقريب 0.005 مم، وصل اختياري بحد امتداد خمسة أمثال العرض الأكبر. رفض التصادمات والوصلات غير الآمنة. تبقى أدلة EDGE_SEAM منفصلة عن CUT وليست مسار قص تلقائي. نجح اختباران هندسيان وphase_e_geometry وeditor_e في Chromium. نجحت المجموعة الأساسية 47/47 أثناء التطوير، قبل آخر تعديل للوصل. لم يختبر الوصل الجديد ميدانيًا.

### F05 — مطابقة ضلعين
بعد caa5461. اختيار قطعتين في المكتبة، مقارنة ضلع خارجي من كل نسخة مع اتجاه ومسافة ورمز وفرق مقصود وسماحية. موضع العلامة على المسار الأصلي ويعرض في نافذة المقارنة فقط. لا تعديل لخط القص. نجح match14 في Chromium عند 1366×768، قوس نصف دائرة قطرها 100 مقابل مستقيم 100، فرق 57.080 مم وموضع العلامة (50،−50) وتعطيل الربط بعد مراجعة جديدة. لا سلاسل ولا تصدير علامات بعد.

### F06 — مرجع هندسي ومعاينة
بعد 9c41ad0. معرف مشتق من القطعة وهندسة الضلع واتجاهه، لا يعتمد على ترتيبه. العلاقة من ضلع إلى علامة فقط لمنع الدورات. فحص match14 في Chromium أثبت ثبات المعرف بعد إعادة الفهرسة وتحديد التغيير دون كتابة نسخة. إعادة فتح القطعة تحدّث حالة الربط. معاينة آثار التحرير تخص المحرر ولا تشمل كل أوامر البيانات. لا إعادة إسناد تلقائية بعد تقسيم ضلع.

### F07 — تجربة رول جزئية بعد b4fe89c
فحص مواضع يدوي ثم ترتيب صفوف محدود مع مراجعة الحدود من القطع الأصلية. نجح test_layout14 وlayout14 في Chromium للكميات والمسافات والتصادم والحفظ المحلي. الجلسة محفوظة في المتصفح حسب التحديد والمراجعات، لا تدخل في نسخة SQLite. لا جلد حر أو عيوب أو مسار قص للبدلات أو تصدير إنتاجي. لا بحث أمثل. التحقق يستخدم نفس مكتبة الهندسة.

### F08 — ورقة بيانات أولية بعد 108f5bb
طباعة بيانات محددات المكتبة وصورة توضيحية ليست للقص. نجح اختبار layout14 لقراءة PDF من Chromium باستخدام pdftotext. أضيف عرض رموز الربط النشطة بعد الاختبار الأول. لا ملف أجهزة بلا مواصفات وقراءة مستقلة ولا اختبار طابعة فعلي.

### F09 — فحص تكامل محلي جزئي، 51f88a3
- سجلات مختصرة ولقطات بيانات اختبار مصطنعة في [evidence14](evidence14). أرقام التنفيذ تخص اختبارات البرنامج فقط.
- 47 اختبارًا أساسيًا و10 إضافية نجحت محليًا. فشل photo_recovery133 بسبب حجب hashlib العام داخل api عند إضافة DXF. بعد إزالة الاستيراد المحلي نجح photo_recovery133 وdxf_api14. لم يُخفض حد القبول. شُغلت المجموعة الكاملة محليًا قبل إزالة الاستيراد، ثم أُعيد المساران المتأثران.
- نجح فتح قاعدة اختبار SQLite من كود library.py عند aba17e9 ومقارنة نسختين، واستعادة مصدر DXF بعد النسخ والتحقق من عدم تكرار البايتات. هذا لا يختبر ترقية مثبتات النظام أو استعادة بيانات المتصفح.
- نجح guides14 محليًا في اختيار القوس بالمؤشر، إلغاء تعديل يغير ربطًا ثم تطبيقه وقياس نصف القطر من البيانات المحفوظة.
- المتبقي: بوابات F01 الميدانية، سلاسل الخياطة، اعتماد حد القص للبدلات، الجلد ومناطق العيوب، اختبارات الجهاز والطباعة والترقية الأصلية على Windows وMint. لا نشر أو اعتماد للقص. استكمال F07 من التحقق المستقل لحدود الخامة والبدل.
- نجح [GitHub Actions 50738400883](https://github.com/ibrahimfrht92-del/FARHAT-PATTERN-DIGITAISER/actions/runs/50738400883) على 51f88a3 بعد الإصلاح. 47 + 10 وواجهات DXF والمطابقة والترتيب والورقة واسترجاع الصورة على Ubuntu. اختبارا guides14 وupgrade14 محليان فقط.

### F07 — فحص مستقل للمواقع
إعادة حساب مواقع كل رؤوس المسارات بما فيها الفتحات بمصفوفة مستقلة، فحص التباعد والعيوب والهامش. يستخدم الفحصان GEOS، فلا يُعد ذلك اعتماداً مستقلاً للمكتبة العددية. يقبل البدل الخارجي بعد التأكيد أو سلسلة بدلات متصلة مغلقة. شكل الجلد والعيوب بإدخال إحداثيات مم. البحث محدود بزمن ثانيتين للترشيح ولا يضمن أفضل ترتيب. نجحت 5 حالات test_layout14 وواجهة layout14. لم يُعتمد قص ميداني.

### F05/F06 — السلاسل بعد aef3e07
تحديد عدد أضلاع متصلة من بداية محددة، قياس الطول والموضع من الاتجاهين، ربط المراجعة بكل ضلع. نجح match14 وguides14 مع مقارنة 180 و237.080 مم وعلامة عكسية على الضلع الثاني. لا إعادة تشكيل تلقائية.

### F01 / A6
بعد ec208d9. التراجع عن إنشاء رسم حر يرجع لمستند فارغ ويحتفظ بالقطعة في المكتبة. الإعادة تسترجع نفس الهوية. فشل tabs133 أولاً عند احتساب حالة البداية كعملية تعديل. فُصلت في سجل نفس التبويب ونجح initial14 وtabs133 دون تعديل اختبار التبويبات.

### F08 — فحص المقياس الرأسي بعد 7d40572
إضافة مرجع 100 مم رأسي إلى PDF الكامل والمجزأ. نجحت قراءة المرجع عبر Poppler في test_scale14 بثلاثة أحجام. لا تحقق طابعة أو ملف آلة دون مواصفات الجهاز والقياسات.

### F07 — سجل الترتيب بعد 30f0037
حفظ 40 حالة مفحوصة مؤقتة مع إعادة التحقق عند التراجع والإعادة. نجح layout14 الموسّع بتعمد وضع قطعة على عيب ثم إعادة الترتيب وحفظ وفتح جلد غير مستطيل.

### F02b — توسيع بعد c4da417
امتداد القراءة إلى POLYLINE ثنائي الأبعاد المغلق وCIRCLE كأربعة أقواس أصلية. نجح 7/7 بعد تصحيح مكان تعريف الاختبار الجديد ليشمله الاكتشاف. لا تحويل للمنحنيات الملائمة القديمة أو الكيانات ثلاثية الأبعاد.

### F03 — التحديد الهرمي بعد ee4ffcb
شجرة اختيار داخل نتائج المكتبة الحالية، حالات التحديد الجزئي ومراعاة المرشحات والكمية. نجحت tree14 وeditor_f وdxf_preview14 في Chromium. الحد 50 اسطمبة في الدفعة.

### F01 / B3 — تجميع أدوات الرسم
تجميع الخطوط والأشكال والمنحنيات وأوامر التحريك والأطراف والتحويل في اللوحة القائمة. نجح editor_d بثمانية أشكال والتحويل والتعديل وواجهة RTL وinitial14.

### F07 / F09 — حد المسافة قبل التجميع
بعد 22ad69d. كشف layout_clearance بالبذرة 39017 حالة 364 حيث أعاد GEOS قيمة 6.999999999999999 مم بدلًا من 7. تم إثبات الحد الأدنى بصناديق الاحتواء بكسور دقيقة عند تقارب القيم. لا تُطرح سماحية من شرط الخلوص. تطابقت 400 حالة مع الحساب المستقل للمستطيلات، 107 مقبولة و293 مرفوضة. نجح 6/6 بينها رفض الموضع السابق مباشرة في تمثيل الأعداد. نجحت استعادة ربط عابر لنهاية سلسلة مغلقة وملفي DXF واحتفاظ الاستعادة بالمكتبة السابقة.

### F01 / F09 — انتظار الحفظ
نجحت 47+17 حالة والفحص الهندسي عند 1603790 لكن فشل editor_e في تشغيل سطح المكتب 50741732925 عند التحقق من تسجيل أربعة عناصر. ظهر فقد الإدخال محليًا عند تأخير استلام رد الحفظ 850 مللي ثانية. قبل الإصلاح ظهر خط واحد من اثنين. عُطلت أزرار البدء والتثبيت والإنهاء أثناء الكتابة ثم أعيدت بعد الرد. نجح save_wait14 وeditor_e بعد الإصلاح دون تخفيف الاختبار.

### F09 — مرشح الاختبار bb06d73
[الأدلة والتحميل](evidence14/bb06d73/README.md). نجح 47+17 وواجهات الهندسة 50742584043. نجح بناء واختبار المثبتين والتحقق من البصمات 50742582443 بعد معالجة تأخير الرد. اختبارات الترقية من V1.3.2 على windows-2022 وDebian 13. الصور الخاصة لم تُنشر. بقية F01 وF07 وF08 وF09 تتطلب مطابقة مرجع مستقل للصور، فحص الجهازين المستهدفين، مراجعة مسارات البدلات الفعلية والقياسات والطابعة ومواصفات القاطع قبل أي تأهيل. راجع المصفوفة والخطة. لا اعتماد للقص أو إصدار مستقر جديد.

### F09: verify archived DXF bytes before restoring a library
بعد be6185c. نجح restore_chains وdxf_api14 بما فيه رفض تلف المصدر. بوابات الجهاز والقياس ما زالت مفتوحة.

### DXF: import up to 50 disjoint outlines atomically with owned holes
نجحت 7 اختبارات وdxf_api14 وmulti_ext. فُحص رفض الفتحة خارج القطع وتوزيع فتحة على الثانية ووحدات cm وحفظ بصمة المصدر.

### Library: apply selected vehicle fields and quantities in a single transaction
نجح multi_ext وtree14، بقيت الهندسة وتغيرت كمية المجموعة إلى ٦.

### Dimensions: persist and toggle geometry-linked annotations with revision history
نجح dim_ext في Chromium بعد إصلاح إعادة قائمة الأبعاد الفارغة عند التراجع. يرتبط القياس بضلع أو طرفيه. التغييرات المركبة تفرض إعادة القياس. لا أبعاد بين نقطتين عشوائيتين بعد.

### Cut profiles: opt in to checked closed allowances and keep stitching separate
نجحت حالتا قراءة DXF للبدل الكامل والمتغير ورفض الداخل والحد المفتوح. مسار البدل مشتق كمضلع ولا يغيّر الأصل.

### Seam matches: opt-in paired marks on separate draw layers
نجح اختبار موضع العلامة وفصل الطبقة ورفض عدم التطابق وrestore_chains. الربط بمعرّف مشترك والكود في ورقة البيانات وJSON.

### Packing: test concave vertex placements and retain better manual layouts
مقارنة bb06d73 لقطعتين L بعرض 125 مم: 135 إلى 70 مم واستخدام 30.81% إلى 59.43% في حالة واحدة. نجح packing_ext و6 اختبارات و400 حالة وlayout14. لا تعميم للنتيجة.

### Layouts: version-bound SQLite snapshots and backup recovery
نجحت layout14 بعد حذف نسخة المتصفح وstudy_ext بعد استرجاع نسخة SQLite ورفض المراجعة القديمة.

### Output: generic HPGL pen files and checked saved layout export
اختبار parser مستقل لوحدات 20 و40 وقلمي الرسم. نجح study_ext لقراءة إحداثيات DXF ورفض ترتيب غير كامل أو متغير وlayout14. لا تأهيل جهاز. تصدير الترتيب حدود فقط.

### Rules: preview directed length relations and inspect revision differences
نجح rules_ext وdim_ext مع رفض دورة وعدم كتابة المعاينة والتحقق بعد التطبيق والتراجع والإعادة. يقتصر المحرك على علاقات أطوال أضلاع خارجية مستقيمة بتطبيق صريح. السجل فروق نسخ وليس إعادة إنشاء تاريخ سابق.

### CI: run extended import, dimension, packing, rules and study checks
لم أجد مواصفات Capture التفصيلية في المستودع. يُستكمل التجميع دون افتراض بروتوكول أو تغيير QR.

### Guides: document extended workshops in Arabic and English with verified screenshots
التشغيل 50782958274 عند 61ec822 نجح 47+21 واختبارات واجهة. illustrated_ext نجح باللغتين من خادم معزول. 18 صورة حقيقية ببيانات مصطنعة ودليلان 9 صفحات لكل منهما، وخطة اختبار المالك.

### Record desktop acceptance and approved browser PWA specification before capture work
نجح بناء 50782993208 عند 61ec822 والتثبيت والترقية وفحص SHA256. اعتمد تصحيح PWA بدل المشروع الأصلي قبل أي تنفيذ للهاتف.

### C01 Audit mobile trust boundary and preview options
مراجعة مسار الرفع والبصمة وقيود HTTPS. توثيق فقط.

### C02 Isolate bilingual camera preview on mobile listener
فحص تركيب JavaScript ناجح. اختبار الكاميرا مع التكامل لاحقاً.

### C03 Add opt-in transient preview checks with existing ArUco detector
نجح فحص تركيب Python وJS. مؤشرات الإضاءة والحركة تقريبية. ظهور اللوح لا يثبت اكتمال القطعة.

### C04 Gate single automatic shot and camera controls on reported capabilities
فحص تركيب ناجح. دقة الصورة والعدسة الفعلية تعتمد على الجهاز. ربط الحفظ في C06.

### C05 Pair through fragment QR and verify desktop SHA-256 acknowledgements
نجح فحص التركيب. وضع HTTPS يستمع على loopback للوكيل المحلي فقط. الرمز مؤقت في الذاكرة.

### C06 Persist named capture sessions and pending originals in IndexedDB
حفظ محلي ورفع متتابع وإعادة محاولة يدوية. نجح فحص التركيب.

### C07 Exercise browser camera, orientation, connection failure and SHA-256 retry
Chromium بمحاكاة الكاميرا والحساسات. اكتشاف 12/12 على لوحة مولّدة ورفض فحص بلا رمز واستعادة الجلسة وإرسال صورتين بعد انقطاع. عالجنا انتظار إذن الحساس في الاختبار.

### C08 Bundle installable offline shell and exercise TLS plus browser recovery
Chromium مع كاميرا افتراضية وإعادة تصوير وجلسة محفوظة و8 ملفات ثابتة فقط. نجح HTTPS مع Caddy 2.6.2 بشهادة مؤقتة موثوقة للاختبار على loopback وانتهاء الرمز وتجديده. C09 معلقة على أجهزة حقيقية.

### C09 Prepare field checklist and bilingual illustrated Capture guides
اختبار واجهة الحاسوب نجح في إنشاء QR وحجب النسخ الاحتياطي وإيقاف المنفذ. دليلان بثلاث صفحات لكل لغة. بوابة C09 الميدانية معلقة. مرشح التطبيق 4e5e57e.

### Capture verification: run synthetic camera stream and negative receipt tests
بث Y4M مولد وحساس محاكى. نجح التقاط صورة واحدة وتعطيل التصوير التلقائي بعدها. غياب ImageCapture واختلاف البصمة وعزل الجلسات نجحت في Chromium. لا استنتاج عن كاميرا حقيقية.

### Record integrated desktop and Capture candidate checksums and acceptance limits
4e5e57e نجح في 50785184113 (47 + 21) و50785180819 (المثبتان والترقية والبصمات). الحزمة 17431745284. لم ننشر إصداراً مستقراً. اختبار الهاتف وWindows 10 وMint والقياس الفعلي معلّق.
