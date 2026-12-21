// Toolbar names and help use the same keys as the editor dispatcher.
const toolGuide={
 select:['Select','تحديد',['Click an edge or drag a box across edges. Shift toggles edges. Double click for the whole piece.','انقر ضلعًا أو اسحب مستطيلًا يمر بالأضلاع. Shift يبدل التحديد. نقرتان تحددان القطعة.'],['Cross a corner to select two edges.','مرّر المستطيل عبر زاوية لتحديد ضلعين.']],
 move:['Move nodes','تحريك',['Select a span or drag an anchor or handle. Shift adds to the selection.','حدّد ضلعاً أو اسحب نقطة أو مقبضاً. استخدم Shift للإضافة إلى التحديد.'],['Drag one corner of the practice rectangle 5 mm.','حرّك زاوية من مستطيل التدريب ٥ مم.']],
 pan:['Move and pan','تحريك وسحب',['Drag selected edges. With no selection, drag the outline to move the piece. Drag empty space to pan. Enter offsets for a precise move.','اسحب الأضلاع المحددة أو الفراغ لتحريك العرض. دون تحديد اسحب الحد لنقل القطعة كاملة. أدخل الإزاحة للتحريك الدقيق.'],['Move the piece 10 mm to the right.','حرّك القطعة ١٠ مم إلى اليمين.']],
 curve:['Select segment then place Bézier control','اختر ضلعاً ثم ضع نقطة التحكم',['Click a span, then place the quadratic control point. Move nodes exposes the cubic handles.','اختر ضلعاً ثم ضع نقطة التحكم التربيعية. يُظهر التحريك مقابض بيزيه.'],['Bow a straight edge outward by placing the control 10 mm away.','ضع التحكم على بعد ١٠ مم خارج ضلع مستقيم.']],
 add:['Insert node','إدراج',['Click a straight span to add an anchor. Use Split on a curve.','انقر ضلعاً مستقيماً لإضافة نقطة. استخدم التقسيم للمنحنى.'],['Add a node at the middle of a straight edge.','أضف نقطة منتصف ضلع مستقيم.']],
 delete:['Delete node','حذف',['Click an anchor. Keep at least three anchors and a valid closed outline.','انقر نقطة. أبقِ ثلاث نقاط على الأقل وحداً مغلقاً صالحاً.'],['Remove the new anchor on the straight edge.','احذف النقطة الجديدة على الضلع المستقيم.']],
 split:['Split at midpoint','تقسيم من الوسط',['Click a span to divide it into two at parameter 0.5.','انقر ضلعاً لتقسيمه إلى جزأين عند المعامل ٠٫٥.'],['Split a circular arc without changing its shape.','قسّم قوساً دائرياً مع إبقاء شكله.']],
 join:['Join split halves','دمج نصفين',['Click the shared node of a split. The halves must still match their source.','انقر النقطة المشتركة بين نصفي التقسيم. يجب أن يظل النصفان مطابقين للأصل.'],['Join the midpoint created by Split.','ادمج نقطة المنتصف التي أنشأها التقسيم.']],
 arc:['Arc • edge then sagitta','قوس • الضلع ثم الارتفاع',['Select a span, then place a point on the chosen side for its perpendicular height. The height can be at most half the chord.','اختر ضلعاً ثم نقطة على الجهة المطلوبة لتحديد الارتفاع العمودي. الحد الأقصى نصف الوتر.'],['Use a height of 10 mm on a span longer than 20 mm.','استخدم ارتفاع ١٠ مم على ضلع أطول من ٢٠ مم.']],
 length:['Length and radius','الطول ونصف القطر',['Click a span to read its length. Arc measurements include radius and diameter.','انقر ضلعاً لقراءة طوله. يعرض القوس نصف القطر والقطر.'],['A 5 mm arc radius gives a 10 mm diameter.','قوس نصف قطره ٥ مم قطره ١٠ مم.']],
 vcut:['V-cut • edge then tip','شق V • الضلع ثم الرأس',['Set notch width. Mark the opening on a straight outer edge, then place its tip inside.','اضبط عرض فتحة الشق عند الحافة. حدّد فتحته على ضلع خارجي مستقيم ثم ضع الرأس بالداخل.'],['Set width 8 mm and put the tip 10 mm inside.','اضبط العرض ٨ مم وضع الرأس على عمق ١٠ مم.']],
 ucut:['U-cut • edge then deepest point','شق U • الضلع ثم القاع',['Set width, mark the opening, then enter an inward depth of at least half the width.','اضبط العرض وحدّد الفتحة ثم أدخل عمقاً داخلياً لا يقل عن نصف العرض.'],['A 10 mm opening and 10 mm depth give a 5 mm radius.','فتحة ١٠ مم وعمق ١٠ مم يعطيان نصف قطر ٥ مم.']],
 CIRCLE_HOLE:['Circular hole','فتحة دائرية',['Place the centre, then a point on the circumference. Keep the entire hole inside the cut.','ضع المركز ثم نقطة على المحيط. أبقِ الفتحة كلها داخل القص.'],['Points (30,30) and (34,30) make an 8 mm hole.','النقطتان (٣٠،٣٠) و(٣٤،٣٠) تصنعان فتحة قطرها ٨ مم.']],
 ANGLE:['Three-point angle','زاوية بثلاث نقاط',['Place a point on one ray, the vertex, then a point on the other ray.','ضع نقطة على الشعاع الأول ثم الرأس ثم نقطة على الشعاع الثاني.'],['Use (40,30), (30,30), (30,40) for 90°.','استخدم (٤٠،٣٠)، (٣٠،٣٠)، (٣٠،٤٠) لزاوية ٩٠°.']],
 ALIGN:['Alignment mark','علامة محاذاة',['Set size in Upholstery tools, then click the centre. The cross is a marking.','اضبط المقاس من أدوات التنجيد ثم انقر المركز. الصليب علامة مرجعية.'],['Place a 6 mm cross at (30,30).','ضع علامة ٦ مم عند (٣٠،٣٠).']],
 measure:['Measure','قياس',['Place two points and read the distance and horizontal/vertical components.','ضع نقطتين واقرأ المسافة والمركبتين الأفقية والرأسية.'],['From (20,20) to (23,24), the distance is 5 mm.','من (٢٠،٢٠) إلى (٢٣،٢٤) المسافة ٥ مم.']],
 HOLE:['Cutout','فتحة',['Place three or more corners fully inside the boundary, then press Enter or Close cutout.','ضع ثلاث زوايا أو أكثر داخل الحد ثم اضغط Enter أو إغلاق الفتحة.'],['Draw a triangle at (30,30), (45,30), (30,45).','ارسم مثلثاً عند (٣٠،٣٠)، (٤٥،٣٠)، (٣٠،٤٥).']],
 STITCH:['Stitch','خياطة',['Place the two endpoints of the stitch marking.','ضع طرفي علامة الخياطة.'],['Mark (30,20) to (60,20).','علّم من (٣٠،٢٠) إلى (٦٠،٢٠).']],
 NOTCH:['Reference notch','علامة شق مرجعية',['Place two endpoints to mark a notch reference. The cutting contour remains unchanged.','ضع طرفين لتعليم موضع الشق. يظل حد القص كما هو.'],['Mark a 5 mm stroke near the outside edge.','علّم خطاً بطول ٥ مم قرب الضلع الخارجي.']],
 GRAIN:['Direction','اتجاه',['Place the start and end of the material direction line.','ضع بداية ونهاية خط اتجاه الخامة.'],['Mark a 30 mm horizontal grain line.','علّم خط اتجاه أفقي بطول ٣٠ مم.']]
}
const shapeGuide={
 line:['Enter the two endpoints, for example (20,20) and (80,20).','أدخل الطرفين، مثلاً (٢٠،٢٠) و(٨٠،٢٠).'],
 polyline:['Place two or more vertices, then press Enter to finish the open path.','ضع نقطتين أو أكثر ثم اضغط Enter لإنهاء المسار المفتوح.'],
 rectangle:['Place opposite corners, such as (20,20) and (80,60).','ضع زاويتين متقابلتين مثل (٢٠،٢٠) و(٨٠،٦٠).'],
 polygon:['Place three or more corners without crossings, then press Enter.','ضع ثلاث زوايا أو أكثر دون تقاطعات ثم اضغط Enter.'],
 circle:['Place a centre and a rim point 10 mm away for a 20 mm diameter.','ضع المركز ونقطة على المحيط على بعد ١٠ مم لقطر ٢٠ مم.'],
 arc:['Place start, an intermediate point on the arc, and end. Collinear points cannot form an arc.','ضع البداية ونقطة وسيطة على القوس والنهاية. النقاط المتراصة لا تكوّن قوساً.'],
 quadratic:['Place start, one control and end. The control is off the path in general.','ضع البداية ونقطة تحكم والنهاية. تقع نقطة التحكم خارج المسار عادةً.'],
 cubic:['Place start, first control, second control and end.','ضع البداية ثم نقطتي التحكم بالترتيب ثم النهاية.']
}
const modificationGuide={
 move:['Select a construction span, set ΔX/ΔY (e.g. 5/0 mm) and apply.','حدّد ضلعاً إنشائياً واضبط الإزاحة، مثلاً ٥/٠ مم، وطبّق.'],
 rotate:['Select a construction span, enter an angle (e.g. 90°) and apply.','حدّد ضلعاً إنشائياً وأدخل زاوية مثل ٩٠° ثم طبّق.'],
 mirror:['Select one construction entity and reflect it across the vertical line through its first node.','حدّد عنصراً إنشائياً واعكسه حول الخط الرأسي المار بعقدته الأولى.'],
 duplicate:['Select an entity, enter an offset and duplicate it.','حدّد عنصراً وأدخل إزاحة ثم كرّره.'],
 delete:['Select a construction span to delete its entity. Undo restores it.','حدّد ضلعاً إنشائياً لحذف العنصر. يعيده التراجع.'],
 split:['Select a construction span to split it at its midpoint.','حدّد ضلعاً إنشائياً لتقسيمه عند المنتصف.'],
 join:['Select one open path, activate Join, then select another open path with a coincident endpoint.','حدّد مساراً مفتوحاً وفعّل الوصل ثم اختر مساراً مفتوحاً بنهاية مطابقة.'],
 trim:['Select a straight span in an open path, choose which endpoint to trim, then select an intersecting straight span on a second entity.','حدّد ضلعاً مستقيماً بمسار مفتوح واختر طرف القص ثم ضلعاً مستقيماً متقاطعاً في عنصر ثانٍ.'],
 extend:['Select a straight span in an open path and the end to move, then select a second straight span beyond that end.','حدّد ضلعاً مستقيماً بمسار مفتوح واختر طرف المد ثم ضلعاً مستقيماً ثانياً بعده.'],
 close:['Select an open construction path of at least three nodes and close it.','حدّد مساراً إنشائياً مفتوحاً فيه ثلاث نقاط على الأقل ثم أغلقه.'],
 toCurve:['Select a straight construction span and convert it. Drag its handles to bend it.','حدّد ضلعاً إنشائياً مستقيماً وحوّله ثم اسحب مقابضه لثنيه.'],
 toLine:['Select a construction curve and replace it with its endpoint chord.','حدّد منحنى إنشائياً واستبدله بخط بين طرفيه.']
}
function helpMarkup(){
 const row=(icon,name,steps,example)=>`<details><summary>${icon}${name}</summary><p>${steps}</p>${example?`<p>${example}</p>`:''}</details>`
 const toolbar=Object.entries(toolGuide).map(([key,[en,ar,steps,example]])=>row(cadIcon(key),L(en,ar),L(...steps),L(...example)))
 const shapes=Object.entries(drawingModes).map(([key,names])=>row('',L(...names),L(...shapeGuide[key])))
 const edits=Object.entries(constructionActions).map(([key,names])=>row('',L(...names),L(...modificationGuide[key])))
 return `<section class="tool-help"><h2>${L('Editor help','دليل المحرر')}</h2>
 <button class="primary" onclick="startPractice()">${L('Open practice workspace','افتح مساحة التدريب')}</button>
 <p>${L('Practice starts with a 180 × 120 mm rectangle. Edits are discarded when you leave.','يبدأ التدريب بمستطيل ١٨٠ × ١٢٠ مم. تُمسح التعديلات عند المغادرة.')}</p>
 ${editorKeys()}<h3>${L('Toolbar','شريط الأدوات')}</h3>${toolbar.join('')}
 <h3>${L('Construction shapes','الأشكال الإنشائية')}</h3>${shapes.join('')}
 <h3>${L('Construction edits','تعديل الرسم الإنشائي')}</h3>${edits.join('')}
 <h3>${L('Edge allowance and snapping','بدل الضلع والمحاذاة')}</h3>
 <p>${L('Select a straight outside edge with Move nodes, enter an edge width in Upholstery tools, then apply. Try 8 mm. In Precision input and snaps choose an object snap or set the grid step. Typed coordinates bypass snapping.','حدّد ضلعاً خارجياً مستقيماً بأداة التحريك وأدخل العرض من أدوات التنجيد ثم طبّق. جرّب ٨ مم. اختر نوع المحاذاة أو خطوة الشبكة من لوحة الدقة. الإدخال الرقمي يتجاوز المحاذاة.')}</p></section>`
}
function editorKeys(){
 return `<p>${L('Escape cancels inputs in progress. Enter completes applicable open-input tools. Ctrl/⌘+Z undoes an edit and Ctrl/⌘+Shift+Z redoes it.','Escape يلغي الإدخال الجاري. Enter ينهي الأدوات التي تقبل إدخالاً مفتوحاً. Ctrl/⌘+Z للتراجع وCtrl/⌘+Shift+Z للإعادة.')}</p>`
}
function renderToolHelp(){
 const target=$('active-tool-help')
 if(!target)return
 const shape=$('cad-kind').value
 const details=mode==='draft'?shapeGuide[shape]:toolGuide[mode]?.[2]
 const sample=toolGuide[mode]?.[3]
 const binding=bindingForTool(mode)
 const keys=binding&&editorBindings[binding]?keyBindings(binding).map(shortcutLabel).join(' / '):''
 const finish=mode==='HOLE'||(mode==='draft'&&!drawingModes[shape][2])
 const cancel=keyBindings('cancel').map(shortcutLabel).join(' / ')
 const confirm=keyBindings('confirm').map(shortcutLabel).join(' / ')
 target.textContent=[details&&L(...details),sample&&L(...sample),keys,
  finish&&confirm&&L('Confirm with ','أكّد باستخدام ')+confirm,
  cancel&&L('Cancel with ','ألغِ باستخدام ')+cancel].filter(Boolean).join(' · ')
}

let practicePrevious=null
async function startPractice(){
 if(!allowReplacement())return
 await chain
 const previous=part,fromPage=page
 const path=[[10,10],[190,10],[190,130],[10,130]].map(lineNode)
 const initial={practice:true,origin:'manual',name:L('Practice rectangle','مستطيل التدريب'),
  paths:[path],rings:[path.map(node=>node.p)],lines:[],tolerance:1,offset:0,version:0}
 Object.assign(initial,await api('practice',initial))
 if(page!==fromPage||part!==previous)return
 if(!previous?.practice)practicePrevious=previous?.scratch?null:previous
 openPart(initial)
}
