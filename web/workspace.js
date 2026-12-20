const visits=[],futureVisits=[]
function travel(back){
 const source=back?visits:futureVisits
 if(source.length)go(source.pop(),back?'back':'next')
}
function workMenus(){
 const action=(fn,en,ar)=>`<button onclick="this.closest('details').open=false;${fn}">${L(en,ar)}</button>`
 const menu=(en,ar,items)=>`<details><summary>${L(en,ar)}</summary><section>${items}</section></details>`
 const editing=page==='editor'
 return `<div class="workmenus">
 <button onclick="travel(true)" ${visits.length?'':'disabled'} title="${L('Back','رجوع')}">‹</button>
 <button onclick="travel(false)" ${futureVisits.length?'':'disabled'} title="${L('Forward','تقدم')}">›</button>
 ${menu('File','ملف',action('addDocument()','New drawing · '+keyBindings('fresh').map(shortcutLabel),'رسم جديد · '+keyBindings('fresh').map(shortcutLabel))+btn('new',L('Add pattern photo','إضافة صورة اسطمبة'))+btn('library',L('Open pattern','فتح اسطمبة'))+(editing?action('shortcutSave()','Save · '+keyBindings('save').map(shortcutLabel),'حفظ · '+keyBindings('save').map(shortcutLabel))+action("checkpointAll(true)","Save free drafts","حفظ مسودات الرسم الحر")+btn('export'):''))}
 ${editing?menu('Edit','تعديل',action('historyStep(undo,redo)','Undo','تراجع')+action('historyStep(redo,undo)','Redo','إعادة')):''}
 ${menu('Tools','أدوات',btn('board')+btn('camera')+(editing?action('reviewDrawing()','Review','مراجعة الاسطمبة'):''))}
 ${editing?menu('View','عرض',action('fitView()','Fit pattern','احتواء الاسطمبة')+action('fitView(true)','Fit page','احتواء الصفحة')):''}
 ${menu('Window','نافذة',btn('home')+btn('library')+(part?btn('editor'):''))}
 ${actionLink('settings','⚙ '+pages.settings[0])}${actionLink('help',L('Help','مساعدة'))}</div>`
}
function actionLink(k,label){return `<button onclick="go('${k}')">${label}</button>`}
document.addEventListener('click',event=>{
 for(const d of document.querySelectorAll('.workmenus details[open]'))if(!d.contains(event.target))d.open=false
})

// Park the existing editor DOM, including its local controls and event listeners.
const parked=[]
function parkCurrent(){
 checkpointAll();if(!part||part.practice||saving||drag||!svg?.closest('.studio'))return false
 if(page==="editor"){if(svg.closest(".studio").classList.contains("comparing"))compareDocument();suspendEditor()}
 if(!suspendedEditor||suspendedEditor.drawing!==part)return false
 parked.push({part,mode,view,svg,undo,redo,pending,pointRedo,curve,selection,cadSelected,cadAction,alignmentGuides,drawingReference,allConstruction,suspendedEditor,unit:factor(),editorMessage})
 selection=new Set()
 drawingReference=curve=cadSelected=cadAction=suspendedEditor=null
 pending=[];pointRedo=[];part=null
 return true
}
function addDocument(){
 if(part&&!parkCurrent())return
 newManualPattern()
}
function switchDocument(i,closing=false){
 if(saving||drag||!parked[i])return
 if(!closing&&part&&!parkCurrent())return
 const state=parked.splice(i,1)[0]
 ;({part,mode,view,svg,undo,redo,pending,pointRedo,curve,selection,cadSelected,cadAction,alignmentGuides,drawingReference,allConstruction,suspendedEditor,editorMessage}=state)
 page='editor'
 resumeEditor()
 if($('drawing-unit')){
  $('drawing-unit').value=documentUnit()
  convertInputs(state.unit)
  document.querySelectorAll('.length-unit').forEach(el=>el.textContent=documentUnit())
 }
 showDocuments()
}
function closeDocument(){
 if(!part||saving||drag||!allowReplacement())return
 if(drawingReference)URL.revokeObjectURL(drawingReference)
 part=suspendedEditor=drawingReference=null
 pending=[];curve=null
 if(parked.length)switchDocument(parked.length-1,true)
 else{page='home';go('home')}
}
function showDocuments(){
 if(!part||part.practice||!$('cad'))return
 $('documents')?.remove()
 const bar=document.createElement('div')
 bar.id='documents'
 bar.innerHTML=parked.map((s,i)=>`<button onclick="switchDocument(${i})">${esc(s.part.name)}${s.pending.length||s.curve?' *':''}</button><button onclick="compareDocument(${i})">${L("Compare","مقارنة")}</button><button onclick="if(!saving&&!drag){switchDocument(${i});closeDocument()}">×</button>`).join('')+
 `<strong>${esc(part.name)}${unfinishedDrawing()||saving?' *':''}</strong><button onclick="closeDocument()">×</button><button onclick="addDocument()" title="${L('New drawing','رسم جديد')}">＋</button>`
 svg.closest('.studio').before(bar)
}
function toolHeading(key){
 const h={move:['Navigate','تحريك وعرض'],curve:['Edit edges','تعديل الأضلاع'],vcut:['Cuts','القص'],ANGLE:['Measure & mark','قياس وعلامات'],STITCH:['Sewing','الخياطة']}
 return h[key]?`<h4>${L(...h[key])}</h4>`:''
}
const typefaces=ar?['Cairo','Tajawal']:['Inter','Roboto']
function chooseTypeface(value){
 document.body.style.fontFamily=typefaces.includes(value)?value:typefaces[0]
 if(value)localStorage['typeface'+ar]=document.body.style.fontFamily
}
chooseTypeface(localStorage['typeface'+ar])

const draftPrefix='farahat.scratch.133.'
function storeDraft(document,points,kind){
 if(!document?.scratch||document.practice||document.pixelJob||document.origin!=='manual')return
 if(!points.length)return
 document.recoveryKey??=draftPrefix+crypto.randomUUID()
 localStorage.setItem(document.recoveryKey,JSON.stringify({points,kind,name:document.name}))
}
function checkpointAll(report=false){
 try{
  if(mode==='draft')storeDraft(part,pending,$('cad-kind')?.value||suspendedEditor?.node.querySelector('#cad-kind')?.value)
  if(report){
   for(const s of parked)if(s.mode==='draft')storeDraft(s.part,s.pending,s.svg.closest('.studio').querySelector('#cad-kind').value)
   toast(L('Saved free drawing drafts. Finish any open image outlines separately.','حُفظت مسودات الرسم الحر. أكمل حدود الصور المفتوحة بشكل مستقل.'))
  }
 }catch{toast(L('Draft not saved. Check storage.','تعذر حفظ المسودة. راجع مساحة التخزين.'))}
}
setInterval(()=>{if(part?.scratch&&pending.length)checkpointAll()},5000)
window.addEventListener('pagehide',()=>checkpointAll())
function recoveryButtons(){
 return Object.keys(localStorage).filter(k=>/^farahat\.scratch\.133\.[a-f0-9-]+$/.test(k)).map(k=>{
  try{
   const d=JSON.parse(localStorage[k])
   return `<button onclick="recoverDraft('${k}')">${L('Recover drawing','استرجاع رسم')} · ${esc(d.name)} (${d.points.length})</button>`
  }catch{return ''}
 }).join('')
}
function recoverDraft(k){
 if(part?.recoveryKey===k)return go('editor')
 const index=parked.findIndex(s=>s.part.recoveryKey===k)
 if(index>=0)return switchDocument(index)
 if(saving||drag)return
 const d=JSON.parse(localStorage[k])
 addDocument()
 if(!part?.scratch)return
 part.recoveryKey=k
 $('name').value=part.name=d.name
 $('cad-kind').value=d.kind
 pending=d.points
 paint();updateHint()
}
async function approveOutline(){
 if(saving||unfinishedDrawing()||part.scratch||documentUnit()==='px')return
 const target=part
 if(!confirm(L('Have you checked all edges and holes?','هل راجعت جميع الحدود والفتحات؟')))return
 saving=true
 try{
  const saved=await api('save',{id:target.id,expected_version:target.version,reviewed:true})
  Object.assign(target,saved,{reviewed:true})
  if(part===target&&page==='editor'){paint();await reviewDrawing()}
 }finally{saving=false}
}
function presentFile(a){
 const dialog=document.createElement('dialog')
 const copyLink=a.cloneNode()
 copyLink.textContent=L('Download again','تنزيل مرة أخرى')
 dialog.innerHTML=`<h3>${L('File generated','تم إنشاء الملف')}</h3><p>${esc(a.download)}</p><p>${L('The browser chooses the download destination. Check downloads for the saved file.','مكان الحفظ يحدده المتصفح. راجع التنزيلات للتأكد من حفظ الملف.')}</p><form method="dialog"><button>${L('Continue','متابعة')}</button></form>`
 dialog.prepend(copyLink)
 document.body.append(dialog)
 dialog.onclose=()=>{URL.revokeObjectURL(a.href);dialog.remove()}
 dialog.showModal()
}

function compareDocument(i){
 const studio=svg.closest('.studio')
 studio.querySelector('.compare')?.remove()
 studio.classList.remove('comparing')
 if(i!==undefined){
  const other=parked[i]
  const panel=document.createElement('div')
  panel.className='compare'
  const preview=other.svg.cloneNode(true)
  preview.querySelector('#world-grid')?.remove()
  preview.querySelectorAll('[id]').forEach(node=>node.removeAttribute('id'))
  preview.removeAttribute('id')
  preview.removeAttribute('tabindex')
  panel.innerHTML=`<button onclick="compareDocument()">×</button> ${esc(other.part.name)} · ${L('View only','للعرض فقط')}`
  panel.append(preview)
  studio.querySelector('.draft').after(panel)
  studio.classList.add('comparing')
 }
 updateViewport()
}

function syncBrand(){
 const video=$('brand-motion')
 if(!video)return
 if(document.hidden||localStorage.brandMotion==='off'){
  video.pause()
  if(localStorage.brandMotion==='off')video.load()
 }else{
  video.muted=true
  video.play().catch(()=>{}) // Poster remains available on systems without VP9.
 }
}
document.addEventListener('visibilitychange',syncBrand)
