let curve,part,view,mode,undo=[],redo=[],pending=[],pointRedo=[],drag,svg,revision=0,chain=Promise.resolve()
let saving=false,editorMessage='',selection=new Set(),previewFrame=0,previewPoint,interactionSequence=0
const editableGeometry=['paths','construction','lines','edge_allowances','offset','tolerance']
const pointTools=['measure','STITCH','GRAIN','NOTCH','HOLE','CIRCLE_HOLE','ANGLE','ALIGN']
const edgeTools=['curve','arc','vcut','ucut']
const copy=structuredClone
const cadIcons={
 select:'M3 3h4m4 0h3m4 0h3v4m0 4v3m0 4v3h-4M3 7V3m0 8v3m0 4v3h4m3-12 10 6-5 1-2 5z',
 move:'M5 3l14 9-7 1-3 7-4-17z',
 pan:'M12 3v18M3 12h18M9 6l3-3 3 3m-6 12 3 3 3-3M6 9l-3 3 3 3m12-6 3 3-3 3',
 curve:'M3 17c7 0 11-10 18-10M3 17L5 7m14 10 2-10M5 6v2m14 8v2',
 add:'M12 5v14M5 12h14',delete:'M5 12h14',
 split:'M5 4l15 15M5 20L20 5M3 4a2 2 0 1 0 4 0 2 2 0 1 0-4 0m0 16a2 2 0 1 0 4 0 2 2 0 1 0-4 0',
 join:'M3 5l8 7-8 7m18-14-8 7 8 7M11 12h2',
 arc:'M3 17a9 9 0 0 1 18 0M3 17h18',
 length:'M4 16l12-12 4 4L8 20zM8 12l2 2m2-6 2 2m2-6 2 2',
 vcut:'M3 8h5l4 8 4-8h5',
 ucut:'M3 6h5v7a4 4 0 0 0 8 0V6h5',
 CIRCLE_HOLE:'M3 3h18v18H3zM16 12a4 4 0 1 0-8 0 4 4 0 1 0 8 0',
 ANGLE:'M19 5L5 19h15M9 15a6 6 0 0 1 2 4',
 ALIGN:'M5 12h14M12 5v14',
 measure:'M3 12h18M7 8l-4 4 4 4m10-8 4 4-4 4',
 HOLE:'M12 3l8 4v10l-8 4-8-4V7zM9 12a3 3 0 1 0 6 0 3 3 0 1 0-6 0',
 STITCH:'M3 12h3m3 0h3m3 0h3m2 0h1',
 NOTCH:'M4 17h16M12 17V6m-3 3 3-3 3 3',
 GRAIN:'M4 19L20 5m-9 0h9v9'
}
const cadIcon=key=>`<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.55" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${cadIcons[key]}"/></svg>`
// Session-only visual reference. Never submit it as calibration evidence.
let drawingReference
function setDrawingReference(file){
 if(drawingReference)URL.revokeObjectURL(drawingReference)
 drawingReference=file?URL.createObjectURL(file):null
 paint()
}
function openPart(a,keepReference=false){
 suspendedEditor=null
 if(!keepReference&&drawingReference&&!(part?.scratch&&a.origin==='manual')){
  URL.revokeObjectURL(drawingReference)
  drawingReference=null
 }
 cancelDrawing()
 temporaryPan=false;lastViewPoint=undefined;alignmentGuides=[]
 a.rules??=[];a.dimensions??=[];a.paths??=a.rings.map(linesFor);a.offset??=0;a.construction??=[];a.edge_allowances??=[];part=a;cadSelected=null;undo=[];redo=[];selection.clear();allConstruction=false;mode=a.source&&a.paths[0]?.length>128?'select':'move';page='editor';editor()
}
function bindRail(){
 const slider=$('rail'),tools=$('tools'),grip=$('rail-grip'),studio=tools.closest('.studio')
 let frame
 function resize(){
  studio.style.setProperty('--rail',slider.value+'px')
  tools.classList.toggle('compact',slider.valueAsNumber<125)
  if(!frame)frame=requestAnimationFrame(()=>{frame=null;if(slider.isConnected)updateViewport()})
 }
 slider.value=localStorage.toolWidth||166
 slider.oninput=resize
 slider.onchange=()=>localStorage.toolWidth=slider.value
 grip.onpointerdown=e=>{if(e.button===0)grip.setPointerCapture(e.pointerId)}
 grip.onpointermove=e=>{
  if(!grip.hasPointerCapture(e.pointerId))return
  const bounds=tools.getBoundingClientRect()
  slider.value=ar?bounds.right-e.clientX:e.clientX-bounds.left
  resize()
 }
 grip.onlostpointercapture=slider.onchange
 resize()
}
function editor(){
 if(!part)return go('library')
 const a=part
 shell(`<div class="studio ${a.scratch?'scratch':''} ${a.origin==='manual'?'manual':''}"><div id="tools"><input id="rail"  type="range" min="52" max="235" value="166" aria-label="${L('Tool width','عرض الأدوات')}"><span id="rail-grip" aria-hidden="true"></span>${Object.entries(toolGuide)
 .map(([k,[en,ar]])=>`${toolHeading(k)}<button data-tool="${k}" title="${toolTitle(k,en,ar)}" aria-label="${L(en,ar)}" aria-pressed="false" onclick="tool('${k}')">${cadIcon(k)}<span>${L(en,ar)}</span></button>`).join('')}
 <hr><button onclick="historyStep(undo,redo)" title="${L('Undo','تراجع')}" aria-label="${L('Undo','تراجع')}">↶</button><button onclick="historyStep(redo,undo)" title="${L('Redo','إعادة')}" aria-label="${L('Redo','إعادة')}">↷</button><button onclick="fitView()" title="${L('Fit pattern','احتواء الباترون')}" aria-label="${L('Fit pattern','احتواء الباترون')}">⊡</button><button onclick="fitView(true)" title="${L('Fit board','احتواء اللوحة')}" aria-label="${L('Fit board','احتواء اللوحة')}">⛶</button></div>
 <section class="draft" aria-label="${L('Drawing workspace','مساحة الرسم')}">
 <svg id="cad" tabindex="0" xmlns="http://www.w3.org/2000/svg"><defs><pattern id="grid-tile" patternUnits="userSpaceOnUse"><path id="grid-lines" fill="none" vector-effect="non-scaling-stroke"/></pattern></defs><g id="cad-scene"></g><rect id="world-grid" fill="url(#grid-tile)" pointer-events="none"/><g id="world-guides" pointer-events="none"></g><g id="cad-preview" pointer-events="none"></g></svg>
 <svg id="ruler-x" aria-label="${L('Horizontal ruler','مسطرة أفقية')}"></svg><svg id="ruler-y" aria-label="${L('Vertical ruler','مسطرة رأسية')}"></svg>
 <div id="cad-context" class="cad-context" hidden>
 <button id="cad-cancel" onclick="cancelDrawing(true)">${L('Cancel operation','إلغاء العملية')}</button>
 <button onclick="closeCadContext();fitView()">${L('Fit pattern','احتواء الباترون')}</button></div>
 <output id="coords"></output></section>
 <aside>${a.practice?`<div class="practice-banner"><strong>${L('Practice · temporary','تدريب مؤقت')}</strong> <button onclick="startPractice()">${L('Reset','إعادة الضبط')}</button></div>`:''}
 <input id="name" aria-label="${L('Pattern name','اسم الباترون')}" value="${esc(a.name)}">
 <div id="move-offset" hidden><label>ΔX <input type="number" step="any" value="0" id="piece-x"></label><label>ΔY <input type="number" step="any" value="0" id="piece-y"></label><button onclick="shiftPattern(inputLength('piece-x'),inputLength('piece-y'))">${L('Move selection or piece','تحريك التحديد أو القطعة')} · ${unitLabel()}</button></div>
 ${unitPicker()}${sizeButton(a)}
 ${a.origin==='manual'?`<details><summary>${L('Visual reference (temporary)','مرجع بصري مؤقت')}</summary>
 <input type="file" accept="image/png,image/jpeg" onchange="setDrawingReference(this.files[0])">
 <label>${L("Reference opacity","شفافية الصورة الأصلية")}<input id="ref-opacity" type="range" value="45" oninput="this.nextElementSibling.textContent=this.value+'%';paint()"><output>45%</output></label><button onclick="setDrawingReference(null)">${L('Remove image','إزالة الصورة')}</button></details>`:''}
 ${a.calibration?.method==='free'&&a.source?`<label><input id="compare-photo" type="checkbox" onchange="svg.classList.toggle('compare-photo',this.checked);paint()">${L('Outline over original · hide nodes','مقارنة الحد بالأصل وإخفاء النقاط')}</label>`:''}
 <div id="metrics"></div><p id="hint" role="status"></p>
 ${a.practice?'':`<button id="review-drawing" onclick="reviewDrawing()">${L('Review pattern','مراجعة الاسطمبة')}</button>
 <div id="drawing-review" hidden><p id="review-text" role="status" style="white-space:pre-line"></p>
 ${a.scratch?'':`<button id="review-details" onclick="go('quality')">${L('Quality details and approval','تفاصيل الجودة والاعتماد')}</button>`}
 <button onclick="clearReview();paintPreview();svg.focus()">${L('Continue editing','متابعة التعديل')}</button></div>`}
 <details id="editor-help"><summary>${L('Active tool help','مساعدة الأداة النشطة')}</summary><p id="active-tool-help"></p><button onclick="shortcutDialog()">${L('Keyboard shortcuts','اختصارات لوحة المفاتيح')}</button>${editorKeys()}</details>
 ${cadPanel()}${precisionPanel()}${viewportTools()}<div id="existing-options">
 ${annotationPanel()}
 ${upholsteryPanel()}
 <button id="close-hole" onclick="finishHole()" hidden>${L('Close cutout','إغلاق الفتحة')}</button>
 <div class="row"><button onclick="rotate()">↻ 90°</button><button onclick="mirror()">⇆ ${L('Mirror','عكس')}</button></div>
 <div id="raw-controls"><label>${L('Refit raw','إعادة التقريب')+' · '+unitLabel()}<input type="number" id="tol" value="${a.tolerance}" min="0" max="5" step=".1"></label>
 <button onclick="refit()" ${a.origin==='manual'?'disabled':''}>${L('Replace boundary from raw','استعادة الحدود الأصلية وتقريبها')}</button></div>
 <label>${documentUnit()==='px'?L('Set dimensions for seam allowance','حدّد المقاسات لإضافة بدل الخياطة'):L('Seam','بدل الخياطة')+' · '+unitLabel()}<input id="seam-width" ${documentUnit()==='px'?'disabled':''} type="number" min="-100" max="100" value="${a.offset||0}"></label>
 ${documentUnit()==="px"||a.scratch?"":`<button onclick="previewAllowance()">${L("Preview allowance ±","معاينة البدل للخارج أو الداخل")}</button>`}
 <label>${L('Notch width','عرض فتحة الشق عند الحافة')+' · '+unitLabel()}<input id="notchWidth" value="5" type="number" min=".1"></label>
 <label>${L('Notch depth (blank uses pointer)','عمق الشق (اتركه فارغاً لاستخدام المؤشر)')+' · '+unitLabel()}<input id="notchDepth" type="number" min="0" step="any"></label>
 ${a.calibration?.components?.exterior_only&&documentUnit()==='px'?`<label><input id="mark-review" type="checkbox" onchange="paint()">${L('Highlight review areas','إظهار مناطق المراجعة')}</label>`:''}
 <details class="layers" open><summary>${L('Layers','الطبقات')}</summary>
 ${[['extracted','Pixel contour','حدود البكسل'],['raw','Fitting reference','مرجع التقريب'],['cut','Cut','القص'],['hole','Holes','الفتحات'],['seam','Seam','البدل'],['ALIGN','Alignment marks','علامات المحاذاة'],['STITCH','Stitch','الغرز'],['GRAIN','Direction','الاتجاه'],['NOTCH','Notches','الشقوق']].map(([k,e,r])=>`<label class="${['extracted','raw'].includes(k)?'photo-layer':''}"><input type="checkbox" id="${k}" onchange="layerChanged()" ${['snap','nodeSnap','extracted','raw'].includes(k)?'':'checked'}>${L(e,r)}</label>`).join('')}
 <label class="photo-layer"><input type="checkbox" id="photo-on" checked onchange="paint()">${L('Original image opacity','شفافية الصورة الأصلية')} <output id="opacity">68%</output><input type="range" id="alpha" oninput="$('opacity').textContent=this.value+'%';paint()" value="68"></label></div>
 </details><details class="layers" open><summary>${L('Drawing snaps','التقاط الرسم')}</summary>
 <label><input id="nodeSnap" type="checkbox" onchange="layerChanged()">${L('Snap to nodes','التقاط النقاط')}</label>
 <label><input id="snap" type="checkbox" onchange="layerChanged()">${L('Snap to grid','الالتقاط للشبكة')}</label>
 </details><small id="saved" role="status"></small><small id="editor-review" role="status"></small></aside></div>`)
 $('name').addEventListener('change',event=>{
  const name=event.target.value
  if(part.scratch)part.name=name
  else change(()=>part.name=name)
 })
 $('seam-width').addEventListener('change',event=>{
  const width=inputLength('seam-width')
  if(documentUnit()==='px')return feedback(L('Calibrate before adding a seam allowance.','عاير المسودة قبل إضافة بدل الخياطة.'))
  if(!Number.isFinite(width)||Math.abs(width)>100){
   event.target.value=(part.offset||0)/factor()
   feedback(L('Enter a seam width from -100 to 100 mm.', 'أدخل عرض بدل الخياطة من سالب ١٠٠ إلى ١٠٠ مم.'))
   return
  }
  change(()=>part.offset=width)
 })
 svg=$('cad');bindRail();bindUnits();bind();bindCadPanel();bindPrecision();bindAlignmentGuides();fitView();tool(mode)
}
function box(){
 if(!part.rings.length)return [0,0,160,120]
 const p=part.rings[0],x=p.map(q=>q[0]),y=p.map(q=>q[1])
 return [Math.min(...x),Math.min(...y),Math.max(...x),Math.max(...y)]
}
function fitView(all=false){
 const [x,y,u,v]=box()
 closeCadContext()
 const pad=part.calibration?.method==="free"?Math.max(40,(v-y)*.065,(u-x)*.08):40
 view=all?(part.calibration?.board?[0,0,part.calibration.board.width,part.calibration.board.height]:[0,0,1500,1500]):[x-pad,y-pad,u-x+2*pad,v-y+2*pad];paint()
}
const svgScale=()=>Math.max(view[2]/svg.clientWidth,view[3]/svg.clientHeight)
function updateViewport(){
 svg.setAttribute('viewBox',view.join(' '))
 const scale=svgScale()
 svg.style.setProperty('--cad-mm-per-pixel',scale+'px')
 scheduleViewport()
 return scale
}
function paint(redrawPreview=true){
 if(!$('cad'))return
 const a=part,m=a.metrics,b=a.calibration?.board,z=updateViewport()
 const line=(p,c,closed=true,props='')=>`<${closed?'polygon':'polyline'} points="${p.join(' ')}" fill="none" stroke="${c}" stroke-width="2" vector-effect="non-scaling-stroke" ${props}/>`
 let html=b&&$('photo-on').checked?`<image href="${a.calibration?.method==='free'&&a.source?'/original/'+a.id+'?preview=1':'/image/'+a.job}" width="${b.width}" height="${b.height}" preserveAspectRatio="none" opacity="${$('compare-photo')?.checked?1:$('alpha').value/100}"/>`:''
 if(a.origin==='manual'&&drawingReference){
  html=`<image href="${drawingReference}" x="0" y="0" width="160" height="120" opacity="${$("ref-opacity").value/100}" pointer-events="none"/>`
 }
 if($('mark-review')?.checked){
  for(const [x,y,r,b] of reviewGroups(a.calibration.components))html+=`<rect x="${x}" y="${y}" width="${r-x}" height="${b-y}" fill="#ffb04122" stroke="#ffad32" vector-effect="non-scaling-stroke" pointer-events="none"/>`
 }
 if($('extracted').checked)for(let p of a.extracted||a.raw||[])html+=line(p,'#fceb63')
 if($('raw').checked)for(let p of a.raw||[])html+=line(p,'#ffac57')
 if($('seam').checked){
  for(const p of m.seams)html+=line(p,'#f681bb')
  for(const p of m.edge_seams||[])html+=line(p,'#f681bb',false,'class="cad-edge-seam" pointer-events="none"')
 }
 for(let [k,p] of a.lines)if($(k).checked)html+=line(p,'#9e8aff',false)
 html+=nativeMarkup(a,z,line)+constructionMarkup()+dimensionLayer(a)
 if(m.outside) for(let [x,y] of m.outside)html+=`<circle class="cad-deviation" cx="${x}" cy="${y}" r="${6*z}" fill="none" stroke="#ff4234" stroke-width="2" vector-effect="non-scaling-stroke" pointer-events="none"/>`
 $('cad-scene').innerHTML=html
 if(redrawPreview)paintPreview(previewPoint)
 $('metrics').innerHTML=stats(m,documentUnit())
 $('editor-review').textContent=documentUnit()==='px'?L('Pixel draft · production export blocked','اسطمبة لم تُحدد مقاساتها بعد · حدد مقاسات الاسطمبة قبل تصديرها للقص'):
  a.calibration?.method==='dimensions'?L('Manual sizes · verify independently','مقاسات يدوية · تحقق منها بشكل مستقل'):
  a.practice?L('Practice geometry','هندسة تدريبية'):
  a.reviewed?L('Contour reviewed','تمت مراجعة الحدود'):L('Contour review pending','مراجعة الحدود معلّقة')
 setConstructionStatus()
}
function closeCadContext(){
 if($('cad-context'))$('cad-context').hidden=true
}
function feedback(message){
 editorMessage=message
 updateHint()
}
function updateHint(){
 if(!$('hint'))return
 let next=''
 if(pointTools.includes(mode)){
  next=mode==='HOLE'
   ? L('Place at least three corners. Press Enter or Close cutout to finish.', 'ضع ثلاث زوايا على الأقل. اضغط Enter أو زر إغلاق الفتحة.')
   : pending.length===1 ? L('Place the second point.', 'حدّد النقطة الثانية.') : L('Place the first point.', 'حدّد النقطة الأولى.')
 }
 if(mode==='draft')next=drawingHint()
 if(pending.length>=3&&closingPath()){
  next+=' · '+L('Click the highlighted start to close.','اضغط نقطة البداية المضيئة للإغلاق.')
 }
 if(mode==='ALIGN')next=L('Place the centre of the cross.','حدّد مركز علامة المحاذاة.')
 if(mode==='CIRCLE_HOLE')next=pending.length?L('Place a point on the circle.','حدّد نقطة على الدائرة.'):L('Place the centre.','حدّد المركز.')
 if(mode==='ANGLE')next=L(...([['Place first ray point.','حدّد نقطة الشعاع الأول.'],['Place the vertex.','حدّد الرأس.'],['Place second ray point.','حدّد نقطة الشعاع الآخر.']][pending.length]||['Start another angle.','ابدأ زاوية أخرى.']))
 if(curve){
  next=mode==='ucut'?L('Place the deepest point inside the outline. Escape cancels.','حدّد قاع الشق داخل الحد. اضغط Escape للإلغاء.'):
   mode==='arc'?L('Place a point to set the arc height.','حدّد نقطة لضبط ارتفاع القوس.'):
   mode==='vcut'?L('Place the notch tip inside the outline.','حدّد رأس الشق داخل الحد.'):
   L('Place the control point, or press Escape to cancel.','حدّد نقطة التحكم، أو اضغط Escape للإلغاء.')
 }
 const title=document.querySelector('[data-tool].on')?.getAttribute('aria-label')||document.querySelector('[data-tool].on')?.title||''
 $('hint').textContent=editorMessage||[title,next].filter(Boolean).join(' · ')
 $('close-hole').hidden=mode!=='HOLE'
 renderToolHelp()
 showDocuments()
}
function refreshCoordinates(point){
 updateRulerPointer(point)
 const unit=documentUnit()
 $('coords').textContent=(point?point.map((v,i)=>displayLength(v-rulerOrigin(i))).join(' , ')+' '+unit+'  •  ':unit+'  •  ')+
  (150000/view[2]).toFixed(0)+'%  •  '+($('snap').checked?L('Grid snap','محاذاة الشبكة'):'')+
  (cursorSnap?.kind?'  '+L(...snapLabels[cursorSnap.kind]):'')
}
function unfinishedDrawing(){
 return !!(curve||pending.length&&!['measure','ANGLE'].includes(mode))
}
function cancelDrawing(notify=false){
 clearReview()
 interactionSequence++
 const hadOperation=curve||pending.length||drag
 if(drag&&drag.type==='pan')view=drag.origin
 if(drag?.type==='piece')$('cad-preview').removeAttribute('transform')
 const pointer=drag?.pointer
 drag=null
 if(pointer!==undefined&&svg?.hasPointerCapture(pointer))svg.releasePointerCapture(pointer)
 curve=null;cadAction=null;pending=[];pointRedo=[];previewPoint=undefined;cursorSnap=null
 closeCadContext()
 editorMessage=notify&&hadOperation?L('Operation cancelled','أُلغيت العملية'):''
 if(page==='editor'&&$('cad')){
  if(hadOperation){updateViewport();refreshCoordinates()}
  paintPreview()
  updateHint()
 }
}
function tool(k){
 cancelDrawing()
 mode=k
 if($('move-offset'))$('move-offset').hidden=k!=='pan'
 document.querySelectorAll('[data-tool]').forEach(b=>{
  const selected=b.dataset.tool===mode
  b.classList.toggle('on',selected)
  b.setAttribute('aria-pressed',selected)
 })
 updateHint()
 paint()
}
function layerChanged(){
 if(curve&&!ringVisible(curve[0]))cancelDrawing(true)
 paint()
 refreshCoordinates()
}
function finishHole(atStart=false){
 if(mode!=='HOLE'||!canEdit())return
 if(pending.length<3)return feedback(L('A cutout needs at least three points.', 'تحتاج الفتحة إلى ثلاث نقاط على الأقل.'))
 const points=pending
 if(atStart)tool('move')
 else cancelDrawing()
 change(()=>part.paths.push(linesFor(points)))
}
function transform(fn,flip=false){
 cancelDrawing()
 change(()=>{
  for(const ring of part.paths)for(const node of ring){
   for(const k of ['p','c','d','e'])if(node[k])node[k]=fn(node[k])
   if(flip&&node.b)node.b=-node.b
   delete node.parent
  }
  part.rings=part.rings.map(ring=>ring.map(fn))
  part.lines=part.lines.map(([k,p])=>[k,p.map(fn)])
  part.edge_allowances=part.edge_allowances.map(e=>({...e,a:fn(e.a),b:fn(e.b)}))
  for(const entity of part.construction||[])transformConstruction(entity,fn,flip)
 })
}
function rotate(){let [x,y,u,v]=box();transform(([a,b])=>[(x+u+y+v)/2-b,(y+v-x-u)/2+a])}
function mirror(){let [x,,u]=box();transform(([a,b])=>[x+u-a,b],true)}
async function refit(){
 if(!canEdit())return
 const a=part,current=revision,t=inputLength('tol')
 cancelDrawing()
 const interaction=interactionSequence
 const result=await api('reconstruct',{id:a.id,t,preview:true})
 const valid=()=>page==='editor'&&a===part&&current===revision&&interaction===interactionSequence&&!drag&&!saving&&a.version===result.version
 const stale=L('The editor changed. Run refit again.', 'تغيّر المحرر. أعد التقريب.')
 if(!valid())return toast(stale)
 const dialog=document.createElement('dialog')
 dialog.id='fit-review'
 const model=result.model
 const changed=result.deviation>t||model.rings.length!==a.rings.length
 const count=paths=>paths.reduce((n,r)=>n+r.length,0)
 const bounds=[Infinity,Infinity,-Infinity,-Infinity]
 for(const ring of [a.rings[0],model.rings[0]])for(const [x,y] of ring){
  bounds[0]=Math.min(bounds[0],x);bounds[1]=Math.min(bounds[1],y)
  bounds[2]=Math.max(bounds[2],x);bounds[3]=Math.max(bounds[3],y)
 }
 const [x,y,u,v]=bounds,pad=Math.max(u-x,v-y)*.04
 const draw=(rings,color)=>rings.map(r=>`<polygon fill="none" stroke="${color}" stroke-width="2" vector-effect="non-scaling-stroke" points="${r.join(' ')}"/>`).join('')
 dialog.innerHTML=`<h3>${L('Check boundary replacement','راجع استبدال الحدود')}</h3>
 <p>${L('Orange: current. Teal: proposed from source. This replaces your boundary edits.','البرتقالي الرسم الحالي والأخضر المقترح من الأصل. سيحل محل تعديلات الحدود.')}</p>
 <svg style="background:#172327;width:100%;height:32vh" viewBox="${x-pad} ${y-pad} ${u-x+2*pad} ${v-y+2*pad}">${draw(a.rings,'#ffb55a')}${draw(model.rings,'#20dab7')}</svg>
 <p>${L('Nodes','النقاط')} <bdi>${count(a.paths)} → ${count(model.paths)}</bdi> · ${L('Holes','الفتحات')} <bdi>${a.rings.length-1} → ${model.rings.length-1}</bdi></p>
 <p>${L('New dimensions','المقاسات المقترحة')} <bdi>${displayLength(result.width,4)} × ${displayLength(result.height,4)} ${documentUnit()}</bdi></p>
 <p>${L('Sampled deviation from current drawing','انحراف العينة عن الرسم الحالي')} ${displayLength(result.deviation,4)} ${documentUnit()}</p>
 ${changed?`<label><input id="fit-confirm" type="checkbox">${L('Change exceeds tolerance or alters hole count. I accept replacement.','التغيير يتجاوز الحد أو يغيّر عدد الفتحات. أوافق على الاستبدال.')}</label>`:''}
 <button id="fit-back">${L('Cancel','إلغاء')}</button><button id="fit-apply" ${changed?'disabled':''}>${L('Apply preview','تطبيق المعاينة')}</button>`
 dialog.style.maxWidth='min(500px,90vw)'
 document.body.append(dialog)
 dialog.onclose=()=>dialog.remove()
 $('fit-back').onclick=()=>dialog.close()
 if(changed)$('fit-confirm').onchange=e=>$('fit-apply').disabled=!e.target.checked
 $('fit-apply').onclick=()=>{
  dialog.close()
  if(!valid())return toast(stale)
  change(()=>{Object.assign(part,model);part.tolerance=t})
 }
 dialog.showModal()
}
const differs=(a,b,keys)=>keys.some(k=>JSON.stringify(a[k])!==JSON.stringify(b[k]))
function canEdit(){
 if(!saving)return true
 feedback(L('Wait for the current save to finish.', 'انتظر اكتمال الحفظ الحالي.'))
 return false
}
function refreshInspector(){
 if(!$('cad'))return
 $('name').value=part.name
 $('tol').value=part.tolerance/factor()
 $('seam-width').value=(part.offset||0)/factor()
 paint()
 updateHint()
}
function historyStep(from,to){
 if((pending.length||pointRedo.length)&&!["ANGLE","measure"].includes(mode)){
  if(!canEdit())return
  const [src,dst]=from===undo?[pending,pointRedo]:[pointRedo,pending]
  if(src.length)dst.push(src.pop())
  cursorSnap=null;previewPoint=undefined;paint();updateHint();return
 }
 if((!from.length&&!from.initialDraft)||!canEdit())return
 if(from===undo&&!from.length&&from.initialDraft){
  const initial=from.initialDraft,saved=part,later=redo
  openPart(copy(initial),true)
  tool('draft')
  redo=[...later,{initial,saved}]
  feedback(L('Blank drawing. Saved copy remains in Library. Redo to reopen.','رسم فارغ. النسخة المحفوظة باقية بالمكتبة. استخدم الإعادة لفتحها.'))
  return
 }
 if(from===redo&&from.at(-1).initial){
  const {initial,saved}=from.pop(),later=from
  openPart(saved,true)
  undo.initialDraft=initial
  redo=later
  return
 }
 cancelDrawing()
 const current=part
 const next=copy(from.at(-1))
 next.version=current.version
 if(differs(current,next,editableGeometry)){next.reviewed=false;next.physical={}}
 else{next.reviewed=current.reviewed;next.physical=current.physical}
 part=next
 selection.clear()
 cadSelected=null
 refreshInspector()
 save(current,()=>{
  from.pop()
  to.push(current)
 })
}
function change(fn,before=copy(part)){
 clearReview()
 if(!canEdit())return
 fn()
 const geometry=differs(part,before,editableGeometry)
 if(geometry&&differs(part,before,['paths'])&&!differs(part,before,['rules']))part.rules=[]
 if(!geometry&&part.name===before.name&&!differs(part,before,['dimensions','rules']))return
 if(geometry)for(const d of part.dimensions||[]){
  const old=before.paths[d.r],now=part.paths[d.r]
  if(!old||!now||old.length!==now.length||old.filter((n,i)=>dist(n.p,now[i].p)>0).length>1)d.stale=true
 }
 if(geometry){part.reviewed=false;part.physical={};selection.clear();allConstruction=false}
 paint()
 save(before,()=>{
  undo.push(before)
  if(undo.length>40){undo.shift();delete undo.initialDraft}
  redo=[]
 })
}
function save(before,accepted){
 const current=part
 const payload=copy(current)
 payload.expected_version=before.version
 revision++
 saving=true
 // Keep the next numeric command out of canEdit's rejection window.
 const commands=document.querySelectorAll('#cad-input button:not(:disabled),#cad-start:not(:disabled),#cad-finish:not(:disabled)')
 for(const button of commands)button.disabled=true
 $('saved').textContent=L('Checking…','جاري الفحص')
 chain=chain.then(async()=>{
  try{
   if(!current.practice&&before.linked_marks){
    const {marks}=await api('change-preview',{id:current.id,expected_version:before.version,paths:current.paths})
    const labels=marks.map(m=>m.code+(m.changed?L(' (edge changed)',' (تغيّر الضلع)'):''))
    if(marks.length&&!confirm(L('Saving invalidates these seam references. Continue?','الحفظ يستلزم مراجعة هذه الروابط. متابعة؟')+'\n'+labels.join(', '))){
     throw Error(L('Cancelled. References kept.','أُلغي التعديل واحتُفظ بالروابط.'))
    }
   }
   const result=await api(current.practice?'practice':'save',payload)
   if(current.practice)result.version=before.version+1
   Object.assign(current,result)
   current.linked_marks=false
   accepted()
   if($('saved'))$('saved').textContent=current.practice?L('Practice edit · temporary','تعديل تدريب مؤقت'):L('Saved','محفوظ')+' · v'+result.version
  }catch(error){
   part=before
   selection.clear()
   cadSelected=null
   if($('saved'))$('saved').textContent=L('Edit rejected. Previous revision kept.', 'رُفض التعديل. بقيت النسخة السابقة.')
   toast(error.message)
  }finally{
   saving=false
   for(const button of commands)button.disabled=false
   refreshInspector()
  }
 })
}
function rawPoint(e){
 const p=new DOMPoint(e.clientX,e.clientY).matrixTransform(svg.getScreenCTM().inverse())
 return [p.x,p.y]
}
function inputPoint(point){
 return resolveSnap(point).p
}
function editPoint(p){
 if(!pointTools.includes(mode))return
 if(mode==='measure'&&pending.length===2||mode==='ANGLE'&&pending.length===3)pending=[]
 if(mode==='ALIGN'){
  const size=inputLength('align-size')
  if(!Number.isFinite(size)||size<.1||size>100)return feedback(L('Mark size','حجم العلامة')+' '+displayLength(.1,4)+' – '+displayLength(100)+' '+documentUnit())
  const [x,y]=p,h=size/2
  return change(()=>part.lines.push(['ALIGN',[[x-h,y],[x+h,y]]],['ALIGN',[[x,y-h],[x,y+h]]]))
 }
 if(pending.length&&dist(p,pending.at(-1))<1e-8){
  feedback(L('Choose a different point.', 'اختر نقطة مختلفة.'))
  return
 }
 clearReview()
 pointRedo=[]
 pending.push(p)
 editorMessage=''
 if(mode==='ANGLE'&&pending.length===3){
  const [a,b,c]=pending,u=a.map((x,i)=>x-b[i]),v=c.map((x,i)=>x-b[i])
  const deg=Math.atan2(Math.abs(u[0]*v[1]-u[1]*v[0]),u[0]*v[0]+u[1]*v[1])*180/Math.PI
  editorMessage=L('Included angle','الزاوية المحصورة')+' '+deg.toFixed(2)+'°'
 }
 if(pending.length===2&&mode==='CIRCLE_HOLE'){
  const shape=drawingShape('circle',pending)
  cancelDrawing()
  return change(()=>part.paths.push(shape.nodes))
 }
 if(pending.length===2&&!['HOLE','ANGLE'].includes(mode)){
  const [a,b]=pending
  if(mode==='measure'){
   const x=b[0]-a[0],y=b[1]-a[1]
   editorMessage=`${displayLength(Math.hypot(x,y))} ${documentUnit()} • ΔX ${displayLength(x)} • ΔY ${displayLength(y)} • ${(Math.atan2(y,x)*180/Math.PI).toFixed(2)}°`
  }else{
   const layer=mode
   pending=[]
   change(()=>part.lines.push([layer,[a,b]]))
  }
 }
 updateHint()
 paintPreview()
}
function paintPreview(point){
 const target=$('cad-preview')
 if(!target)return
 const outline=(p,d='')=>d
  ? `<path d="${d}" fill="none"/>`
  : `<polyline points="${p.join(' ')}" fill="none"/>`
 let html=outline(pending)
 if(reviewLocation)html+=`<circle id="review-location" cx="${reviewLocation[0]}" cy="${reviewLocation[1]}" r="${11*screenUnit()}" style="fill:none;stroke:#ff524a;stroke-dasharray:none"/>`
 if(pending.length&&closingPath()){
  const [x,y]=pending[0],near=cursorSnap?.kind==='start'
  const color=near?'#52ffd4':'#ffbe49'
  if(near&&pending.length>=3){
   html+=`<path d="M${pending.at(-1)}L${x},${y}" style="stroke:${color};stroke-width:3;stroke-dasharray:none" fill="none"/>`
  }
  html+=`<circle id="drawing-start" data-near="${near}" cx="${x}" cy="${y}" r="${(near?10:6)*screenUnit()}" style="stroke:#13212a;fill:${color};stroke-dasharray:none"/>`
 }
 if(cursorSnap?.kind){
  const [x,y]=cursorSnap.p
  html+=`<circle class="snap-candidate" cx="${x}" cy="${y}" r="${5*svgScale()}"/>`
 }
 if(point&&mode==='draft'&&pending.length){
  const shape=drawingShape($('cad-kind').value,[...pending,point])
  html+=shape?outline([],cadPath(shape.nodes,shape.closed)):outline([pending.at(-1),point])
 }
 if(drag?.type==='cad-node'&&drag.next){
  const entity=cadEntity({id:drag.id})
  const nodes=entity.nodes.map((n,i)=>i===drag.index?{...n,[drag.key]:drag.next}:n)
  html+=outline([],cadPath(nodes,entity.closed))
 }
 if(point&&mode==='CIRCLE_HOLE'&&pending.length===1&&dist(point,pending[0])>1e-8){
  html+=outline([],cadPath(drawingShape('circle',[pending[0],point]).nodes,true))
 }
 if(point&&curve){
  const result=edgeCandidate(point)
  if(result?.nodes){
   html+=outline([],result.nodes.map((node,i,n)=>i===0?'M'+node.p+(n[1]?pathD(node,n[1].p):''):
    i<n.length-1?pathD(node,n[i+1].p):'').join(''))
  }
 }else if(point&&pending.length&&pointTools.includes(mode)&&!(mode==='measure'&&pending.length===2||mode==='ANGLE'&&pending.length===3)){
  html+=outline([pending.at(-1),point])
  if(mode==='HOLE'&&pending.length>1)html+=outline([point,pending[0]])
 }
 if(drag?.type==='node'&&drag.next){
  const {ring,index,key,next}=drag
  const nodes=part.paths[ring],n={...nodes[index],[key]:next}
  const prev=nodes[(index+nodes.length-1)%nodes.length]
  const end=nodes[(index+1)%nodes.length].p
  html+=outline([],key==='p'?'M'+prev.p+pathD(prev,next)+pathD(n,end):'M'+n.p+pathD(n,end))
  html+=`<circle cx="${next[0]}" cy="${next[1]}" r="${4*svgScale()}"/>`
 }
 if(drag?.type==='box'&&drag.next){
  const [x,y]=drag.start,[u,v]=drag.next
  html+=`<rect x="${Math.min(x,u)}" y="${Math.min(y,v)}" width="${Math.abs(x-u)}" height="${Math.abs(y-v)}" fill="none"/>`
 }
 target.innerHTML=html
}
function updateSelection(hit,add){
 allConstruction=false
 const key=hit.ring!==undefined&&hit.seg!==undefined?`${hit.ring}/${hit.seg}`:undefined
 if(!add)selection.clear()
 if(key){
  if(selection.has(key))selection.delete(key)
  else selection.add(key)
 }
 paint()
}
function crossesBox(hit,bounds,rect){
 const l=rect.x,t=rect.y,r=l+rect.width,b=t+rect.height
 if(bounds.x>r||bounds.y>b||bounds.x+bounds.width<l||bounds.y+bounds.height<t)return false
 const ring=part.paths[+hit.dataset.ring],i=+hit.dataset.seg,n=ring[i],q=ring[(i+1)%ring.length].p
 const inside=([x,y])=>x>=l&&x<=r&&y>=t&&y<=b
 if(inside(n.p)||inside(q))return true
 if(n.k==='L'){
  const corners=[[l,t],[r,t],[r,b],[l,b]]
  return corners.some((p,k)=>segmentIntersection(n.p,q,p,corners[(k+1)%4]))
 }
 // The subarc cannot leave a disc of half its length around its midpoint.
 const tolerance=screenUnit()/4
 function visit(start,end,depth){
  const mid=(start+end)/2,radius=(end-start)/2
  const {x,y}=hit.getPointAtLength(mid)
  const distance=Math.hypot(Math.max(l-x,0,x-r),Math.max(t-y,0,y-b))
  if(distance>radius)return false
  if(distance<=tolerance)return true
  return depth<18&&(visit(start,mid,depth+1)||visit(mid,end,depth+1))
 }
 return visit(0,hit.getTotalLength(),0)
}
function finishBox(gesture){
 allConstruction=false
 if(!gesture.add)selection.clear()
 if(gesture.next){
  const rect=svg.createSVGRect()
  rect.x=Math.min(gesture.start[0],gesture.next[0])
  rect.y=Math.min(gesture.start[1],gesture.next[1])
  rect.width=Math.abs(gesture.start[0]-gesture.next[0])
  rect.height=Math.abs(gesture.start[1]-gesture.next[1])
  const inside=point=>point.every((v,i)=>v>=Math.min(gesture.start[i],gesture.next[i])&&
                                         v<=Math.max(gesture.start[i],gesture.next[i]))
  for(const hit of svg.querySelectorAll('[data-seg]')){
   const bounds=hit.getBBox()
   if((inside([bounds.x,bounds.y])&&inside([bounds.x+bounds.width,bounds.y+bounds.height]))||
      crossesBox(hit,bounds,rect)){
    const key=`${hit.dataset.ring}/${hit.dataset.seg}`
    if(gesture.add&&selection.has(key))selection.delete(key)
    else selection.add(key)
   }
  }
 }
 paint()
}
// Each shared endpoint moves once. Keep tangent vectors on adjacent cubics.
function edgeMovePlan(){
 if(!selection.size||selection.size===part.paths.reduce((n,r)=>n+r.length,0))return null
 if(part.edge_allowances?.length)throw Error(L('Review or remove individual allowances before moving edges.','راجع أو أزل البدلات الفردية قبل تحريك الأضلاع.'))
 const plan=[]
 part.paths.forEach((ring,r)=>{
  const selected=i=>selection.has(r+'/'+((i+ring.length)%ring.length))
  ring.forEach((node,i)=>{
   const start=selected(i)||selected(i-1),end=selected(i)||selected(i+1)
   if(!start&&!end)return
   if(!ringVisible(r))throw Error(L('Show all selected layers first.','أظهر طبقات التحديد أولًا.'))
   if(start!==end&&['A','B'].includes(node.k))throw Error(L('Include the adjoining arc or spline to preserve it.','ضم القوس أو المنحنى المجاور للتحديد للحفاظ عليه.'))
   plan.push({ring,i,start,end})
  })
 })
 if(!plan.length)throw Error(L('Select the edges again.','أعد تحديد الأضلاع.'))
 return plan
}
function movedSpan({ring,i,start,end},delta){
 const shift=p=>p.map((v,j)=>v+delta[j])
 const node={...ring[i]},q=ring[(i+1)%ring.length].p
 if(start)for(const k of ['p','c'])if(node[k])node[k]=shift(node[k])
 if(end)for(const k of ['d','e'])if(node[k])node[k]=shift(node[k])
 delete node.parent
 return [node,end?shift(q):q]
}
function shiftPattern(dx,dy){
 if(![dx,dy].every(Number.isFinite)||!Math.hypot(dx,dy))return feedback(L('Enter a non-zero offset','أدخل إزاحة غير صفرية'))
 let plan
 try{plan=edgeMovePlan()}catch(e){return feedback(e.message)}
 if(!plan)return transform(([x,y])=>[x+dx,y+dy])
 const updates=plan.map(step=>movedSpan(step,[dx,dy])[0])
 change(()=>plan.forEach(({ring,i},k)=>ring[i]=updates[k]))
}
function bind(){
 let lastHit
 svg.addEventListener('wheel',e=>{
  e.preventDefault()
  if(drag||!e.deltaY)return
  const [x,y]=rawPoint(e),scale=e.deltaY>0?1.2:1/1.2
  const limit=Math.max(6000,4*(part.calibration?.board?.width||0))
  if(view[2]*scale<1||view[2]*scale>limit)return
  view=[x+(view[0]-x)*scale,y+(view[1]-y)*scale,view[2]*scale,view[3]*scale]
  updateViewport()
  if(pending.length&&closingPath()){
   cursorSnap=resolveSnap([x,y])
   previewPoint=cursorSnap.p
  }
  paintPreview(previewPoint)
  refreshCoordinates([x,y])
 },{passive:false})
 svg.oncontextmenu=e=>{
  e.preventDefault()
  if(drag)return
  const menu=$('cad-context'),bounds=svg.getBoundingClientRect()
  menu.hidden=false
  menu.style.left=Math.max(0,Math.min(e.clientX-bounds.left,bounds.width-menu.offsetWidth))+'px'
  menu.style.top=Math.max(0,Math.min(e.clientY-bounds.top,bounds.height-menu.offsetHeight))+'px'
  $('cad-cancel').focus()
 }
 svg.onpointerdown=e=>{
  if(!e.isPrimary||drag||![0,1].includes(e.button))return
  closeCadContext()
  interactionSequence++
  if(e.button===0)svg.focus({preventScroll:true})
  if(e.button===0&&!temporaryPan&&mode==='pan'&&e.target.dataset.seg!==undefined&&canEdit()){
   const hit=e.target.dataset
   if(selection.size&&!selection.has(hit.ring+'/'+hit.seg))return feedback(L('Drag a selected edge or clear the selection first.','اسحب ضلعًا محددًا أو ألغِ التحديد أولًا.'))
   let plan
   try{plan=edgeMovePlan()}catch(error){return feedback(error.message)}
   drag={type:'piece',plan,pointer:e.pointerId,start:rawPoint(e),client:[e.clientX,e.clientY]}
  }else if(e.button===1||mode==='pan'||temporaryPan){
   e.preventDefault()
   drag={type:'pan',pointer:e.pointerId,start:rawPoint(e),origin:view.slice()}
  }else if(!canEdit())return
  else if(mode==='move'||mode==='select'){
   const hit=e.target.dataset
   if(hit.cadId!==undefined){
    if(hit.cadKey){
     const id=hit.cadId,index=+hit.cadSegment,key=hit.cadKey
     drag={type:'cad-node',pointer:e.pointerId,id,index,key,start:rawPoint(e),
           original:cadEntity({id}).nodes[index][key].slice(),client:[e.clientX,e.clientY]}
    }else constructionSelection(hit)
   }else if(hit.node!==undefined){
    const ring=+hit.ring,index=+hit.node,key=hit.key
    drag={type:'node',pointer:e.pointerId,ring,index,key,start:rawPoint(e),
          original:part.paths[ring][index][key].slice(),client:[e.clientX,e.clientY]}
   }else if(hit.seg!==undefined){
    const key=hit.ring+'/'+hit.seg
    if(mode==='select'&&!e.shiftKey&&lastHit?.key===key&&e.timeStamp-lastHit.time<400&&dist([e.clientX,e.clientY],lastHit.point)<5){
     part.paths.forEach((r,i)=>{if(ringVisible(i))r.forEach((_,j)=>selection.add(i+'/'+j))})
     lastHit=null
     paint()
    }else{
     lastHit=mode==='select'&&!e.shiftKey?{key,time:e.timeStamp,point:[e.clientX,e.clientY]}:null
     updateSelection(hit,e.shiftKey)
    }
   }
   else drag={type:'box',pointer:e.pointerId,start:rawPoint(e),add:e.shiftKey}
  }else{
   // Only a completed primary click reaches tool dispatch.
   drag={type:'click',pointer:e.pointerId,mode,hit:{...e.target.dataset},client:[e.clientX,e.clientY]}
  }
  if(drag)svg.setPointerCapture(e.pointerId)
 }
 svg.onpointermove=e=>{
  if(!e.isPrimary||drag&&e.pointerId!==drag.pointer)return
  const raw=rawPoint(e)
  if(drag?.type==='piece'){
   drag.delta=raw.map((v,i)=>v-drag.start[i])
   if(drag.plan){
    $('cad-preview').innerHTML=drag.plan.map(step=>{
     const [n,q]=movedSpan(step,drag.delta)
     return `<path class="moving-outline" d="M${n.p}${pathD(n,q)}" fill="none"/>`
    }).join('')
    return
   }
   $('cad-preview').setAttribute('transform','translate('+drag.delta+')')
   if(!$('cad-preview').querySelector('.moving-outline')){
    $('cad-preview').innerHTML=Array.from(svg.querySelectorAll('[data-seg]'),hit=>`<path class="moving-outline" d="${hit.getAttribute('d')}" fill="none"/>`).join('')
   }
   return
  }
  if(drag?.type==='pan'){
   refreshCoordinates(raw)
   view[0]+=drag.start[0]-raw[0]
   view[1]+=drag.start[1]-raw[1]
   updateViewport()
   updateRulerPointer(rawPoint(e))
   return
  }
  if(['node','cad-node'].includes(drag?.type)){
   // Keep the grab offset and avoid a snap on a click or pointer jitter.
   if(dist(drag.client,[e.clientX,e.clientY])>=2){
    drag.next=inputPoint(raw.map((v,i)=>v+drag.original[i]-drag.start[i]))
   }else drag.next=undefined
  }
  if(drag?.type==='box')drag.next=raw
  cursorSnap=pending.length&&mode==="draft"||pending.length&&closingPath()||$('precision-snap').value||$('nodeSnap').checked||$('snap').checked||$('precision-ortho').checked||$('guide-snap').checked
   ? resolveSnap(raw):null
  if(curve||pending.length)previewPoint=cursorSnap?.p||raw
  refreshCoordinates(cursorSnap?.p||raw)
  if((drag||curve||pending.length||cursorSnap)&&!previewFrame)previewFrame=requestAnimationFrame(()=>{
   previewFrame=0
   if($('cad')===svg)paintPreview(previewPoint)
  })
 }
 svg.onpointerleave=()=>{
  if(!drag){previewPoint=undefined;cursorSnap=null;paintPreview();updateRulerPointer()}
 }
 svg.onpointerup=e=>{
  if(e.pointerId!==drag?.pointer)return
  const gesture=drag
  drag=null
  previewPoint=undefined
  if(gesture.type==='node'&&gesture.next&&dist(gesture.original,gesture.next)>1e-8&&canEdit()){
   change(()=>part.paths[gesture.ring][gesture.index][gesture.key]=gesture.next)
  }
  if(gesture.type==='cad-node'&&gesture.next&&dist(gesture.original,gesture.next)>1e-8&&canEdit()){
   change(()=>cadEntity({id:gesture.id}).nodes[gesture.index][gesture.key]=gesture.next)
  }
  if(gesture.type==='piece'){
   $('cad-preview').removeAttribute('transform')
   if(gesture.delta&&dist(gesture.client,[e.clientX,e.clientY])>=2)shiftPattern(...gesture.delta)
  }
  if(gesture.type==='box')finishBox(gesture)
  if(gesture.type==='click'&&gesture.mode===mode&&dist(gesture.client,[e.clientX,e.clientY])<5){
   const snap=resolveSnap(rawPoint(e))
   if(snap.kind==='start'){
    if(mode==='HOLE')finishHole(true)
    else finishConstruction(true)
    return
   }
   const p=snap.p
   if(mode==='draft')addConstructionPoint(p)
   else if(pointTools.includes(mode))editPoint(p)
   else segmentClick(gesture.hit,p)
  }
  paintPreview()
 }
 svg.onpointercancel=svg.onlostpointercapture=e=>{
  if(e.pointerId===drag?.pointer)cancelDrawing(true)
 }
}
window.addEventListener('resize',()=>{
 if(page!=='editor'||!svg?.isConnected)return
 updateViewport()
 showDocuments()
 paintPreview(previewPoint)
})
window.addEventListener('beforeunload',e=>{
 if(saving||parked.some(s=>s.pending.length||s.curve)||unfinishedDrawing()||part?.scratch&&part.plannedSize){e.preventDefault();e.returnValue=''}
})

let suspendedEditor,reviewLocation
function allowReplacement(){
 return !(unfinishedDrawing()||part?.scratch&&part.plannedSize)||confirm(L('Discard the unfinished drawing and open another pattern?',
  'الرسم الحالي غير مكتمل. هل تريد تركه وفتح اسطمبة أخرى؟'))
}
function suspendEditor(){
 if(!svg?.isConnected||part?.practice)return
 suspendedEditor={drawing:part,node:svg.closest('.studio')}
 temporaryPan=false
 cursorSnap=null
 previewPoint=undefined
}
function resumeEditor(){
 const state=suspendedEditor
 suspendedEditor=null
 if(!state||state.drawing!==part)return editor()
 shell('')
 document.querySelector('main .content').append(state.node)
 updateViewport()
 showDocuments()
 paint()
 updateHint()
 refreshCoordinates()
}
function clearReview(){
 reviewLocation=null
 if($('drawing-review'))$('drawing-review').hidden=true
}
async function reviewDrawing(){
 await chain
 const panel=$('drawing-review')
 if(!panel)return
 const drawing=part,points=JSON.stringify(pending)
 const show=text=>{
  if(!panel.isConnected||drawing!==part||points!==JSON.stringify(pending))return
  panel.hidden=false
  $('review-text').textContent=text
  panel.scrollIntoView({block:'nearest'})
 }
 clearReview()
 try{
  if(unfinishedDrawing()||part.scratch){
   if(closingPath()&&pending.length>=3){
    const check=await api('review-drawing',{points:pending})
    if(!panel.isConnected||drawing!==part||points!==JSON.stringify(pending))return
    if(check.invalid){
     reviewLocation=check.location
     paintPreview()
     return show(L('Invalid geometry. Edges cross or overlap. Correct the marked area before closing.',
      'الأضلاع تتقاطع أو تتداخل. راجع موضع التقاطع ورتّب النقاط قبل الإغلاق.'))
    }
   }
   return show(L('Unfinished drawing. Complete the points and click the start or Finish drawing before saving.',
    'الرسم مفتوح. أكمل النقاط ثم اضغط نقطة البداية أو «إنهاء الرسم» قبل الحفظ.'))
  }
  const result=await api('review-drawing',{id:part.id,version:part.version})
  const lines=[L('Closed outline · no invalid intersections','حدود مغلقة · لا توجد تقاطعات خاطئة'),
   L('Valid holes','فتحات سليمة')+' · '+(part.rings.length-1)]
  if(part.calibration?.components?.exterior_only)lines.unshift(exteriorNotice())
  if(part.offset||part.edge_allowances?.length)lines.push(L('Seam geometry valid','هندسة بدل الخياطة سليمة'))
  lines.push(documentUnit()==='px'?L('Saved draft · sizes unknown','مسودة محفوظة · المقاسات غير محددة'):
   L('Saved · dimensions set','محفوظة · المقاسات محددة'))
  lines.push(result.blocked?result.blocked.split(' / ')[ar?1:0]||result.blocked:
   L('Digital export allowed. Check physical measurements separately.','التصدير الرقمي متاح. تحقّق من القياسات الفعلية بشكل مستقل.'))
  show(lines.join('\n'))
  if(panel.isConnected&&drawing===part&&documentUnit()!=="px"&&!part.reviewed){
   const button=document.createElement("button")
   button.textContent=L("Approve outline and check export eligibility","اعتماد الاسطمبة وتجهيزها للتصدير")
   button.onclick=approveOutline
   $("review-text").append(document.createElement("br"),button)
  }
 }catch(error){show(error.message)}
}

async function previewAllowance(){
 const drawing=part, dialog=document.createElement('dialog')
 const scale=factor()
 dialog.innerHTML=`<form method="dialog">
 <label>${L('Allowance','بدل الخياطة')} · ${unitLabel()}<input type="number" min="0" step="any" value="${Math.abs(part.offset||0)/scale}"></label>
 <select><option value="1">${L('Outside','للخارج')}</option><option value="-1" ${part.offset<0?'selected':''}>${L('Inside','للداخل')}</option></select>
 <p>${L('Original in grey · offset in teal. Check acute corners for clipped tips.','الأصل رمادي والبدل أخضر. راجع الزوايا شديدة الحدة فقد تُقص أطرافها.')}</p>
 <svg width="340" height="220"></svg><p role="alert"></p>
 <button value="apply">${L('Apply','تطبيق')}</button><button value="remove" formnovalidate>${L('Remove','حذف البدل')}</button><button formnovalidate>${L('Cancel','إلغاء')}</button></form>`
 document.body.append(dialog)
 const find=s=>dialog.querySelector(s)
 let ticket=0,width
 async function preview(){
  const request=++ticket
  find('button').disabled=true
  find('svg').replaceChildren()
  try{
   width=find('input').valueAsNumber*scale*Number(find('select').value)
   if(!width||Math.abs(width)>100)throw Error(L('Choose up to 100 mm','اختر قيمة حتى ١٠٠ مم'))
   const {rings,metrics}=await api('practice',{paths:drawing.paths,offset:width})
   if(request!==ticket)return
   find('svg').innerHTML=[rings,metrics.seams].map((group,i)=>group.map(r=>`<polygon points="${r.join(' ')}" fill="none" stroke="${i?'#009d91':'#888'}" vector-effect="non-scaling-stroke" stroke-width="2"/>`).join('')).join('')
   const b=find('svg').getBBox()
   find('svg').setAttribute('viewBox',[b.x-2,b.y-2,b.width+4,b.height+4].join(' '))
   find('button').disabled=false
   find('p[role]').textContent=''
  }catch(e){if(request===ticket)find('p[role]').textContent=e.message}
 }
 dialog.oninput=preview
 dialog.onclose=()=>{
  dialog.remove()
  if(part===drawing&&['apply','remove'].includes(dialog.returnValue))change(()=>part.offset=dialog.returnValue==='remove'?0:width)
 }
 dialog.showModal()
 preview()
}
