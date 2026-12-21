const calibrationChoices={
 dimensions:['Manual sizes','مقاسات يدوية'],
 aruco:['ArUco board','لوح التصوير بعلامات أروكو'],grid:['Cutting-mat grid','شبكة لوح القص'],
 manual:['Measured points or rectangle','نقاط مقاسة أو مستطيل'],
 scale:['Scale only · already rectified','تغيير المقياس فقط · صورة مصححة'],
 free:['Extract without scale','استخراج دون تحديد المقاسات']
}
const methodName=id=>L(...(calibrationChoices[id]||calibrationChoices.aruco))
const methodOptions=(items=Object.keys(calibrationChoices).filter(k=>k!=='dimensions'))=>items.map(id=>
 `<option value="${id}">${methodName(id)}</option>`).join('')
let importErrors=[]

function jobAlternatives(id,job){
 const button=(text,call)=>`<button onclick="${call}">${text}</button>`
 if(job.state==='references'){
  if(job.method==='free')return button(L('Trace outline in pixels','رسم فوق الصورة'),`tracePixel('${id}')`)
  return button(L('Place calibration references','ضع نقاط ضبط المقاسات'),`imageCalibration('${id}')`)
 }
 if(job.state!=='error')return ''
 return button(L('Retry','إعادة المحاولة'),`handleAttempt('retry-photo','${id}')`)+
  button(L('Dismiss','إلغاء المحاولة'),`handleAttempt('dismiss-failures','${id}')`)+
  Object.keys(calibrationChoices).filter(k=>k!=='dimensions').map(method=>
  button(methodName(method),`prepareReferences('${id}','${method}')`)).join('')+
  button(L('Manual pixel tracing','رسم يدوي فوق الصورة'),`prepareReferences('${id}','free',true)`)
}
async function prepareReferences(job,method,manual=false){
 if(manual&&!allowReplacement())return
 const result=await api('prepare-references',{job,method,manual})
 if(manual){
  const queue=$('queue')
  for(let i=0;i<100&&queue&&$('queue')===queue;i++){
   const state=(await (await fetch('/jobs')).json())[result.job]
   if(state?.state==='references'&&$('queue')===queue)return tracePixel(result.job,true)
   if(state?.state==='error')break
   await new Promise(resolve=>setTimeout(resolve,150))
  }
  if($('queue')!==queue)return
 }
 go('process')
}
async function recalibrateDraft(id,method){
 await api('recalibrate-draft',{id,method})
 go('process')
}
async function tracePixel(job,confirmed=false){
 clearInterval(poll)
 if(!confirmed&&!allowReplacement())return
 const j=(await (await fetch('/jobs')).json())[job]
 if(!j||j.state!=='references')return toast(L('Wait for the source image.','انتظر الصورة الأصلية.'))
 cancelDrawing()
 undo=[];redo=[];selection.clear();cadSelected=null;suspendedEditor=null
 part={scratch:true,pixelJob:job,draftSource:j.source,job,name:L('Pixel draft','اسطمبة لم تُحدد مقاساتها بعد'),rings:[],paths:[],lines:[],construction:[],
  edge_allowances:[],tolerance:1,offset:0,metrics:{width:j.width,height:j.height,area:0,perimeter:0,seams:[]},
  calibration:{board:{width:j.width,height:j.height},method:'free',units:'px'}}
 page='editor'
 editor()
 fitView(true)
 $('cad-kind').value='polygon'
 tool('draft')
}
async function imageCalibration(job){
 clearInterval(poll)
 const current=(await (await fetch('/jobs')).json())[job]
 if(!current||current.state!=='references')return go('process')
 const method=current.method,grid=method==='grid',scale=method==='scale',rows=[]
 const width=current.width,height=current.height
 shell(`<section class="reference-tools">
 <h2>${methodName(method)}</h2>
 <div class="row"><button onclick="go('process')">${L('Back to jobs','العودة إلى المعالجة')}</button>
 <button id="ref-reset">${L('Reset view','إعادة العرض')}</button>
 <button id="ref-remove">${L('Undo last point','حذف آخر نقطة')}</button>
 ${grid?`<button id="ref-grid">${L('Suggest grid corners','اقترح زوايا الشبكة')}</button>`:''}</div>
 <p>${L('Click the photo to place a point. Zoom with the wheel and pan with the middle button. Enter its known coordinates in the table. Mark at least two independently measured points as checks.','انقر الصورة لوضع نقطة. كبّر بالعجلة وحرّك بالزر الأوسط. أدخل إحداثياتها المعروفة في الجدول. عيّن نقطتين مستقلتين على الأقل للتحقق.')}</p>
 <div class="row">
 <label>${L('Reference units','وحدة المرجع')} <select id="ref-units"><option>mm</option><option>cm</option><option>in</option></select></label>
 ${grid?`<label>${L('Grid spacing','مسافة الشبكة')} <input id="ref-spacing" type="number" min="0" step="any"></label>`:''}
 <label>${grid?L('Grid columns','أعمدة الشبكة'):L('Workspace width','عرض المساحة')} <input id="ref-width" type="number" min="0" step="any"></label>
 <label>${grid?L('Grid rows','صفوف الشبكة'):L('Workspace height','ارتفاع المساحة')} <input id="ref-height" type="number" min="0" step="any"></label>
 ${scale?`<label><input id="ref-flat" type="checkbox"> ${L('The image is already rectified','الصورة مصححة مسبقًا')}</label>`:''}
 <label>${L('Measurement uncertainty (mm, optional)','عدم يقين القياس (مم، اختياري)')} <input id="ref-uncertainty" type="number" min="0" max="1" step="any"></label>
 <button id="ref-rectangle">${L('Assign ordered rectangle corners','عيّن زوايا المستطيل بالترتيب')}</button>
 <button id="ref-submit" class="primary">${current.settings?.parent_draft?L('Apply to existing drawing','تطبيق على الرسم الحالي'):L('Calibrate and extract','اضبط واستخرج')}</button>
 </div>
 <p id="ref-message" role="status"></p>
 <svg id="calibration-image" aria-label="${L('Reference photograph','الصورة المرجعية')}" viewBox="0 0 ${width} ${height}">
 <image href="/image/${job}" width="${width}" height="${height}"/><g id="ref-markers" pointer-events="none"></g></svg>
 <table class="ref-table"><thead><tr><th>#</th><th>${grid?'X / '+L('column','عمود'):'X'}</th><th>${grid?'Y / '+L('row','صف'):'Y'}</th><th>${L('Check','تحقق')}</th></tr></thead><tbody id="ref-rows"></tbody></table>
 </section>`)
 const photo=$('calibration-image')
 let viewBox=[0,0,width,height],pan=null
 const update=()=>photo.setAttribute('viewBox',viewBox.join(' '))
 const world=e=>new DOMPoint(e.clientX,e.clientY).matrixTransform(photo.getScreenCTM().inverse())
 function markers(){
  const factor=Math.max(viewBox[2]/photo.clientWidth,viewBox[3]/photo.clientHeight)
  $('ref-markers').innerHTML=rows.map(([x,y,,,check],i)=>
   `<circle cx="${x}" cy="${y}" r="${6*factor}" fill="${check?'#fff0aa':'#21d6b4'}"/><text x="${x+8*factor}" y="${y}" font-size="${14*factor}">${i+1}</text>`).join('')
 }
 function renderRows(){
  $('ref-rows').innerHTML=rows.map(([,,x,y,check],i)=>
   `<tr><td>${i+1}</td><td><input type="number" aria-label="X ${i+1}" value="${x??''}" step="any"></td><td><input type="number" aria-label="Y ${i+1}" value="${y??''}" step="any"></td>
   <td><input type="checkbox" aria-label="${L('Check','تحقق')} ${i+1}" ${check?'checked':''}></td></tr>`).join('')
  Array.from($('ref-rows').rows).forEach((tr,i)=>{
   const [x,y,check]=tr.querySelectorAll('input')
   x.oninput=()=>rows[i][2]=x.valueAsNumber
   y.oninput=()=>rows[i][3]=y.valueAsNumber
   check.onchange=()=>{rows[i][4]=check.checked;markers()}
  })
  markers()
 }
 photo.addEventListener('wheel',e=>{
  e.preventDefault()
  const p=world(e),factor=e.deltaY>0?1.2:1/1.2
  if(viewBox[2]*factor<width/25||viewBox[2]*factor>width*4)return
  viewBox=[p.x+(viewBox[0]-p.x)*factor,p.y+(viewBox[1]-p.y)*factor,viewBox[2]*factor,viewBox[3]*factor]
  update();markers()
 },{passive:false})
 photo.onpointerdown=e=>{
  if(e.button!==1)return
  e.preventDefault()
  pan=world(e)
  photo.setPointerCapture(e.pointerId)
 }
 photo.onpointermove=e=>{
  if(!pan)return
  const p=world(e)
  viewBox[0]+=pan.x-p.x
  viewBox[1]+=pan.y-p.y
  update()
 }
 photo.onpointerup=photo.onpointercancel=()=>pan=null
 photo.onclick=e=>{
  const p=world(e)
  if(rows.length>=40||p.x<0||p.y<0||p.x>=width||p.y>=height)return
  rows.push([p.x,p.y,null,null,false])
  renderRows()
 }
 $('ref-reset').onclick=()=>{viewBox=[0,0,width,height];update();markers()}
 $('ref-remove').onclick=()=>{rows.pop();renderRows()}
 $('ref-rectangle').onclick=()=>{
  const x=$('ref-width').valueAsNumber,y=$('ref-height').valueAsNumber
  if(rows.length<4||!(x>0&&y>0)){
   $('ref-message').textContent=L('Enter the measured workspace and place four corners in clockwise order from top left.','أدخل قياس المساحة وضع أربع زوايا بدءًا من أعلى اليسار باتجاه عقارب الساعة.')
   return
  }
  const corners=[[0,0],[x,0],[x,y],[0,y]]
  corners.forEach(([u,v],i)=>rows[i].splice(2,3,u,v,false))
  renderRows()
 }
 if(grid)$('ref-grid').onclick=async()=>{
  const {proposal}=await api('grid-proposal',{job})
  if(!proposal){
   $('ref-message').textContent=L('Grid is ambiguous. Place the intersections manually.','الشبكة غير واضحة. حدّد التقاطعات يدويًا.')
   return
  }
  if(rows.length){
   $('ref-message').textContent=L('Undo existing points before replacing them with a suggestion.','احذف النقاط الحالية قبل استبدالها بالاقتراح.')
   return
  }
  $('ref-width').value=proposal.width
  $('ref-height').value=proposal.height
  rows.push(...proposal.fit.map(point=>[...point,false]))
  $('ref-message').textContent=L('Check suggested corners. Enter the known spacing and independent checkpoints.','راجع الزوايا المقترحة وأدخل المسافة المعروفة ونقاط التحقق المستقلة.')
  renderRows()
 }
 $('ref-submit').onclick=async()=>{
  if(rows.some(row=>!row.slice(0,4).every(Number.isFinite))){
   $('ref-message').textContent=L('Enter coordinates for every point.','أدخل الإحداثيات لكل نقطة.')
   return
  }
  const w=$('ref-width').valueAsNumber,h=$('ref-height').valueAsNumber
  if(!(w>0&&h>0)||grid&&!($('ref-spacing').valueAsNumber>0)){
   $('ref-message').textContent=L('Enter positive workspace dimensions and known grid spacing if applicable.','أدخل أبعادًا موجبة ومسافة الشبكة المعروفة عند استخدامها.')
   return
  }
  const refs={width:w,height:h,units:$('ref-units').value,uncertainty_mm:$('ref-uncertainty').valueAsNumber,
   spacing:$('ref-spacing')?.valueAsNumber,already_rectified:$('ref-flat')?.checked,
   fit:rows.filter(r=>!r[4]).map(r=>r.slice(0,4)),checks:rows.filter(r=>r[4]).map(r=>r.slice(0,4))}
  try{
   const result=await api('digitize-references',{job,method,references:refs})
   if(result.id){
    openPart(result)
    feedback(L('Review the transformed outline and holes before export.','راجع الحدود والفتحات بعد ضبط المقاسات وقبل التصدير.'))
   }
   else go('process')
  }
  catch(error){$('ref-message').textContent=error.message}
 }
}

function sizeButton(a){
 if(!a.pixelJob&&!a.source)return ''
 const previous=a.calibration?.source_revision
 const revert=previous>0&&a.version===previous+1
 return `${a.calibration?.units==='mm'?`<small>${methodName(a.calibration.method)} · ${L('Check physical measurements','تحقق بقياس مستقل')}</small>`:''}
 ${revert?`<button id="undo-size" onclick="undoSize()">${L('Undo sizing','تراجع عن ضبط المقاسات')}</button>`:''}
 <button id="set-size"  onclick="sizeDialog()">${L('Set real dimensions','ضبط المقاسات الحقيقية')}</button>`
}

async function undoSize(){
 await chain
 const version=part.calibration?.source_revision
 if(!version||part.version!==version+1||!allowReplacement())return
 openPart(await api('restore-drawing',{id:part.id,version,expected_version:part.version}))
}

async function sizeDialog(initial=part.plannedSize){
 await chain
 if(unfinishedDrawing()&&!part.scratch){
  toast(L('Finish the current drawing before resizing.','أنه الرسم الحالي قبل تحديد المقاسات.'))
  return
 }
 const drawing=part
 const dialog=document.createElement('dialog')
 const scratch=!!drawing.pixelJob
 dialog.id='size-dialog'
 dialog.style.cssText='max-width:min(440px,90vw);max-height:85vh;overflow:auto;background:#233038;color:white'
 dialog.innerHTML=`<h3>${L('Set real dimensions','ضبط المقاسات الحقيقية')}</h3>
 <p>${L('Manual sizes only. Perspective and lens distortion may remain. Check before cutting.',
 'مقاسات يدوية. قد يبقى ميل الصورة أو تشوه العدسة. تحقّق قبل القص.')}</p>
 ${!scratch&&drawing.calibration.units==='px'?`<button id="two-point">${L('Use a known distance','استخدم مسافة معلومة بين نقطتين')}</button>
 <details><summary>${L('Advanced sizing','ضبط متقدم')}</summary><select id="advanced-method">${methodOptions(['grid','manual','scale'])}</select>
 <button id="advanced-start">${L('Start calibration','بدء الضبط')}</button></details>
 <section id="distance-area" hidden>
 <p>${L('Click two points on the photo, then enter their distance. Click again to reset.','اختر نقطتين على الصورة وأدخل المسافة بينهما. انقر مجددًا للبدء من جديد.')}</p>
 <svg id="distance-photo" style="width:100%;height:240px;cursor:crosshair" viewBox="0 0 ${drawing.calibration.board.width} ${drawing.calibration.board.height}">
 <image href="/original/${drawing.id}?preview=1" width="100%" height="100%" preserveAspectRatio="none"/><g id="distance-points"/></svg>
 <input id="distance-value" type="number" min="0" step="any" aria-label="${L('Known distance','المسافة المعلومة')}">
 <label><input type="checkbox" id="distance-flat">${L('Already rectified, uniform scale','الصورة مصححة المنظور ومقياسها موحد')}</label></section>`:''}
 <label>${L('Length direction','اتجاه الطول')}<select id="size-axis">
 <option value="x">${L('Horizontal length, vertical width','الطول أفقي والعرض رأسي')}</option>
 <option value="y">${L('Vertical length, horizontal width','الطول رأسي والعرض أفقي')}</option></select></label>
 <select id="size-unit"><option>cm</option><option>mm</option><option>in</option></select>
 <label>${L('Overall length','الطول الكلي الحقيقي')}<input id="size-length" type="number" step="any" min="0"></label>
 <label>${L('Overall width','العرض الكلي الحقيقي')}<input id="size-width" type="number" step="any" min="0"></label>
 <svg id="size-preview" style="width:100%;height:150px" ${scratch?'hidden':''}></svg>
 <p id="size-result"></p>
 <label id="size-warning"><input type="checkbox" id="stretch">${L('These sizes change the shape proportions. I approve this change.',
 'المقاسات دي هتغيّر نسب الشكل. أوافق على التغيير.')}</label>
 <p id="size-error" role="alert"></p>
 <button id="apply-size" class="primary">${scratch?L('Draw then preview','ارسم ثم راجع المقاسات'):L('Apply sizes','تطبيق المقاسات')}</button>
 <button id="size-cancel">${L('Cancel','إلغاء')}</button>
 <button id="size-back">${L('Back to editing','العودة إلى التعديل')}</button>`
 document.body.append(dialog)
 dialog.onclose=()=>dialog.remove()
 dialog.oncancel=event=>{if(apply.disabled&&dialog.dataset.saving)event.preventDefault()}
 dialog.showModal()
 const axis=$('size-axis'),unit=$('size-unit'),length=$('size-length'),width=$('size-width')
 const stretch=$('stretch'),apply=$('apply-size')
 unit.value=initial?.unit||preferredUnit()
 axis.value=initial?.axis||'x'
 length.value=initial?.length??''
 width.value=initial?.width??''
 let previous=unit.value
 const points=[],photo=$('distance-photo')
 const byDistance=()=>!!photo&&!$('distance-area').hidden
 if(photo){
  $('advanced-start').onclick=()=>{dialog.close();recalibrateDraft(drawing.id,$('advanced-method').value)}
  $('two-point').onclick=()=>{
   $('distance-area').hidden=byDistance()
   const active=byDistance()
   axis.disabled=length.disabled=width.disabled=active
   axis.value='x';length.value=width.value='';stretch.checked=false
   $('two-point').textContent=active?L('Use overall dimensions','استخدم الأبعاد الإجمالية'):L('Use a known distance','استخدم مسافة معلومة بين نقطتين')
   preview()
  }
  photo.onclick=e=>{
   const {x,y}=new DOMPoint(e.clientX,e.clientY).matrixTransform(photo.getScreenCTM().inverse())
   const b=drawing.calibration.board
   if(x<0||y<0||x>b.width||y>b.height)return
   if(points.length===2)points.length=0
   points.push([x,y])
   $('distance-points').innerHTML=points.map(([a,b])=>`<circle cx="${a}" cy="${b}" r="${5/photo.getScreenCTM().a}" fill="#fc4052"/>`).join('')
   preview()
  }
 }
 function preview(){
  if(byDistance()){
   const span=points.length===2?dist(...points):0
   const ratio=span>=1&&$('distance-flat').checked?$('distance-value').valueAsNumber/span:0
   length.value=ratio>0?drawing.metrics.width*ratio:''
   width.value=ratio>0?drawing.metrics.height*ratio:''
  }
  const valid=length.valueAsNumber>0&&width.valueAsNumber>0
  const [w,h]=axis.value==='x'?[length.valueAsNumber,width.valueAsNumber]:[width.valueAsNumber,length.valueAsNumber]
  const m=drawing.metrics
  const mismatch=!scratch&&valid&&Math.abs(w*m.height-h*m.width)>1e-10*Math.max(w*m.height,h*m.width)
  $('size-warning').hidden=!mismatch
  apply.disabled=!valid||mismatch&&!stretch.checked
  $('size-result').textContent=valid?`X × Y   ${w} × ${h} ${unit.value}`:''
  if(scratch)return
  const [x,y,u,v]=box()
  const ratio=valid?w/h:m.width/m.height
  const svg=$('size-preview')
  svg.setAttribute('viewBox',`-0.02 -0.02 ${ratio+.04} 1.04`)
  svg.innerHTML=`<rect width="${ratio}" height="1" fill="none" stroke="#ffda78" stroke-width="1.5" stroke-dasharray="5 3" vector-effect="non-scaling-stroke"/>`+drawing.rings.map(r=>`<polygon fill="none" stroke="#69efce" stroke-width="2" vector-effect="non-scaling-stroke"
    points="${r.map(([a,b])=>[(a-x)*ratio/(u-x),(b-y)/(v-y)]).join(' ')}"/>`).join('')
 }
 dialog.oninput=e=>{
  if(e.target!==stretch)stretch.checked=false
  if(previous!==unit.value){
   for(const field of [length,width,$('distance-value')].filter(Boolean))if(field.value)field.value=Number((field.valueAsNumber*unitFactors[previous]/unitFactors[unit.value]).toPrecision(14))
   previous=unit.value
  }
  preview()
 }
 $('size-cancel').onclick=()=>dialog.close()
 $('size-back').onclick=()=>{
  dialog.close()
  if(page!=='editor')go('editor')
 }
 apply.onclick=async()=>{
  const data={length:length.valueAsNumber,width:width.valueAsNumber,unit:unit.value,axis:axis.value,stretch:stretch.checked}
  if(byDistance())data.reference={points,length:$('distance-value').valueAsNumber,flat:$('distance-flat').checked}
  if(scratch){
   drawing.plannedSize=data
   dialog.close()
   return
  }
  dialog.dataset.saving='1'
  for(const control of dialog.querySelectorAll('button,input,select'))control.disabled=true
  try{
   const saved=await api('set-size',{...data,id:drawing.id,expected_version:drawing.version})
   dialog.close()
   openPart(saved)
   feedback(L('Manual sizes saved. Review the outline and holes.','حُفظت المقاسات اليدوية. راجع الحدود والفتحات.'))
  }catch(error){
   delete dialog.dataset.saving
   for(const control of dialog.querySelectorAll('button,input,select'))control.disabled=false
   $('size-error').textContent=error.message
   preview()
  }
 }
 preview()
}
