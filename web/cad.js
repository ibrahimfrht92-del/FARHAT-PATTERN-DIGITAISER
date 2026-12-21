// Phase D keeps editable construction in its own optional document field.
const drawingModes={
 line:['Line','خط',2],polyline:['Polyline','خط متعدد',0],rectangle:['Rectangle','مستطيل',2],
 polygon:['Polygon','مضلع',0],circle:['Circle','دائرة',2],arc:['Three-point arc','قوس بثلاث نقاط',3],
 quadratic:['Quadratic Bézier','بيزيه تربيعي',3],cubic:['Cubic Bézier','منحنى حر (Bézier)',4]
}
const constructionActions={
 move:['Move entity','تحريك العنصر'],rotate:['Rotate entity','تدوير العنصر'],
 mirror:['Reflect construction','عكس العنصر'],duplicate:['Duplicate entity','تكرار العنصر'],
 delete:['Delete entity','حذف العنصر'],split:['Split segment','تقسيم الضلع'],
 join:['Join at endpoint','وصل عند الطرف'],trim:['Trim to segment','قص حتى ضلع'],
 extend:['Extend to segment','مد حتى ضلع'],close:['Close path','إغلاق المسار'],
 toCurve:['Line to curve','تحويل الخط إلى منحنى'],toLine:['Curve to line','تحويل المنحنى إلى خط']
}
let cadSelected=null,cadAction=null
const cadId=()=>crypto.randomUUID().replaceAll('-','')
const lineNode=p=>({p,k:'L'})
function cadPath(nodes,closed){
 return 'M'+nodes[0].p+nodes.slice(0,closed?nodes.length:nodes.length-1)
  .map((n,i)=>pathD(n,nodes[(i+1)%nodes.length].p)).join('')+(closed?'Z':'')
}
function threePointArc(a,midpoint,b){
 const [u,v]=midpoint.map((x,i)=>x-a[i]),[x,y]=b.map((n,i)=>n-a[i])
 const cross=u*y-v*x
 if(Math.abs(cross)<1e-8)return null
 const square=u*u+v*v,other=x*x+y*y
 const center=[a[0]+(square*y-other*v)/(2*cross),a[1]+(u*other-x*square)/(2*cross)]
 const angle=p=>Math.atan2(p[1]-center[1],p[0]-center[0])
 const turn=t=>(t+2*Math.PI)%(2*Math.PI)
 const start=angle(a)
 let sweep=turn(angle(b)-start)
 if(turn(angle(midpoint)-start)>sweep)sweep-=2*Math.PI
 const count=Math.abs(sweep)>Math.PI?2:1
 const radius=dist(a,center)
 const nodes=Array.from({length:count},(_,i)=>{
  const t=start+i*sweep/count
  return {p:i?[center[0]+radius*Math.cos(t),center[1]+radius*Math.sin(t)]:a,
          k:'A',b:Math.tan(sweep/(4*count))}
 })
 return [...nodes,lineNode(b)]
}
function drawingShape(kind,points){
 const [a,b,c,d]=points
 const closed=['rectangle','polygon','circle'].includes(kind)
 if(points.length<(drawingModes[kind][2]||(closed?3:2)))return null
 let nodes=points.map(lineNode)
 if(kind==='rectangle'){
  if(a[0]===b[0]||a[1]===b[1])return null
  nodes=[a,[b[0],a[1]],b,[a[0],b[1]]].map(lineNode)
 }
 if(kind==='circle'){
  const r=dist(a,b)
  if(!r)return null
  nodes=[[a[0]+r,a[1]],[a[0],a[1]+r],[a[0]-r,a[1]],[a[0],a[1]-r]]
   .map(p=>({p,k:'A',b:Math.tan(Math.PI/8)}))
 }
 if(kind==='arc')nodes=threePointArc(a,b,c)
 if(kind==='quadratic'){
  const control=p=>p.map((x,i)=>(x+2*b[i])/3)
  nodes=[{p:a,k:'C',c:control(a),d:control(c)},lineNode(c)]
 }
 if(kind==='cubic')nodes=[{p:a,k:'C',c:b,d:c},lineNode(d)]
 if(!nodes||nodes.some((n,i)=>i>0&&dist(n.p,nodes[i-1].p)<1e-8))return null
 return {nodes,closed}
}
function cadPanel(){
 const scratch=part.scratch
 const option=([key,[en,ar]])=>`<option value="${key}">${L(en,ar)}</option>`
 const grouped=[
  [L('Lines','خطوط'),['line','polyline']],
  [L('Closed shapes','أشكال مغلقة'),['rectangle','polygon','circle']],
  [L('Curves','منحنيات'),['arc','quadratic','cubic']]
 ].filter((_,i)=>!scratch||i===1).map(([label,keys])=>
  `<optgroup label="${label}">${keys.map(k=>option([k,drawingModes[k]])).join('')}</optgroup>`).join('')
 const buttons=Object.entries(constructionActions).map(([key,[en,ar]])=>{
  const group={move:L('Placement','تحريك وترتيب'),split:L('Endpoints and paths','الأطراف والمسارات'),toCurve:L('Conversion','تحويل الأضلاع')}[key]
  return (group?`<strong style="flex-basis:100%">${group}</strong>`:'')+
  `<button type="button" data-cad-action="${key}" onclick="modifyConstruction('${key}')">${L(en,ar)}</button>`}).join('')
 return `<details id="cad-panel" ${scratch?'open':''}>
 <summary>${scratch?L('Draw manual cutting outline','ارسم حد القص اليدوي'):L('Construction drawing','الرسم الإنشائي')}</summary>
 <p>${scratch?L('Finish one closed shape to create the pattern. Then edit edges and allowances.',
 'أكمل شكلاً مغلقاً لإنشاء الباترون. ثم عدّل الأضلاع وبدل الخياطة.'):L('Draws reference geometry. It does not alter the cutting boundary.',
 'يرسم عناصر مرجعية ولا يغيّر حدود القص.')}</p>
 <label>${L('Shape','الشكل')}<select id="cad-kind">${grouped}</select></label>
 <button id="cad-start" data-tool="draft" title="${L('Construction drawing','الرسم الإنشائي')}" aria-pressed="false" onclick="tool('draft')">${L('Start drawing','ابدأ الرسم')}</button>
 <form id="cad-input">
  <label>X (${unitLabel()})<input id="cad-x" type="number" step="any" required></label>
  <label>Y (${unitLabel()})<input id="cad-y" type="number" step="any" required></label>
  <button>${L('Place point','حدّد النقطة')}</button>
 </form>
 <button id="cad-finish" onclick="finishConstruction()">${L('Finish drawing','إنهاء الرسم')}</button>
 ${scratch?'':`<label><input type="checkbox" id="cad-visible" checked>${L('Show construction','إظهار الرسم الإنشائي')}</label>
 <p id="cad-selection"></p>
 <details id="cad-modify"><summary>${L('Modify construction','تعديل الرسم الإنشائي')}</summary>
 <label>ΔX (${unitLabel()})<input id="cad-dx" type="number" step="any" value="0"></label>
 <label>ΔY (${unitLabel()})<input id="cad-dy" type="number" step="any" value="0"></label>
 <label>${L('Rotation (°)','الدوران (°)')}<input id="cad-angle" type="number" step="any" value="90"></label>
 <label>${L('Trim/extend end','طرف القص أو المد')}<select id="cad-end">
 <option value="1">${L('Last endpoint','نقطة النهاية')}</option>
 <option value="0">${L('First endpoint','نقطة البداية')}</option></select></label>
 <div class="row">${buttons}</div></details>`}
 </details>`
}
function bindCadPanel(){
 $('cad-input').onsubmit=event=>{
  event.preventDefault()
  if(mode!=='draft')return feedback(L('Start drawing first.','ابدأ الرسم أولاً.'))
  addConstructionPoint([inputLength('cad-x'),inputLength('cad-y')])
 }
 $('cad-kind').onchange=()=>{if(mode==='draft')tool('draft')}
 if($('cad-visible'))$('cad-visible').onchange=()=>{
  if(!$('cad-visible').checked){cancelDrawing();cadSelected=null}
  paint()
 }
}
function drawingHint(){
 const kind=$('cad-kind').value,count=drawingModes[kind][2]
 const pts=L('Points','النقاط')+' '+pending.length+(count?' / '+count:'')
 const stages={
  rectangle:[['First corner','الزاوية الأولى'],['Opposite corner','الزاوية المقابلة']],
  circle:[['Centre','المركز'],['Point on circle','نقطة على الدائرة']],
  arc:[['Start','البداية'],['Point on arc','نقطة على القوس'],['End','النهاية']],
  quadratic:[['Start','البداية'],['Control point','نقطة التحكم'],['End','النهاية']],
  cubic:[['Start','البداية'],['First control','التحكم الأول'],['Second control','التحكم الثاني'],['End','النهاية']]
 }
 const stage=stages[kind]?.[pending.length]||['Place a point','حدّد نقطة']
 return pts+' · '+L(...stage)+(count?'':' · Enter / '+L('Finish','إنهاء'))
}
function addConstructionPoint(p){
 if(!canEdit())return
 if(!p.every(v=>Number.isFinite(v)&&Math.abs(v)<10000)){
  return feedback(L('Coordinates must be between −10,000 and 10,000','يجب أن تكون الإحداثيات بين −١٠٠٠٠ و١٠٠٠٠')+' '+documentUnit())
 }
 if(pending.length&&dist(p,pending.at(-1))<1e-8){
  return feedback(L('Choose a different point.','اختر نقطة مختلفة.'))
 }
 const kind=$('cad-kind').value,count=drawingModes[kind][2]
 if(count&&pending.length===count)pending.pop()
 clearReview()
 pointRedo=[]
 if(part.scratch)redo=[]
 pending.push(p)
 if(pending.length===1)scheduleViewport()
 editorMessage=''
 if(count&&pending.length===count)finishConstruction()
 updateHint()
 paintPreview()
}
async function finishConstruction(close=false){
 if(mode!=='draft'||!canEdit())return
 const kind=$('cad-kind').value
 const shape=drawingShape(close===true&&kind==='polyline'?'polygon':kind,pending)
 if(!shape)return feedback(L('Complete the inputs and use distinct, non-degenerate points.',
  'أكمل المدخلات واختر نقاطاً مختلفة تكوّن شكلاً صالحاً.'))
 if(part.scratch){
  if(!shape.closed)return feedback(L('A cutting outline must be closed.','يجب أن يكون حد القص مغلقاً.'))
  saving=true
  const draft=part
  $('saved').textContent=L('Checking cutting outline…','جاري فحص حد القص…')
  chain=(async()=>{
   try{
    const saved=draft.pixelJob?await api('trace-pixel',{job:draft.pixelJob,nodes:shape.nodes}):
     await api('manual',{nodes:shape.nodes,name:$('name').value})
    if(part===draft&&page==='editor'){
     if(draft.recoveryKey)localStorage.removeItem(draft.recoveryKey)
     openPart(saved)
     if(!draft.pixelJob&&!draft.practice){
      const blank=copy(draft)
      delete blank.recoveryKey
      blank.name=saved.name
      undo.initialDraft=blank
     }
     if(draft.plannedSize)sizeDialog(draft.plannedSize)
    }
   }catch(error){
    feedback(error.message)
    if(shape.closed&&closingPath())reviewDrawing()
    if($('saved'))$('saved').textContent=L('Draft kept. Correct the outline.','حُفظت المسودة في المحرر. صحّح الحدود.')
   }finally{saving=false}
  })()
  return
 }
 if(close===true)tool('move')
 else cancelDrawing()
 change(()=>{(part.construction??=[]).push({id:cadId(),layer:'CONSTRUCTION',...shape})})
}
function constructionMarkup(){
 if(!$('cad-visible')?.checked)return ''
 const size=svgScale()
 let html=''
 for(const entity of part.construction||[]){
  const id=entity.id,selected=allConstruction||cadSelected?.id===id,nodes=entity.nodes
  const width=selected?2.4:1.5
  html+=`<path class="cad-construction" d="${cadPath(nodes,entity.closed)}" stroke-width="${width}"/>`
  if(mode==='move')for(let i=0;i<(entity.closed?nodes.length:nodes.length-1);i++){
   const n=nodes[i],q=nodes[(i+1)%nodes.length].p
   html+=`<path d="M${n.p}${pathD(n,q)}" class="cad-construction-hit" data-cad-id="${id}" data-cad-segment="${i}"/>`
  }
  if(selected&&mode==='move'&&!cadAction)nodes.forEach((node,i)=>{
   for(const key of ['p','c','d','e']){
    if(!node[key])continue
    const [x,y]=node[key]
    html+=`<circle class="cad-construction-handle" cx="${x}" cy="${y}" r="${4*size}" data-cad-id="${id}" data-cad-segment="${i}" data-cad-key="${key}"/>`
   }
  })
 }
 return html
}
function constructionSelection(hit){
 allConstruction=false
 const previous=cadSelected
 cadSelected={id:hit.cadId,index:+hit.cadSegment}
 if(cadAction)commitCadPair(previous,cadSelected)
 paint()
}
function cadEntity(selection=cadSelected){
 return (part.construction||[]).find(e=>e.id===selection?.id)
}
function setConstructionStatus(){
 const entity=cadEntity(),label=$('cad-selection')
 if(label)label.textContent=entity
  ? L('Construction selected · segment ','تم تحديد العنصر الإنشائي · الضلع ')+(cadSelected.index+1)
  : L('Use Move nodes and select a construction edge.','استخدم تحريك النقاط وحدّد ضلعاً إنشائياً.')
}
function modifyConstruction(action){
 if(!canEdit())return
 const entity=cadEntity()
 if(!entity)return feedback(L('Select a construction edge first.','حدّد ضلعاً إنشائياً أولاً.'))
 const index=cadSelected.index,nodes=entity.nodes,n=nodes[index],end=nodes[(index+1)%nodes.length].p
 if(['join','trim','extend'].includes(action)){
  cadAction=action
  return feedback(L('Select the other construction segment.','حدّد الضلع الإنشائي الآخر.'))
 }
 if(action==='close'&&entity.closed)return feedback(L('The path is already closed.','المسار مغلق بالفعل.'))
 if(['split','toLine','toCurve'].includes(action)&&!entity.closed&&index===nodes.length-1){
  return feedback(L('Select a segment, not the last endpoint.','حدّد ضلعاً قبل نقطة النهاية.'))
 }
 if((action==='toCurve'&&n.k!=='L')||(action==='toLine'&&n.k==='L')){
  return feedback(L('Choose a segment of the opposite type.','حدّد ضلعاً من النوع المقابل.'))
 }
 if(action==='delete'){
  cadSelected=null
  return change(()=>part.construction=part.construction.filter(e=>e.id!==entity.id))
 }
 const dx=inputLength('cad-dx'),dy=inputLength('cad-dy'),angle=$('cad-angle').valueAsNumber*Math.PI/180
 if((['move','duplicate'].includes(action)&&![dx,dy].every(Number.isFinite))||
    (action==='rotate'&&!Number.isFinite(angle)))return feedback(L('Enter finite numeric values.','أدخل قيماً رقمية صالحة.'))
 cancelDrawing()
 change(()=>{
  if(action==='duplicate'){
   const duplicate=copy(entity)
   duplicate.id=cadId()
   transformConstruction(duplicate,p=>[p[0]+dx,p[1]+dy])
   part.construction.push(duplicate)
   cadSelected={id:duplicate.id,index}
  }
  if(action==='split')nodes.splice(index,1,...splitNodes(n,end))
  if(action==='toLine')nodes[index]=lineNode(n.p)
  if(action==='toCurve'){
   const at=t=>n.p.map((x,i)=>x+(end[i]-x)*t)
   nodes[index]={p:n.p,k:'C',c:at(1/3),d:at(2/3)}
  }
  if(action==='close')entity.closed=true
  if(action==='move')transformConstruction(entity,p=>[p[0]+dx,p[1]+dy])
  const [ox,oy]=nodes[0].p
  if(action==='mirror')transformConstruction(entity,p=>[2*ox-p[0],p[1]],true)
  if(action==='rotate')transformConstruction(entity,([x,y])=>[
   ox+(x-ox)*Math.cos(angle)-(y-oy)*Math.sin(angle),oy+(x-ox)*Math.sin(angle)+(y-oy)*Math.cos(angle)])
 })
}
function transformConstruction(entity,transform,flip=false){
 for(const node of entity.nodes){
  for(const key of ['p','c','d','e'])if(node[key])node[key]=transform(node[key])
  if(flip&&node.k==='A')node.b=-node.b
  delete node.corner
 }
}
function commitCadPair(first,second){
 const action=cadAction
 cadAction=null
 cadSelected=first
 const a=cadEntity(first),b=cadEntity(second)
 if(!a||!b||a===b)return feedback(L('Choose a different construction entity.','اختر عنصراً إنشائياً آخر.'))
 if(action==='join'){
  if(a.closed||b.closed)return feedback(L('Join accepts open paths only.','الوصل متاح للمسارات المفتوحة فقط.'))
  let left=a.nodes,right=b.nodes
  if(dist(left.at(-1).p,right[0].p)>1e-8)[left,right]=[right,left]
  if(dist(left.at(-1).p,right[0].p)>1e-8)return feedback(L('End and start points must coincide.','يجب أن تتطابق نقطة النهاية مع نقطة البداية.'))
  return change(()=>{
   a.nodes=[...left.slice(0,-1),...right]
   part.construction=part.construction.filter(e=>e.id!==b.id)
  })
 }
 if(a.closed||a.nodes.length!==2||a.nodes[0].k!=='L'||b.nodes[second.index].k!=='L'){
  return feedback(L('Trim and extend require a single open line and a straight reference edge.',
   'يتطلب القص والمد خطاً مفتوحاً واحداً وضلعاً مرجعياً مستقيماً.'))
 }
 const p=a.nodes[0].p,q=a.nodes[1].p,r=b.nodes[second.index].p
 const s=b.nodes[(second.index+1)%b.nodes.length].p
 const u=q.map((x,i)=>x-p[i]),v=s.map((x,i)=>x-r[i]),w=r.map((x,i)=>x-p[i])
 const cross=(x,y)=>x[0]*y[1]-x[1]*y[0]
 const den=cross(u,v)
 if(Math.abs(den)<1e-8)return feedback(L('Parallel lines have no unique intersection.','لا يوجد تقاطع وحيد للخطوط المتوازية.'))
 const t=cross(w,v)/den,h=cross(w,u)/den
 if(h<0||h>1||(action==='trim'?!(t>0&&t<1):!(t<0||t>1))){
  return feedback(L('No applicable intersection on the reference segment.','لا يوجد تقاطع مناسب على الضلع المرجعي.'))
 }
 const target=+$('cad-end').value
 if(action==='extend'&&target!==(t<0?0:1)){
  return feedback(L('The intersection is beyond the other endpoint.','يقع التقاطع بعد الطرف الآخر.'))
 }
 change(()=>a.nodes[target].p=p.map((x,i)=>x+t*u[i]))
}
function newManualPattern(){
 if(!allowReplacement())return
 openPart({scratch:true,origin:'manual',name:L('Manual pattern','باترون يدوي'),paths:[],rings:[],lines:[],
           version:0,tolerance:1,offset:0,metrics:{width:0,height:0,area:0,perimeter:0,hausdorff:null,seams:[]}})
 tool('draft')
}
