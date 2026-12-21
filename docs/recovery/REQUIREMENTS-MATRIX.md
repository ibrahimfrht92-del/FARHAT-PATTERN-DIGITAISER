# مطابقة المتطلبات
الرقم | مطلب المالك | حالة التنفيذ | الموقع | الاختبار والدليل | التصحيح | القبول
---|---|---|---|---|---|---
00 | مطابقة النسخة والإعدادات | Blocked | VERSION, packaging | IMPLEMENTATION-AUDIT | مقارنة بصمة جهاز المالك | Blocked
01 | استخراج الورق والفتحات لا الحبر، الظلال والقص وROI | Partially Implemented | app.trace_image,geometry.py [قبل](evidence/brightness-before.txt) [بعد](evidence/brightness-after.txt) | A5 في V133-TASK-MATRIX | اختبار الأصل الموزع قبل التدخل | Implemented — Not Verified
93 | تنظيف فشل قديم، إعادة ومحاولة واحدة، لا مساس بالمصادر | Verified — Requirements Matched | app.jobs,main.processing | [تجربة مجمعة](evidence/native.txt) و[سجل القبول](ACCEPTANCE-TESTS.md) | فصل التشخيص عن العرض | Verified — Requirements Matched
94 | تلقائي أو يدوي مباشر أو رسم جديد | Verified — Requirements Matched | main.acquire,tracePixel | [تجربة مجمعة](evidence/native.txt) و[سجل القبول](ACCEPTANCE-TESTS.md) | فتح مباشر | Verified — Requirements Matched
95 | أبعاد أو نقطتان أو ضبط متقدم، حفظ وتراجع ووحدات | Partially Implemented | dimensions.py,calibrate-image.js,viewport.js | [تجربة مجمعة](evidence/native.txt) و[سجل القبول](ACCEPTANCE-TESTS.md) | تفسير px ودعم نقطتين وإلغاء | Partially Implemented
02.1 | نقرة وتقاطع أكثر من ضلع ومنحنى وتحديد كلي وإضافة وإزالة | Implemented — Not Verified | editor.finishBox | [تجربة مجمعة](evidence/native.txt) و[سجل القبول](ACCEPTANCE-TESTS.md) | تقاطع حقيقي | Partially Implemented
02.2 | سحب عنصر أو مجال ورقمي ومعاينة | Partially Implemented | editor.bind,cad.js | [تجربة مجمعة](evidence/native.txt) و[سجل القبول](ACCEPTANCE-TESTS.md) | مراجعة حدود التحريك الجزئي للأقواس والبدلات | Partially Implemented
02.3–5 | هندسة حالية نظيفة، أقل نقاط ضمن سماحية، فصل الطبقات | Partially Implemented | editor.paint,curves.py | editor_d، [معاينة وإلغاء واعتماد](evidence/refit.txt) | اختبار آثار السحب والعرض | Implemented — Not Verified
02.6 | تاريخ مستقل وتراجع حركة واحدة | Implemented — Not Verified | workspace.js,editor.js | history133,tabs133 | إعادة اختبار موزعة | Implemented — Not Verified
03 | دراسة أدوات التحديد والرسم والتعديل والمسطرة والتجهيز والدقة | Partially Implemented | docs/TOOL-REFERENCE.json,web/help.js | مرجع قديم | مقارنة قبل الدمج | Partially Implemented
04.1–5 | RTL والقوائم والأدوات واللوحات والمستندات والمساطر | Partially Implemented | style.css,workspace.js,viewport.js | workspace133 | فحص التدرج والطي | Implemented — Not Verified
04.6–7 | الأداء والخلفية الشفافة | Partially Implemented | editor.js,style.css | perf133,brand133 | قياس ومقارنة الوضعين | Implemented — Not Verified
05 | سيارة ثم سنة وفئة وأجزاء ومجموعات وصور وبحث وتعديل دفعي | Partially Implemented | library.py,web/library.js | library UI | تبسيط التصفح والمرشحات | Implemented — Not Verified
06 | الحفاظ على الرسم والوحدات والبدل والعلامات والقياسات | Partially Implemented | upholstery.py,annotations.js | seam133,dim_ext | اختبار تكامل | Implemented — Not Verified
06 قطع | عدة قطع في مستند وحفظ مستقل واستعادة | Partially Implemented | workspace.js,library.py | tabs133 لا يثبت مستند متعدد القطع | فحص نموذج المستند | Partially Implemented
06 طباعة | اسم ومكان وطبقات ومعاينة ومقياس وتجزئة ومسطرة | Partially Implemented | exports.py,native.js | tests/test_outputs_ext.py | مراجعة الطباعة | Implemented — Not Verified
06 حفظ | تعشيق ورول وقيود ومطابقة وأوراق وعلاقات وPWA | Implemented — Not Verified | layout.js,capture/,library.py | docs/extended | انحدار فقط | Implemented — Not Verified
07–09 | قبول فعلي وموارد وتسليم مستقل | Blocked | packaging,tests/audit | ACCEPTANCE-TESTS | حزمة بعد البوابات | Blocked
