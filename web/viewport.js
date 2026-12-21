const viewSettings={grid:localStorage.getItem('cadGrid')!=='0',rulers:localStorage.getItem('cadRulers')!=='0'}
let lastViewPoint,temporaryPan=false,renderViewportFrame=0
const unitFactors={cm:10,mm:1,in:25.4,px:1}
const preferredUnit=()=>['mm','in'].includes(localStorage.cadUnit)?localStorage.cadUnit:'cm'
const documentUnit=()=>part?.calibration?.units==='px'?'px':preferredUnit()
const factor=()=>unitFactors[documentUnit()]
const displayLength=(v,digits=2)=>(v/factor()).toFixed(digits)
const inputLength=id=>$(id).valueAsNumber*factor()
const unitLabel=()=>`<span class="length-unit">${documentUnit()}</span>`

function unitPicker(){
 if(documentUnit()==='px')return `<small>${L('Unscaled image • set real dimensions to enable mm, cm or in.','الصورة بالبكسل. اضبط المقاسات لتفعيل المليمتر والسنتيمتر والبوصة.')}</small>`
 return `<label>${L('Drawing unit','وحدة الرسم')}<select id="drawing-unit">
 ${['cm','mm','in'].map(u=>`<option ${u===documentUnit()?'selected':''}>${u}</option>`).join('')}
 </select></label>`
}
function convertInputs(previous){
 for(const id of ['piece-x','piece-y','cad-x','cad-y','cad-dx','cad-dy','precision-first','precision-second',
                  'precision-grid','align-size','notchWidth','notchDepth','edge-width','seam-width','tol']){
  const field=$(id)
  if(!field||id==='precision-second'&&$('precision-system').value==='polar')continue
  field.step='any'
  for(const key of ['value','min','max']){
   if(field[key]!=='')field[key]=Number((Number(field[key])*previous/factor()).toPrecision(15))
  }
 }
}
function bindUnits(){
 convertInputs(1)
 const picker=$('drawing-unit')
 if(!picker)return
 picker.onchange=()=>{
  const previous=factor()
  localStorage.cadUnit=picker.value
 $("tick-step").value=documentUnit()==="in"?1/16:1/factor()
  convertInputs(previous)
  document.querySelectorAll('.length-unit').forEach(label=>label.textContent=documentUnit())
  editorMessage=''
  paint()
  updateHint()
  refreshCoordinates(lastViewPoint)
  drawViewport()
 }
}
const gridSpacing=()=>Math.max(.01,Math.min(1000,$('precision-grid')?.valueAsNumber*factor()||1))
const rulerText=(value,step)=>Number(value.toFixed(Math.max(0,Math.ceil(-Math.log10(step))))).toString()

function rulerOrigin(i){return mode==="draft"&&pending.length?pending[0][i]:0}
function viewportTools(){
 return `<details><summary>${L('View and engineering grid','العرض والشبكة الهندسية')}</summary>
 ${documentUnit()==="px"?"":`<label>${L("Drawing step (0 disables)","خطوة الرسم (٠ للإيقاف)")}<input id="tick-step" type="number" min="0" step="any" value="${documentUnit()==="in"?1/16:1/factor()}"></label>`}
 <label><input id="visible-grid" type="checkbox" ${viewSettings.grid?'checked':''} onchange="setViewportOption('grid',this.checked)">${L('Show grid','إظهار الشبكة')}</label>
 <label><input id="visible-rulers" type="checkbox" ${viewSettings.rulers?'checked':''} onchange="setViewportOption('rulers',this.checked)">${L('Show rulers','إظهار المساطر')}</label>
 <label><input id="guide-edit" type="checkbox" onchange="$('cad').parentElement.classList.toggle('edit-guides',this.checked)">${L('Drag guides from rulers','اسحب الأدلة من المساطر')}</label>
 <label><input id="guide-snap" type="checkbox">${L('Snap to guides','الالتقاط إلى الأدلة')}</label>
 <button onclick="alignmentGuides=[];scheduleViewport()">${L('Clear guides','مسح الأدلة')}</button>
 <button onclick="fitSelection()">${L('Fit selection','احتواء التحديد')}</button>
 <button onclick="fitView()">${L('Reset view','إعادة ضبط العرض')}</button></details>`
}
function setViewportOption(key,visible){
 viewSettings[key]=visible
 localStorage.setItem(key==='grid'?'cadGrid':'cadRulers',visible?'1':'0')
 $(key==='grid'?'visible-grid':'visible-rulers').checked=visible
 drawViewport()
}
function majorSpacing(worldPerPixel){
 const minimum=72*worldPerPixel
 const decade=10**Math.floor(Math.log10(minimum))
 return [1,2,5,10].map(n=>n*decade).find(n=>n>=minimum)
}
function cadence(start,end,step){
 const first=Math.ceil(start/step), last=Math.floor(end/step)
 return Array.from({length:Math.min(260,Math.max(0,last-first+1))},(_,i)=>(first+i)*step)
}
function drawViewport(){
 if(page!=='editor'||!svg?.isConnected)return
 const w=svg.clientWidth,h=svg.clientHeight,m=svg.getScreenCTM()
 if(!m||!w||!h)return
 const ratio=svgScale(),rect=svg.getBoundingClientRect()
 const lo=new DOMPoint(rect.left,rect.top).matrixTransform(m.inverse())
 const hi=new DOMPoint(rect.right,rect.bottom).matrixTransform(m.inverse())
 const major=majorSpacing(ratio/factor())*factor(),minor=major/5
 const unit=documentUnit()
 for(const [horizontal,start,end,pixels] of [[true,lo.x,hi.x,w],[false,lo.y,hi.y,h]]){
  const axis=$(horizontal?'ruler-x':'ruler-y')
  axis.toggleAttribute('hidden',!viewSettings.rulers)
  if(!viewSettings.rulers)continue
  const worldPixel=(end-start)/pixels
  axis.setAttribute('viewBox',horizontal?`0 0 ${w} 24`:`0 0 48 ${h}`)
  const pos=value=>(value-start)/worldPixel
  const origin=rulerOrigin(horizontal?0:1)
  axis.innerHTML=cadence(start-origin,end-origin,minor).map(value=>{
   const at=pos(value+origin),isMajor=Math.abs(value/major-Math.round(value/major))<1e-7
   if(at<(horizontal?50:24))return ''
   const tick=horizontal?`M${at},24v-${isMajor?9:5}`:`M48,${at}h-${isMajor?8:4}`
   const text=horizontal?`x="${at+2}" y="12"`:`x="3" y="${at-2}"`
   return `<path d="${tick}"/>${isMajor?`<text ${text} ${value===0?'style="fill:var(--accent);font-weight:bold"':""}>${rulerText(value/factor(),major/factor())}</text>`:''}`
  }).join('')+`<path class="ruler-pointer" visibility="hidden" d="${horizontal?'M0 0v24':'M0 0h48'}"/>`+
   (horizontal?`<text x="7" y="14">${unit}</text>`:'')
 }
 const grid=$('world-grid')
 let step=gridSpacing()
 while(step/ratio<8)step*=10
 grid.dataset.step=step
 grid.dataset.unit=unit
 grid.hidden=!viewSettings.grid
 grid.setAttribute('visibility',viewSettings.grid?'visible':'hidden')
 for(const key of ['width','height'])$('grid-tile').setAttribute(key,step)
 $('grid-lines').setAttribute('d',`M0,${step}V0H${step}`)
 grid.setAttribute('x',lo.x)
 grid.setAttribute('y',lo.y)
 grid.setAttribute('width',hi.x-lo.x)
 grid.setAttribute('height',hi.y-lo.y)
 $('world-guides').innerHTML=alignmentGuides.map(({axis,value})=>axis?
  `<path d="M${lo.x},${value}H${hi.x}"/>`:`<path d="M${value},${lo.y}V${hi.y}"/>`).join('')
 updateRulerPointer(lastViewPoint)
}
function updateRulerPointer(point){
 lastViewPoint=point
 for(const [id,horizontal] of [['ruler-x',true],['ruler-y',false]]){
  const cursor=$(id)?.querySelector('.ruler-pointer')
  if(!cursor)continue
  cursor.setAttribute('visibility',point?'visible':'hidden')
  if(!point)continue
  const p=new DOMPoint(...point).matrixTransform(svg.getScreenCTM())
  const rect=svg.getBoundingClientRect()
  const scale=horizontal?svg.clientWidth/rect.width:svg.clientHeight/rect.height
  cursor.setAttribute('transform',horizontal?`translate(${(p.x-rect.left)*scale} 0)`:`translate(0 ${(p.y-rect.top)*scale})`)
 }
}
function scheduleViewport(){
 if(!renderViewportFrame)renderViewportFrame=requestAnimationFrame(()=>{
  renderViewportFrame=0
  drawViewport()
 })
}
function fitSelection(){
 const points=[]
 for(const key of selection){
  const [i,j]=key.split('/').map(Number)
  const ring=part.paths[i],node=ring?.[j]
  if(node)points.push(node.p,ring[(j+1)%ring.length].p,...['c','d','e'].map(k=>node[k]).filter(Boolean))
 }
 for(const entity of selectedConstruction())for(const node of entity.nodes){
  points.push(node.p,...['c','d','e'].map(k=>node[k]).filter(Boolean))
 }
 if(!points.length)return feedback(L('Select geometry to fit it.','حدّد العناصر لاحتوائها في العرض.'))
 const limits=points.reduce(([x,y,u,v],[px,py])=>[Math.min(x,px),Math.min(y,py),Math.max(u,px),Math.max(v,py)],[Infinity,Infinity,-Infinity,-Infinity])
 const [x,y,u,v]=limits
 const pad=Math.max(3,(u-x+v-y)*.06)
 view=[x-pad,y-pad,u-x+2*pad,v-y+2*pad]
 updateViewport()
}
window.addEventListener('keydown',event=>{
 if(page!=='editor'||event.code!=='Space'||document.activeElement!==svg||event.ctrlKey||event.metaKey)return
 temporaryPan=true
 event.preventDefault()
})
window.addEventListener('keyup',event=>{if(event.code==='Space')temporaryPan=false})
window.addEventListener('blur',()=>{
 temporaryPan=false
 if(page==='editor'&&drag)cancelDrawing(true)
})

let alignmentGuides=[]
function bindAlignmentGuides(){
 for(const [id,axis] of [['ruler-x',0],['ruler-y',1]]){
  const ruler=$(id)
  ruler.onpointerdown=event=>{
   if(event.button!==0)return
   ruler.setPointerCapture(event.pointerId)
   const at=p=>rawPoint(p)[axis]
   const existing=alignmentGuides.find(guide=>guide.axis===axis&&Math.abs(guide.value-at(event))<8*svgScale())
   if(!existing&&alignmentGuides.length>=32)return feedback(L('Clear guides before adding more.','امسح خطوط المحاذاة قبل إضافة المزيد.'))
   const guide=existing||{axis,value:at(event)}
   const previous=existing?.value
   if(!existing)alignmentGuides.push(guide)
   const finish=()=>{
    ruler.onpointermove=null
    ruler.onpointerup=null
    ruler.onpointercancel=null
   }
   ruler.onpointermove=p=>{guide.value=at(p);scheduleViewport()}
   ruler.onpointerup=p=>{guide.value=at(p);finish();scheduleViewport()}
   ruler.onpointercancel=()=>{
    if(existing)existing.value=previous
    else alignmentGuides=alignmentGuides.filter(item=>item!==guide)
    finish()
    scheduleViewport()
   }
   scheduleViewport()
  }
 }
}
