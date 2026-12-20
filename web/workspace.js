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
 ${menu('File','ملف',action('newManualPattern()','New drawing','رسم جديد')+btn('new',L('Add pattern photo','إضافة صورة اسطمبة'))+btn('library',L('Open pattern','فتح اسطمبة'))+(editing?action('shortcutSave()','Save','حفظ')+btn('export'):''))}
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
