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
 ${menu('File','ملف',action('addDocument()','New drawing · '+keyBindings('fresh').map(shortcutLabel),'رسم جديد · '+keyBindings('fresh').map(shortcutLabel))+btn('new',L('Add pattern photo','إضافة صورة اسطمبة'))+btn('library',L('Open pattern','فتح اسطمبة'))+(editing?action('shortcutSave()','Save · '+keyBindings('save').map(shortcutLabel),'حفظ · '+keyBindings('save').map(shortcutLabel))+btn('export'):''))}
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
 if(!part||part.practice||saving||drag||!svg?.closest('.studio'))return false
 if(page==='editor')suspendEditor()
 if(!suspendedEditor)return false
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
 bar.innerHTML=parked.map((s,i)=>`<button onclick="switchDocument(${i})">${esc(s.part.name)}${s.pending.length||s.curve?' *':''}</button><button onclick="switchDocument(${i});closeDocument()">×</button>`).join('')+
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
