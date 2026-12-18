const calibrationChoices={
 aruco:['ArUco board','لوحة أروكو'],grid:['Cutting-mat grid','شبكة لوح القص'],
 manual:['Measured points or rectangle','نقاط مقاسة أو مستطيل'],
 scale:['Scale only · already rectified','تغيير المقياس فقط · صورة مصححة'],
 free:['Free image · pixels','صورة حرة · بالبكسل']
}
const methodName=id=>L(...(calibrationChoices[id]||calibrationChoices.aruco))
const methodOptions=(items=Object.keys(calibrationChoices))=>items.map(id=>
 `<option value="${id}">${methodName(id)}</option>`).join('')
let importErrors=[]

function jobAlternatives(id,job){
 const button=(text,call)=>`<button onclick="${call}">${text}</button>`
 if(job.state==='references'){
  if(job.method==='free')return button(L('Trace outline in pixels','تتبّع الحد بالبكسل'),`tracePixel('${id}')`)
  return button(L('Place calibration references','ضع نقاط المعايرة'),`imageCalibration('${id}')`)
 }
 if(job.state!=='error')return ''
 return Object.keys(calibrationChoices).map(method=>
  button(methodName(method),`prepareReferences('${id}','${method}')`)).join('')+
  button(L('Manual pixel tracing','تتبّع يدوي بالبكسل'),`prepareReferences('${id}','free',true)`)
}
async function prepareReferences(job,method,manual=false){
 await api('prepare-references',{job,method,manual})
 go('process')
}
async function recalibrateDraft(id,method){
 await api('recalibrate-draft',{id,method})
 go('process')
}
async function tracePixel(job){
 const j=(await (await fetch('/jobs')).json())[job]
 if(!j||j.state!=='references')return toast(L('Wait for the source image.','انتظر الصورة الأصلية.'))
 cancelDrawing()
 part={scratch:true,pixelJob:job,job,name:L('Pixel draft','مسودة بالبكسل'),rings:[],paths:[],lines:[],construction:[],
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
 <button id="ref-submit" class="primary">${L('Calibrate and extract','عاير واستخرج')}</button>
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
  try{await api('digitize-references',{job,method,references:refs});go('process')}
  catch(error){$('ref-message').textContent=error.message}
 }
}
