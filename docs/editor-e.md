# Phase E · Precision and upholstery

## الاستخدام

1. افتح **محرر الباترون ← الدقة والمحاذاة** واضبط مسافة الالتقاط على الشاشة بالبكسل وخطوة الشبكة بالمليمتر. اختر الالتقاط إلى نهاية مسار مفتوح، إلى رأس، إلى منتصف قطعة، إلى تقاطع مستقيمين، إلى مركز دائرة أو قوس، أو إلى أقرب نقطة على المسار. فعّل الشبكة أو الرسم الأفقي والرأسي عند الحاجة.
2. لإدخال نقطة رقمياً، اختر الإحداثيات المطلقة، أو الإزاحة من آخر نقطة في العملية الحالية، أو الطول والزاوية منها. الإحداثيات بالمليمتر وتزيد قيمة Y لأسفل. الزاوية صفر إلى اليمين و٩٠ درجة إلى أسفل. اختَر أداة قياس الزاوية ثم حدّد النقطة الأولى، والرأس، والنقطة الثالثة.
3. لبدل الخياطة، اختَر ضلعاً خارجياً مستقيماً بأداة **تحريك النقاط**، ثم افتح **أدوات التنجيد** واضبط عرض الضلع وطبّقه. يمكنك تكرار العملية بعرض مختلف لكل ضلع. القيمة صفر تزيل البدل عن التحديد. صفّر البدل الكلي قبل إضافة بدل مستقل. لو احتجت تعدّل ضلعاً له بدل محفوظ، امسح بدل الضلع أولاً ثم أضفه بعد التعديل.
4. لعمل شق U، اضبط عرض الشق، حدّد موضع فتحته على ضلع خارجي مستقيم، ثم ضع النقطة الثانية عند العمق المطلوب داخل الباترون. لازم يكون العمق على الأقل نصف العرض. لعمل فتحة دائرية، حدّد المركز ثم نقطة على المحيط. لإضافة علامة محاذاة، اضبط مقاسها ثم حدّد مركزها. شق V وأدوات الخياطة واتجاه الخامة متاحة في المحرر.
5. راجع التعديلات في **فحص الجودة** قبل تصدير الباترون. احفظ نسخة مستقلة قبل القلب لو محتاج القطعة الثانية. احتفظ بالفحص المادي كخطوة منفصلة.

## Engineering behavior

- Snap tolerance is measured in screen pixels. Grid spacing and coordinates are in millimetres. Explicit coordinates bypass snapping. Object snapping considers visible geometry. Intersections are limited to straight spans and at most 64 nearby candidates. Bézier nearest-point snapping uses numeric search. A midpoint on a native curve uses parameter 0.5.
- An edge allowance is an open, parallel, outward guide associated with a directed exterior straight segment. The original cutting boundary and measurements remain intact. Independent guides have no mitre or corner joins. The server rejects stale attachments, intersecting guides, guides that hit the pattern and combinations with a whole-pattern allowance. Curved individual-edge allowances remain pending.
- The U notch retains its semicircular bottom as a native arc. The adjuster uses the depth perpendicular to the selected edge. Circular holes retain four native quarter arcs and are checked against the same topology rules as other holes. An alignment cross is stored as two marking strokes.
- DXF and SVG expose edge allowances on `EDGE_SEAM` and alignment marks on `ALIGN`. PDF and PNG draw the guides. JSON retains edge widths and their attachment coordinates. The existing save and revision format accepts the optional field, with no database migration. Editing invalidates geometry review and affected validation. The original extraction remains available.
- Piece identification uses the existing pattern name. Dedicated piece numbering remains pending. No Windows installer or native Mint WebView was exercised for Phase E.

## Evidence

- [Python suite](../evidence/v130-e/python.log) · all 43 regression tests
- [Phase E browser interaction](../evidence/v130-e/editor-ui.log) · numeric assertions and DXF readback
- [Browser baseline](../evidence/v130-e/browser.log) · [Phases B/C](../evidence/v130-e/editor-bc.log) · [Phase D](../evidence/v130-e/editor-d.log)
- [Allowance rejection tests](../evidence/v130-e/seam-validation.log) · [V1.2 data restore](../evidence/v130-e/storage.log)
- [Live application capture](../evidence/v130-e/phase-e-upholstery.png) · [Synthetic accuracy output](../evidence/v130-e/accuracy.jsonl)

The synthetic accuracy output matches the V1.2 reference byte for byte. The engineering target remains 1 mm. Workshop physical validation is pending.
