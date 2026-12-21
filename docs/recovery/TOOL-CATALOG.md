# كتالوج تدقيق الأدوات
المصدر سجلات web/help.js وcad.js وshortcuts.js. الرمز المقترح بصري فقط، لا يثبت توفر زر. القبول يتطلب تحقق الإحداثيات والإلغاء والحفظ.

## toolbar

الأداة | الوظيفة والخطوات | الحاجة والمرجع | الرمز المقترح | اختصار افتراضي | تداخل وإعداد | الحالة | اختبار
---|---|---|---|---|---|---|---
تحديد / Select | انقر ضلعًا أو اسحب مستطيلًا يمر بالأضلاع. Shift يبدل التحديد. نقرتان تحددان القطعة. | تعديل أو فحص الحد · مطلب المالك | ↗ | — | التحديد والتقاط النقاط | Implemented — Not Verified | مرّر المستطيل عبر زاوية لتحديد ضلعين.
تحريك / Move nodes | حدّد ضلعاً أو اسحب نقطة أو مقبضاً. استخدم Shift للإضافة إلى التحديد. | تعديل أو فحص الحد · مطلب المالك | ↗ | KeyV | التحديد والتقاط النقاط | Implemented — Not Verified | حرّك زاوية من مستطيل التدريب ٥ مم.
تحريك وسحب / Move and pan | اسحب الأضلاع المحددة لتحريكها، أو الحد دون تحديد لتحريك القطعة، أو الفراغ لتحريك العرض. أدخل الإزاحة للتحريك الدقيق. | تعديل أو فحص الحد · مطلب المالك | ↗ | — | التحديد والتقاط النقاط | Implemented — Not Verified | حرّك القطعة ١٠ مم إلى اليمين.
اختر ضلعاً ثم ضع نقطة التحكم / Select segment then place Bézier control | اختر ضلعاً ثم ضع نقطة التحكم التربيعية. يُظهر التحريك مقابض بيزيه. | تعديل أو فحص الحد · مطلب المالك | ↗ | KeyB | التحديد والتقاط النقاط | Implemented — Not Verified | ضع التحكم على بعد ١٠ مم خارج ضلع مستقيم.
إدراج / Insert node | انقر ضلعاً مستقيماً لإضافة نقطة. استخدم التقسيم للمنحنى. | تعديل أو فحص الحد · مطلب المالك | ↗ | — | التحديد والتقاط النقاط | Implemented — Not Verified | أضف نقطة منتصف ضلع مستقيم.
حذف / Delete node | انقر نقطة. أبقِ ثلاث نقاط على الأقل وحداً مغلقاً صالحاً. | تعديل أو فحص الحد · مطلب المالك | ↗ | Delete | التحديد والتقاط النقاط | Implemented — Not Verified | احذف النقطة الجديدة على الضلع المستقيم.
تقسيم من الوسط / Split at midpoint | انقر ضلعاً لتقسيمه إلى جزأين عند المعامل ٠٫٥. | تعديل أو فحص الحد · مطلب المالك | ✂ | — | التحديد والتقاط النقاط | Implemented — Not Verified | قسّم قوساً دائرياً مع إبقاء شكله.
دمج نصفين / Join split halves | انقر النقطة المشتركة بين نصفي التقسيم. يجب أن يظل النصفان مطابقين للأصل. | تعديل أو فحص الحد · مطلب المالك | ⋈ | — | التحديد والتقاط النقاط | Implemented — Not Verified | ادمج نقطة المنتصف التي أنشأها التقسيم.
قوس • الضلع ثم الارتفاع / Arc • edge then sagitta | اختر ضلعاً ثم نقطة على الجهة المطلوبة لتحديد الارتفاع العمودي. الحد الأقصى نصف الوتر. | تعديل أو فحص الحد · مطلب المالك | ↗ | KeyA | التحديد والتقاط النقاط | Implemented — Not Verified | استخدم ارتفاع ١٠ مم على ضلع أطول من ٢٠ مم.
الطول ونصف القطر / Length and radius | انقر ضلعاً لقراءة طوله. يعرض القوس نصف القطر والقطر. | تعديل أو فحص الحد · مطلب المالك | ↗ | — | التحديد والتقاط النقاط | Implemented — Not Verified | قوس نصف قطره ٥ مم قطره ١٠ مم.
شق V • الضلع ثم الرأس / V-cut • edge then tip | اضبط عرض فتحة الشق عند الحافة. حدّد فتحته على ضلع خارجي مستقيم ثم ضع الرأس بالداخل. | تعديل أو فحص الحد · مطلب المالك | ↗ | — | التحديد والتقاط النقاط | Implemented — Not Verified | اضبط العرض ٨ مم وضع الرأس على عمق ١٠ مم.
شق U • الضلع ثم القاع / U-cut • edge then deepest point | اضبط العرض وحدّد الفتحة ثم أدخل عمقاً داخلياً لا يقل عن نصف العرض. | تعديل أو فحص الحد · مطلب المالك | ↗ | — | التحديد والتقاط النقاط | Implemented — Not Verified | فتحة ١٠ مم وعمق ١٠ مم يعطيان نصف قطر ٥ مم.
فتحة دائرية / Circular hole | ضع المركز ثم نقطة على المحيط. أبقِ الفتحة كلها داخل القص. | تعديل أو فحص الحد · مطلب المالك | ↗ | — | التحديد والتقاط النقاط | Implemented — Not Verified | النقطتان (٣٠،٣٠) و(٣٤،٣٠) تصنعان فتحة قطرها ٨ مم.
زاوية بثلاث نقاط / Three-point angle | ضع نقطة على الشعاع الأول ثم الرأس ثم نقطة على الشعاع الثاني. | تعديل أو فحص الحد · مطلب المالك | ↗ | — | التحديد والتقاط النقاط | Implemented — Not Verified | استخدم (٤٠،٣٠)، (٣٠،٣٠)، (٣٠،٤٠) لزاوية ٩٠°.
علامة محاذاة / Alignment mark | اضبط المقاس من أدوات التنجيد ثم انقر المركز. الصليب علامة مرجعية. | تعديل أو فحص الحد · مطلب المالك | ↗ | — | التحديد والتقاط النقاط | Implemented — Not Verified | ضع علامة ٦ مم عند (٣٠،٣٠).
قياس / Measure | ضع نقطتين واقرأ المسافة والمركبتين الأفقية والرأسية. | تعديل أو فحص الحد · مطلب المالك | ↗ | KeyM | التحديد والتقاط النقاط | Implemented — Not Verified | من (٢٠،٢٠) إلى (٢٣،٢٤) المسافة ٥ مم.
فتحة / Cutout | ضع ثلاث زوايا أو أكثر داخل الحد ثم اضغط Enter أو إغلاق الفتحة. | تعديل أو فحص الحد · مطلب المالك | ↗ | — | التحديد والتقاط النقاط | Implemented — Not Verified | ارسم مثلثاً عند (٣٠،٣٠)، (٤٥،٣٠)، (٣٠،٤٥).
خياطة / Stitch | ضع طرفي علامة الخياطة. | تعديل أو فحص الحد · مطلب المالك | ↗ | — | التحديد والتقاط النقاط | Implemented — Not Verified | علّم من (٣٠،٢٠) إلى (٦٠،٢٠).
علامة شق مرجعية / Reference notch | ضع طرفين لتعليم موضع الشق. يظل حد القص كما هو. | تعديل أو فحص الحد · مطلب المالك | ↗ | — | التحديد والتقاط النقاط | Implemented — Not Verified | علّم خطاً بطول ٥ مم قرب الضلع الخارجي.
اتجاه / Direction | ضع بداية ونهاية خط اتجاه الخامة. | تعديل أو فحص الحد · مطلب المالك | ↗ | — | التحديد والتقاط النقاط | Implemented — Not Verified | علّم خط اتجاه أفقي بطول ٣٠ مم.

## drawing

الأداة | الوظيفة والخطوات | الحاجة والمرجع | الرمز المقترح | اختصار افتراضي | تداخل وإعداد | الحالة | اختبار
---|---|---|---|---|---|---|---
خط / Line | أدخل الطرفين، مثلاً (٢٠،٢٠) و(٨٠،٢٠). | رسم مستقل أو إنشاء · iDigit والمالك | ◇ | KeyL | النقاط والوحدة | Implemented — Not Verified | Enter the two endpoints, for example (20,20) and (80,20).
خط متعدد / Polyline | ضع نقطتين أو أكثر ثم اضغط Enter لإنهاء المسار المفتوح. | رسم مستقل أو إنشاء · iDigit والمالك | ◇ | — | النقاط والوحدة | Implemented — Not Verified | Place two or more vertices, then press Enter to finish the open path.
مستطيل / Rectangle | ضع زاويتين متقابلتين مثل (٢٠،٢٠) و(٨٠،٦٠). | رسم مستقل أو إنشاء · iDigit والمالك | ◇ | — | النقاط والوحدة | Implemented — Not Verified | Place opposite corners, such as (20,20) and (80,60).
مضلع / Polygon | ضع ثلاث زوايا أو أكثر دون تقاطعات ثم اضغط Enter. | رسم مستقل أو إنشاء · iDigit والمالك | ◇ | — | النقاط والوحدة | Implemented — Not Verified | Place three or more corners without crossings, then press Enter.
دائرة / Circle | ضع المركز ونقطة على المحيط على بعد ١٠ مم لقطر ٢٠ مم. | رسم مستقل أو إنشاء · iDigit والمالك | ◇ | KeyC | النقاط والوحدة | Implemented — Not Verified | Place a centre and a rim point 10 mm away for a 20 mm diameter.
قوس بثلاث نقاط / Three-point arc | ضع البداية ونقطة وسيطة على القوس والنهاية. النقاط المتراصة لا تكوّن قوساً. | رسم مستقل أو إنشاء · iDigit والمالك | ◇ | KeyA | النقاط والوحدة | Implemented — Not Verified | Place start, an intermediate point on the arc, and end. Collinear points cannot form an arc.
بيزيه تربيعي / Quadratic Bézier | ضع البداية ونقطة تحكم والنهاية. تقع نقطة التحكم خارج المسار عادةً. | رسم مستقل أو إنشاء · iDigit والمالك | ◇ | — | النقاط والوحدة | Implemented — Not Verified | Place start, one control and end. The control is off the path in general.
منحنى حر (Bézier) / Cubic Bézier | ضع البداية ثم نقطتي التحكم بالترتيب ثم النهاية. | رسم مستقل أو إنشاء · iDigit والمالك | ◇ | KeyB | النقاط والوحدة | Implemented — Not Verified | Place start, first control, second control and end.

## modification

الأداة | الوظيفة والخطوات | الحاجة والمرجع | الرمز المقترح | اختصار افتراضي | تداخل وإعداد | الحالة | اختبار
---|---|---|---|---|---|---|---
تحريك العنصر / Move entity | حدّد ضلعاً إنشائياً واضبط الإزاحة، مثلاً ٥/٠ مم، وطبّق. | تغيير الإنشاء دون القص · مطلب المالك | ✎ | — | العنصر المحدد | Implemented — Not Verified | Select a construction span, set ΔX/ΔY (e.g. 5/0 mm) and apply.
تدوير العنصر / Rotate entity | حدّد ضلعاً إنشائياً وأدخل زاوية مثل ٩٠° ثم طبّق. | تغيير الإنشاء دون القص · مطلب المالك | ✎ | — | العنصر المحدد | Implemented — Not Verified | Select a construction span, enter an angle (e.g. 90°) and apply.
عكس العنصر / Reflect construction | حدّد عنصراً إنشائياً واعكسه حول الخط الرأسي المار بعقدته الأولى. | تغيير الإنشاء دون القص · مطلب المالك | ✎ | — | العنصر المحدد | Implemented — Not Verified | Select one construction entity and reflect it across the vertical line through its first node.
تكرار العنصر / Duplicate entity | حدّد عنصراً وأدخل إزاحة ثم كرّره. | تغيير الإنشاء دون القص · مطلب المالك | ✎ | — | العنصر المحدد | Implemented — Not Verified | Select an entity, enter an offset and duplicate it.
حذف العنصر / Delete entity | حدّد ضلعاً إنشائياً لحذف العنصر. يعيده التراجع. | تغيير الإنشاء دون القص · مطلب المالك | ✎ | — | العنصر المحدد | Implemented — Not Verified | Select a construction span to delete its entity. Undo restores it.
تقسيم الضلع / Split segment | حدّد ضلعاً إنشائياً لتقسيمه عند المنتصف. | تغيير الإنشاء دون القص · مطلب المالك | ✂ | — | العنصر المحدد | Implemented — Not Verified | Select a construction span to split it at its midpoint.
وصل عند الطرف / Join at endpoint | حدّد مساراً مفتوحاً وفعّل الوصل ثم اختر مساراً مفتوحاً بنهاية مطابقة. | تغيير الإنشاء دون القص · مطلب المالك | ⋈ | — | العنصر المحدد | Implemented — Not Verified | Select one open path, activate Join, then select another open path with a coincident endpoint.
قص حتى ضلع / Trim to segment | حدّد ضلعاً مستقيماً بمسار مفتوح واختر طرف القص ثم ضلعاً مستقيماً متقاطعاً في عنصر ثانٍ. | تغيير الإنشاء دون القص · مطلب المالك | ✎ | — | العنصر المحدد | Implemented — Not Verified | Select a straight span in an open path, choose which endpoint to trim, then select an intersecting straight span on a second entity.
مد حتى ضلع / Extend to segment | حدّد ضلعاً مستقيماً بمسار مفتوح واختر طرف المد ثم ضلعاً مستقيماً ثانياً بعده. | تغيير الإنشاء دون القص · مطلب المالك | ✎ | — | العنصر المحدد | Implemented — Not Verified | Select a straight span in an open path and the end to move, then select a second straight span beyond that end.
إغلاق المسار / Close path | حدّد مساراً إنشائياً مفتوحاً فيه ثلاث نقاط على الأقل ثم أغلقه. | تغيير الإنشاء دون القص · مطلب المالك | ✎ | — | العنصر المحدد | Implemented — Not Verified | Select an open construction path of at least three nodes and close it.
تحويل الخط إلى منحنى / Line to curve | حدّد ضلعاً إنشائياً مستقيماً وحوّله ثم اسحب مقابضه لثنيه. | تغيير الإنشاء دون القص · مطلب المالك | ✎ | — | العنصر المحدد | Implemented — Not Verified | Select a straight construction span and convert it. Drag its handles to bend it.
تحويل المنحنى إلى خط / Curve to line | حدّد منحنى إنشائياً واستبدله بخط بين طرفيه. | تغيير الإنشاء دون القص · مطلب المالك | ✎ | — | العنصر المحدد | Implemented — Not Verified | Select a construction curve and replace it with its endpoint chord.
