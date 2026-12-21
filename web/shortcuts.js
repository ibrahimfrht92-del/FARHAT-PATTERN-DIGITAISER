// One registry drives dispatch, tooltips and the in-editor shortcut reference.
const editorBindings={
 fresh:['New drawing','رسم جديد',['Ctrl+KeyN']],open:['Open','فتح',['Ctrl+KeyO']],
 print:['Prepare print','تجهيز الطباعة',['Ctrl+KeyP']],close:['Close document','إغلاق المستند',['Ctrl+KeyW']],
 sheet:['Fit page','احتواء الصفحة',['Ctrl+KeyG']],cut:['Cut construction','قص عنصر إنشائي',['Ctrl+KeyX']],
 undo:['Undo','تراجع',['Ctrl+KeyZ']],redo:['Redo','إعادة',['Ctrl+KeyY']],
 save:['Save','حفظ',['Ctrl+KeyS']],all:['Select all outlines and construction','تحديد الحدود والإنشاء',['Ctrl+KeyA']],
 copy:['Copy construction','نسخ العناصر الإنشائية',['Ctrl+KeyC']],
 paste:['Paste construction','لصق العناصر الإنشائية',['Ctrl+KeyV']],
 duplicate:['Duplicate construction','تكرار العناصر الإنشائية',['Ctrl+KeyD']],
 delete:['Delete selection','حذف التحديد',['Delete']],
 cancel:['Cancel operation','إلغاء العملية',['Escape']],
 confirm:['Confirm drawing or cutout','إنهاء الرسم أو الفتحة',['Enter']],
 fit:['Fit pattern','احتواء الاسطمبة',['Ctrl+KeyF']],
 move:['Select and move','تحديد وتحريك',['KeyV']],
 line:['Draw construction line','رسم خط إنشائي',['KeyL']],
 curve:['Draw construction Bézier','رسم بيزيه إنشائي',['KeyB']],
 arc:['Draw construction arc','رسم قوس إنشائي',['KeyA']],
 circle:['Draw construction circle','رسم دائرة إنشائية',['KeyC']],
 measure:['Measure','قياس',['KeyM']],
 snap:['Toggle object snap','تبديل الالتقاط',['F3']],
 ortho:['Toggle orthogonal drawing','تبديل الرسم المتعامد',['F8']],
 grid:['Toggle grid','تبديل الشبكة',['KeyG']],rulers:['Toggle rulers','تبديل المساطر',['KeyR']],
 help:['Open active tool help','فتح مساعدة الأداة النشطة',['F1']]
}
const shortcutStorage='farahat.editor.shortcuts.v1'
const shortcutFormat=/^(?:Ctrl\+)?(?:Alt\+)?(?:Shift\+)?(?:Key[A-Z]|Digit[0-9]|F(?:[1-9]|1[0-2])|Delete|Escape|Enter)$/
let savedShortcuts={}
try{savedShortcuts=JSON.parse(localStorage.getItem(shortcutStorage))||{}}catch{}
function keyBindings(id){
 return savedShortcuts[id]??editorBindings[id][2]
}
const shortcutLabel=key=>key.replace('Key','').replace('Digit','')
const bindingForTool=id=>({draft:({line:'line',cubic:'curve',arc:'arc',circle:'circle'})[$('cad-kind')?.value],curve:null,arc:null})[id]??(['curve','arc','draft'].includes(id)?null:id)
function toolTitle(id,en,ar){
 const binding=bindingForTool(id)
 const key=editorBindings[binding]&&keyBindings(binding).map(shortcutLabel).join(' / ')
 return L(en,ar)+(key?' · '+key:'')
}
function eventBinding(e){
 return (e.ctrlKey||e.metaKey?'Ctrl+':'')+(e.altKey?'Alt+':'')+(e.shiftKey?'Shift+':'')+(e.code||e.key)
}
function shortcutDialog(){
 const dlg=document.createElement('dialog')
 dlg.id='shortcuts-dialog'
 dlg.innerHTML=`<form method="dialog"><button>${L('Close','إغلاق')}</button></form>
 <h2>${L('Keyboard shortcuts','اختصارات لوحة المفاتيح')}</h2>
 <p>${L('Focus a binding and press the new shortcut. An empty entry disables it.','حدّد خانة واضغط الاختصار الجديد. الخانة الفارغة تعطّله.')}</p>
 <form id="shortcut-form">${Object.entries(editorBindings).map(([id,[en,ar]])=>
 `<label>${L(en,ar)}<input readonly data-binding="${id}" value="${esc(keyBindings(id).map(shortcutLabel).join(' / '))}"></label>`).join('')}
 <p id="shortcut-error" role="alert"></p>
 <button>${L('Apply shortcuts','تطبيق الاختصارات')}</button>
 <button type="button" id="shortcut-reset">${L('Restore defaults','استعادة الافتراضيات')}</button></form>`
 document.body.append(dlg)
 let next=Object.fromEntries(Object.keys(editorBindings).map(id=>[id,keyBindings(id).slice()]))
 for(const field of dlg.querySelectorAll('[data-binding]')){
  field.onkeydown=e=>{
   if(e.key==='Tab'||e.key==='Escape')return
   e.preventDefault()
   const key=eventBinding(e)
   if(e.key==='Backspace'){next[field.dataset.binding]=[];field.value='';return}
   if(['Control','Meta','Alt','Shift'].includes(e.key))return
   if(!shortcutFormat.test(key)||!/^Ctrl\+(Key[A-Z]|Digit[0-9]|F([1-9]|1[0-2]))$/.test(key)){
    $('shortcut-error').textContent=L('Use Ctrl with one key','استخدم Ctrl مع مفتاح واحد')
    return
   }
   $('shortcut-error').textContent=''
   next[field.dataset.binding]=[key]
   field.value=shortcutLabel(key)
  }
 }
 dlg.querySelector('#shortcut-reset').onclick=()=>{
  next=Object.fromEntries(Object.entries(editorBindings).map(([id,row])=>[id,row[2].slice()]))
  for(const field of dlg.querySelectorAll('[data-binding]'))field.value=next[field.dataset.binding].map(shortcutLabel).join(' / ')
 }
 dlg.querySelector('#shortcut-form').onsubmit=e=>{
  e.preventDefault()
  const used=new Set()
  for(const key of Object.values(next).flat()){
   if(used.has(key)){dlg.querySelector('#shortcut-error').textContent=L('Shortcut already in use','الاختصار مستخدم')+' · '+shortcutLabel(key);return}
   used.add(key)
  }
  savedShortcuts=next
  localStorage.setItem(shortcutStorage,JSON.stringify(next))
  document.querySelectorAll('#tools [data-tool]').forEach(button=>{
   const id=button.dataset.tool
   button.title=toolTitle(id,...toolGuide[id])
  })
  if($('cad'))updateHint()
  dlg.close()
 }
 dlg.onclose=()=>dlg.remove()
 dlg.showModal()
}
let constructionClipboard=[],allConstruction=false,lastSnap='endpoint'
function selectedConstruction(){
 return allConstruction?part.construction:cadSelected?[cadEntity()].filter(Boolean):[]
}
function copyConstruction(){
 const entities=selectedConstruction()
 if(!entities.length)return feedback(L('Select construction geometry to copy.','حدّد عناصر إنشائية للنسخ.'))
 constructionClipboard=copy(entities)
 feedback(L('Construction copied','نُسخت العناصر الإنشائية'))
}
function pasteConstruction(entities){
 if(!entities.length)return feedback(L('No construction to paste or duplicate.','لا توجد عناصر إنشائية للصق أو التكرار.'))
 if(part.scratch)return feedback(L('Finish the cutting outline first.','أكمل حد القص أولاً.'))
 const copies=copy(entities)
 for(const entity of copies){
  entity.id=cadId()
  transformConstruction(entity,([x,y])=>[x+10,y+10])
 }
 change(()=>part.construction.push(...copies))
}
function shortcutSave(){
 if(document.activeElement===$('name'))$('name').blur()
 if(saving)return
 if(part.scratch)return finishConstruction()
 feedback(part.practice?L('Practice edits are temporary.','تعديلات التدريب مؤقتة.'):
  L('Current revision is saved.','تم حفظ الإصدار الحالي.'))
}
function constructionShortcut(kind){
 const field=$('cad-kind')
 if(!Array.from(field.options).some(option=>option.value===kind))
  return feedback(L('Finish the cutting outline before drawing construction.','أكمل حد القص قبل الرسم الإنشائي.'))
 $('cad-panel').open=true
 field.value=kind
 tool('draft')
}
const shortcutCommands={
 fresh:addNewTab,open:()=>go('library'),print:()=>go('export'),close:()=>closeDocument(),sheet:()=>fitView(true),
 cut:()=>{
  if(!cadSelected||allConstruction)return feedback(L('Select one construction entity.','حدد عنصراً إنشائياً واحداً.'))
  copyConstruction();modifyConstruction('delete')
 },
 undo:()=>historyStep(undo,redo),redo:()=>historyStep(redo,undo),save:shortcutSave,
 all:()=>{
  tool('move')
  allConstruction=Boolean($('cad-visible')?.checked)
  part.paths.forEach((ring,i)=>{
   if(ringVisible(i))ring.forEach((_,j)=>selection.add(`${i}/${j}`))
  })
  paint()
 },
 copy:copyConstruction,paste:()=>pasteConstruction(constructionClipboard),
 duplicate:()=>pasteConstruction(selectedConstruction()),
 delete:()=>{
  if(selection.size)return feedback(L('Cut outlines cannot be deleted as a group. Use Delete node for a boundary edit.','لا يمكن حذف حدود القص كمجموعة. استخدم حذف العقدة لتعديل الحد.'))
  if(cadSelected)modifyConstruction('delete')
  else feedback(L('Select construction geometry to delete.','حدّد عناصر إنشائية للحذف.'))
 },
 cancel:()=>cancelDrawing(true),
 confirm:()=>{
  if(mode==='draft')finishConstruction()
  else if(mode==='HOLE')finishHole()
 },
 fit:()=>fitView(),move:()=>tool('move'),line:()=>constructionShortcut('line'),
 curve:()=>constructionShortcut('cubic'),arc:()=>constructionShortcut('arc'),
 circle:()=>constructionShortcut('circle'),measure:()=>tool('measure'),
 snap:()=>{
  const input=$('precision-snap')
  if(input.value){lastSnap=input.value;input.value=''}else input.value=lastSnap
  feedback(input.value?L('Object snap on','الالتقاط مفعّل'):L('Object snap off','الالتقاط متوقف'))
 },
 ortho:()=>{
  const input=$('precision-ortho')
  input.checked=!input.checked
  feedback(input.checked?L('Ortho on','التعامد مفعّل'):L('Ortho off','التعامد متوقف'))
 },
 grid:()=>setViewportOption('grid',!viewSettings.grid),rulers:()=>setViewportOption('rulers',!viewSettings.rulers),
 help:()=>{
  const panel=$('editor-help')
  panel.open=true
  panel.querySelector('summary').focus()
 }
}
window.addEventListener('keydown',e=>{
 if(document.querySelector('dialog[open]')||e.isComposing||e.repeat||$('shortcuts-dialog')||$('size-dialog'))return
 const id=Object.keys(editorBindings).find(key=>keyBindings(key).includes(eventBinding(e)))
 if(!id)return
 if((page!=='editor'||!$('cad'))&&!['fresh','open'].includes(id))return
 if(e.target.closest('input, textarea, select, [contenteditable]')&&id!=='help'&&id!=='save')return
 if(id==='confirm'&&(e.target.closest('button, summary')||!['draft','HOLE'].includes(mode)))return
 if(id==='cancel'&&e.target.closest('summary'))return
 e.preventDefault()
 shortcutCommands[id]()
})

function addNewTab(){if(!saving)addDocument()}
