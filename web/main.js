const esc=s=>String(s??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('"','&quot;')
let page='home',settings,list=[],desktopInfo,poll,selected=[],notice
function toast(s){$('toast').textContent=s;$('toast').hidden=false;clearTimeout(notice);notice=setTimeout(()=>$('toast').hidden=true,6000)}
window.onunhandledrejection=e=>toast(e.reason.message)
async function api(action,data={}){
 let r=await fetch('/api/'+action,{method:'POST',headers:{'Content-Type':'application/json','X-Farahat':'1'},body:JSON.stringify(data)})
 if(!r.ok)throw Error((ar?'تعذّر التنفيذ • ':'')+await r.text())
 return r.json()
}
const pages={
 home:[L('Dashboard','الرئيسية'),'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z'],
 new:[L('New digitization','إضافة اسطمبة'),'M4 8V4h4m8 0h4v4m0 8v4h-4m-8 0H4v-4M7 12h10M12 7v10'],
 process:[L('Image processing','استخراج الاسطمبة'),'M3 6h18M3 12h18M3 18h18M8 3v6m8 0v6M6 15v6'],
 editor:[L('Pattern editor','تعديل الاسطمبة'),'M5 5l14 3-4 12L5 5M3 3h4v4H3zm14 3h4v4h-4zm-4 12h4v4h-4z'],
 quality:[L('Quality inspection','فحص الجودة'),'M10 3a7 7 0 1 0 .01 0M15 15l6 6M7 10l2 2 4-4'],
 library:[L('Pattern library','مكتبة الاسطمبات'),'M2 6h8l2 2h10v12H2zM2 11h20'],
 export:[L('Export center','الطباعة والتصدير'),'M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5'],
 help:[L('Editor help','دليل المحرر'),'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18z M9 9a3 3 0 1 1 4 3l-1 1v1m0 3h.1'],
 board:[L('Calibration board','لوح التصوير'),'M3 3h18v18H3zM9 3v18M15 3v18M3 9h18M3 15h18'],
 camera:[L('Camera calibration','ضبط الكاميرا'),'M2 7h5l2-3h6l2 3h5v13H2zM12 9a4 4 0 1 0 .01 0'],
 settings:[L('Settings','الإعدادات'),'M12 3v3m0 12v3M3 12h3m12 0h3M12 6a6 6 0 1 0 .01 0M12 10a2 2 0 1 0 .01 0']
}
function icon(k){return `<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linejoin="round" stroke-linecap="round"><path d="${pages[k][1]}"/></svg>`}
const btn=(k,title=pages[k][0],cls='')=>`<button class="${cls}" onclick="go('${k}')">${icon(k)}${title}</button>`
function shell(html){
 document.body.className=localStorage.theme||''
 document.body.style.zoom=interfaceScale()/100
 $('app').innerHTML=`<nav><div class="brand" dir="ltr"><video id="brand-motion" width="48" height="48" muted loop playsinline preload="none" poster="/web/farhat.png" src="/web/farhat.webm"></video><div>FARAHAT<small>PATTERN DIGITIZER</small></div></div>
 ${Object.keys(pages).map(k=>(k==='home'?`<h4>${L('WORKSPACE','مساحة العمل')}</h4>`:k==='board'?`<h4>${L('CONFIGURATION','التهيئة')}</h4>`:'')+btn(k,pages[k][0],k===page?'on':'').replace('<button ', '<button title="'+esc(pages[k][0])+'" ')).join('')}
 <footer>${desktopInfo?.version?'V'+esc(desktopInfo.version)+' • ':''}${L('Engineering preview','نسخة تجريبية')}</footer></nav>
 <main><header>${workMenus()}<span class="grow"></span><small class="live">● &nbsp;${L('Local workspace','مساحة محلية')}</small><button onclick="switchAppLanguage()">${L('العربية','English')}</button><button onclick="theme()" title="Theme">◐</button></header><div class="content ${page==='editor'?'full':''}">${html}</div></main>`
 syncBrand()
}
async function switchAppLanguage(){
 await chain
 language()
}
function theme(){document.body.className=localStorage.theme=document.body.className?'':'light'}
function stats(m,unit=preferredUnit()){
 const scale=unitFactors[unit]
 return `<h3 dir="ltr">${(m.width/scale).toFixed(2)} × ${(m.height/scale).toFixed(2)} ${unit}</h3><div dir="ltr" class="mono">${(m.area/scale**2).toFixed(1)} ${unit}² &nbsp; P ${(m.perimeter/scale).toFixed(2)} ${unit}<br>${L('Trace fit','انحراف التقريب')} ${m.hausdorff==null?L('unavailable','غير متاح'):'≈ '+(m.hausdorff/scale).toFixed(3)+' '+unit}</div>`}
function thumb(a){
 let [x,y,u,v]=a.bounds
 return `<svg class="thumb" viewBox="${x-8} ${y-8} ${u-x+16} ${v-y+16}"><path d="${a.preview.map(p=>'M'+p.join(' ')+'Z').join(' ')}" fill-rule="evenodd" vector-effect="non-scaling-stroke"/></svg>`
}
async function loadPart(id){
 const existing=parked.findIndex(s=>s.part.id===id)
 if(existing>=0)return switchDocument(existing)
 if(id===part?.id&&suspendedEditor&&unfinishedDrawing())return go('editor')
 await chain
 const next=await api('get',{id})
 if(part&&part.id!==id&&!parkCurrent()&&!allowReplacement())return
 openPart(next)
}
function cards(items,catalog=false){
 return items.map(a=>{
  const m=a.meta||{},vehicle=[m.make,m.model,m.year,m.seat,m.component].filter(Boolean).join(' · ')
  const code=[m.code,m.piece,m.revision].filter(Boolean).join(' / ')
  const hint=catalog&&catalogDuplicates.has(a.id)?`<small class="duplicate-hint">${L('Possible duplicate','تكرار محتمل')}</small>`:''
  const checkbox=catalog||page!=='export'?`<input type="checkbox" aria-label="${L('Select','تحديد')}" value="${a.id}" class="pick" ${catalog&&catalogSelection.has(a.id)?'checked':''}>`:''
  return `<article><button class="tile" onclick="loadPart('${a.id}')">${thumb(a)}<strong>${esc(a.name)}</strong>
  <small>${(a.width/(a.units==='px'?1:unitFactors[preferredUnit()])).toFixed(2)} × ${(a.height/(a.units==='px'?1:unitFactors[preferredUnit()])).toFixed(2)} ${a.units==='px'?'px':preferredUnit()} • v${a.version}</small>
  ${vehicle?`<small>${esc(vehicle)}</small>`:''}${code?`<small dir="auto">${esc(code)}</small>`:''}</button>
  <div class="row"><small>${state(a.status)}</small>${hint}<span class="grow"></span>${checkbox}</div></article>`
 }).join('')
}
function state(s){return ({physical_passed:L('Operator physical sign-off','اعتماد المشغل الميداني'),reviewed:L('Reviewed','تمت المراجعة'),dimensions_passed:L('Two dimensions passed','نجح فحص بُعدين'),failed:L('Check failed','فشل الفحص'),unverified:L('Unverified','غير متحقق')})[s]}
function home(){
 let live=list.filter(a=>!a.archived)
 shell(`<div class="hero"><div><div class="tag">01 &nbsp; / &nbsp; ${L('DIGITIZATION','الرقمنة')}</div><h1>${L('Digitize a pattern','رقمنة باترون')}</h1><p>${L('Import an overhead board photograph to extract editable contours in millimeters.','استورد صورة علوية للوحة لاستخراج حدود قابلة للتحرير بالمليمتر.')}</p><div class="row"><button onclick="newManualPattern()">${L("New drawing","رسم جديد")}</button>${btn('new',L('Import photos','استيراد صور'),'primary')}<button onclick="sample()">▷ &nbsp; ${L('Run synthetic sample','تجربة صورة اصطناعية')}</button></div></div>
 <svg class="figure" viewBox="0 0 380 240" fill="none" stroke="currentColor"><defs><pattern id="grid" width="16" height="16" patternUnits="userSpaceOnUse"><path d="M0 16V0H16" opacity=".22"/></pattern></defs><rect width="380" height="240" fill="url(#grid)"/>
 <g transform="translate(45 38) rotate(-8 150 80)"><path d="M15 22Q80 2 140 12L145 19L150 12Q250 14 275 36L290 128Q225 162 165 142Q104 123 26 148L0 96Z" fill="currentColor" fill-opacity=".12" stroke-width="2"/><path d="M22 30Q85 9 150 21Q245 24 267 42L280 123Q223 150 165 133Q100 114 31 136L10 95Z" stroke-dasharray="6 4"/><path d="M80 80H210l-10 -6m10 6-10 6M0 162v18m0-9h290m0-9v18M302 36h16m-8 0v92m-8 0h16"/>${[[15,22],[140,12],[145,19],[150,12],[275,36],[290,128],[165,142],[26,148],[0,96]].map(([x,y])=>`<rect x="${x-3}" y="${y-3}" width="6" height="6" fill="#16252b"/>`).join('')}</g></svg></div>
 ${recoveryButtons()}
 ${desktopInfo?firstRunGuide():''}
 <div class="summary">${[[L('Active patterns','الباترونات'),live.length],[L('Board • mm','اللوحة • مم'),'1500 × 1500'],[L('Camera profile','ملف الكاميرا'),esc(settings.profile?.name||L('No profile','دون معايرة'))]].map(([k,v])=>`<section><small>${k}</small><h2>${v}</h2></section>`).join('')}</div>
 <div class="row"><h2>${L('Recent patterns','آخر الباترونات')}</h2><span class="grow"></span>${btn('library')}</div>
 ${live.length?`<div class="cards">${cards(live.slice(0,4))}</div>`:`<div class="empty">${icon('library')} ${L('Processed patterns will appear here.','ستظهر القطع هنا بعد المعالجة.')}</div>`}`)
}
function firstRunGuide(){
 const steps=[
  L('Choose English or العربية in the header.','اختر العربية أو English من الشريط العلوي.'),
  L('Your photographs and library are saved on this computer.','تُحفظ الصور والمكتبة على هذا الجهاز.'),
  L('Run the synthetic sample to practice editing and exporting.','شغّل العينة الاصطناعية للتدرّب على التحرير والتصدير.'),
  L('Download and measure the 1500 × 1500 mm board before use.','نزّل لوحة ١٥٠٠ × ١٥٠٠ مم وقِسها قبل الاستخدام.'),
  L('Calibrate your phone camera in its usual capture mode.','اضبط كاميرا الهاتف في وضع التصوير المعتاد.'),
  L('For phone upload, join the same trusted Wi-Fi and scan the temporary QR code.','لرفع الصور من الهاتف اتصل بنفس شبكة Wi-Fi الموثوقة وامسح رمز QR المؤقت.'),
  L('Import an original photo, check the geometry and save your first pattern.','استورد الصورة الأصلية وراجع الحدود واحفظ أول اسطمبة.'),
  L('Download a library backup from Settings. Close the app and use Restore Library to recover or migrate it.','نزّل نسخة المكتبة من الإعدادات. أغلق التطبيق واختر استعادة المكتبة لاسترجاعها أو ترحيلها.')
 ]
 return `<section><details ${localStorage.getItem('guideSeen')?'':'open'} ontoggle="if(!this.open)localStorage.setItem('guideSeen','1')">
 <summary>${L('Getting started','بدء الاستخدام')}</summary><ol>${steps.map(t=>`<li>${t}</li>`).join('')}</ol>
 <p><bdi>${esc(desktopInfo.data)}</bdi></p><div class="row">${btn('board')}${btn('camera')}${btn('new')}${btn('settings')}</div></details></section>`
}
async function sample(){await importFiles([await (await fetch('/sample')).blob()])}
async function importFiles(files,mode=$('import-trace')?.value||'automatic',method=$('import-method')?.value||'auto'){
 stop=false
 importErrors=[]
 if(mode==='manual'){
  if(files.length!==1)return toast(L('Choose one photo to draw on','اختر صورة واحدة للرسم عليها'))
  if(!allowReplacement())return
  method='free'
 }
 for(const f of files){
  try{
   const result=await send(f,'/upload?method='+encodeURIComponent(method)+'&trace='+mode)
   if(mode==='manual')return tracePixel(result.job,true)
  }catch(error){
   if(!stop)importErrors.push({file:f,mode,method,name:f.name||L('Sample','عينة'),message:error.message})
  }
  if(stop)break
 }
 go('process')
}
function retryTransfer(i){
 const {file,mode,method}=importErrors[i]
 return importFiles([file],mode,method)
}
function acquire(){
 shell(`<div class="cols"><section id="drop"><h2>${L('Add a pattern','إضافة اسطمبة')}</h2>
 <button onclick="newManualPattern()">${L('Draw from scratch','رسم اسطمبة جديدة من الصفر')}</button>
 <label>${L('From a photo','من صورة')}<select id="import-trace"><option value="automatic">${L('Automatic extraction','استخراج تلقائي من صورة')}</option><option value="manual">${L('Draw manually on a photo','رسم يدوي فوق صورة')}</option></select></label>
 <label id="import-options">${L('Sizing method','طريقة ضبط المقاسات')}<select id="import-method"><option value="auto">${L('Automatic · board or ordinary photo','تلقائي · لوح تصوير أو صورة عادية')}</option>${methodOptions(['aruco','free'])}<optgroup label="${L('Advanced sizing','ضبط المقاسات المتقدم')}">${methodOptions(['grid','manual','scale'])}</optgroup></select></label>
 <p>JPEG • PNG • TIFF &nbsp; / &nbsp; 40 MiB • 50 MP</p>
 <input id="files" type="file" accept="image/*" multiple onchange="importFiles(this.files)"><p>${L('Drop files here or select a folder','اسحب الصور هنا أو اختر مجلداً')}</p><input type="file" webkitdirectory multiple onchange="importFiles([...this.files].filter(f=>/image/.test(f.type)))"><progress id="progress" max="1"></progress><button onclick="stop=true;transfer?.abort()">${L('Cancel transfer','إلغاء النقل')}</button></section>
 <section><h2>${L('Phone upload','رفع من الهاتف')}</h2><p>${L('Trusted local Wi-Fi only • HTTP • 10 min. Enter laptop IPv4.','شبكة محلية موثوقة فقط • اتصال غير مشفر لعشر دقائق. أدخل عنوان الحاسوب.')}</p><input id="ip" placeholder="192.168.1.20"><button onclick="phone($('ip').value)">QR</button><button onclick="phone($('ip').value,true)">Farhat Capture · HTTPS</button><small>${L('Requires local TLS proxy on 8743. Revoke before switching.', 'يتطلب وكيل HTTPS محلي على 8743. ألغِ الرابط قبل التبديل.')}</small><button onclick="phone('')">${L('Revoke','إلغاء الرابط')}</button><div id="qr"></div></section></div><section><h3>${L('Capture guide','إرشادات التصوير')}</h3><p>${guide}</p>${btn('process')}</section>`)
 $('import-trace').onchange=()=>{
  const manual=$('import-trace').value==='manual'
  $('import-options').hidden=manual
  $('files').multiple=!manual
  $('drop').querySelector('[webkitdirectory]').disabled=manual
 }
 $('drop').ondragover=e=>e.preventDefault();$('drop').ondrop=e=>{e.preventDefault();importFiles(e.dataTransfer.files)}
}
async function phone(address,capture=false){let r=await api('phone',{address,capture});$('qr').innerHTML=r.url?`<img width="200" src="data:image/png;base64,${r.qr}"><small>${esc(r.url)}</small>`:''}
async function handleAttempt(action,job){
 await api(action,{job})
 go('process')
}
function failureHint(j){
 if(/cancel/i.test(j.reason))return L('Cancelled. Retry or remove.','أُلغيت المحاولة. أعدها أو أزلها.')
 if(/frame|border|clip/i.test(j.reason))return L('Edge touches frame. Include a margin or correct the mask.','الحد يلامس الإطار. اترك فراغًا حول القطعة أو صحح التحديد.')
 if(/blur|focus/i.test(j.reason))return L('Blurred image. Steady the camera and retake.','الصورة مهزوزة. ثبّت الهاتف وأعد التصوير.')
 if(j.rectified)return L('No reliable closed outline. Adjust the region or trace by hand.','لم نجد حدودًا مغلقة موثوقة. عدّل منطقة التحديد أو ارسم يدويًا.')
 return L('Cannot interpret the photo. Check the image and sizing method.','تعذر قراءة الصورة أو ضبطها. تحقق من الملف وطريقة تحديد المقاسات.')
}
async function processing(){
 shell('<div id="queue"></div>')
 async function update(){
 let jobs=await (await fetch('/jobs')).json()
 if(!$('queue'))return
 const entries=Object.entries(jobs).sort((a,b)=>b[1].created-a[1].created)
 const failures=entries.filter(([,j])=>j.state==='error'&&!j.dismissed)
 $('queue').innerHTML=(failures.length?`<button id="clear-failed" onclick="handleAttempt('dismiss-failures')">${L('Clear failed attempts','تنظيف المحاولات الفاشلة')} (${failures.length})</button>`:'')+importErrors.map((error,i)=>`<section>${esc(error.name)} · ${esc(error.message)}
 <button onclick="retryTransfer(${i})">${L('Retry','إعادة المحاولة')}</button><button onclick="importErrors.splice(${i},1);go('process')">${L('Dismiss','إلغاء المحاولة')}</button></section>`).join('')+(entries.filter(entry=>!entry[1].direct&&!entry[1].dismissed&&(entry[1].state!=='error'||entry===entries[0])).map(([k,j])=>`<section><div class="row"> ${ar?({queued:'انتظار',inspect:'فحص',calibrate:'معايرة',trace:'تتبع',store:'حفظ',references:'أدخل بيانات المقاسات',done:'اكتمل',error:'تعذرت المعالجة'})[j.state]:j.state} ${j.missing_markers?L('Insufficient markers. Keep all markers visible or choose another method below.','علامات أروكو غير كافية. أظهر العلامات كاملة أو اختر طريقة أخرى أدناه.'):j.state==='error'?failureHint(j):''} ${!['done','error','references'].includes(j.state)?`<button onclick="api('cancel',{job:'${k}'})">×</button>`:''}</div>${inspection({...j,job:k})}<div class="row">${jobAlternatives(k,j)}</div><div class="row">${j.ids.map((id,i)=>`<button onclick="loadPart('${id}')">${L('Edit piece','تحرير القطعة')} ${i+1} ↗</button>`).join('')}</div></section>`).join('')||btn('new'))
 }
 await update();poll=setInterval(update,1500)
}
const formats=['dxf','svg','pdf','a4','a3','json','png','plt']
function links(board=false){
 return formats.filter(f=>!board||!['png','dxf','plt'].includes(f)).map(f=>`<button onclick="downloadFile('${f}',${board})">${f.toUpperCase()}</button>`).join('')
}
async function downloadFile(fmt,b){
 await chain
 let url=b?'/board/'+fmt:'/export/'+fmt+'?dpi='+$('dpi').value+selected.map(id=>'&id='+id).join('')+($('use-cut')?.checked?'&allowance=1':'')+($('use-marks')?.checked?'&marks=1':'')
 if(fmt==='plt')url+='&units='+$('plot-units').value
 let r=await fetch(url)
 if(!r.ok)throw Error(await r.text())
 let a=document.createElement('a');a.href=URL.createObjectURL(await r.blob());a.download=(b?'board':'pattern')+'.'+(!b&&selected.length>1?'zip':['a3','a4'].includes(fmt)?'pdf':fmt);a.click();presentFile(a)
}
function board(){
 shell(`<section><h2>1500 × 1500 mm • ArUco 4×4</h2><p>${L('Preliminary only. Print at actual size. Measure before use. Edit size and centers in mm. Enter actual width, height, references, deviations and measured marker corners by ID, clockwise from top left.','تصميم أولي. اطبع بالحجم الفعلي وقس اللوحة. عدّل حجم العلامة ومراكز العلامات بالمليمتر. أدخل العرض والارتفاع الفعليين والمراجع والانحرافات وزوايا كل علامة مقاسة بترتيب عقارب الساعة من أعلى اليسار.')}</p><div class="row">${links(true)}</div><textarea id="config">${esc(JSON.stringify(settings.board,null,2))}</textarea><button class="primary" onclick="saveSettings({board:JSON.parse($('config').value),profile:null})">${L('Save and deselect lens','حفظ وإلغاء اختيار العدسة')}</button></section>`)
}
async function saveSettings(d){settings=await api('settings',Object.assign({},settings,d));toast(L('Saved','تم الحفظ'))}
function camera(){
 shell(`<section><h2>${L('Lens profiles','ملفات العدسات')}</h2><p>${L('8–25 views of the empty board at different tilts about both axes. Keep camera, lens, crop, resolution and mode fixed. Retake rejected views with at least seven clear markers.','٨ إلى ٢٥ صورة للوحة فارغة بميل مختلف حول المحورين. استخدم نفس الكاميرا والعدسة والقص والدقة والوضع. أعد تصوير اللقطات المرفوضة مع ظهور ٧ علامات واضحة على الأقل.')}</p><select id="profiles" onchange="saveSettings({profile:settings.profiles[this.value]||null})"><option value="">—</option>${settings.profiles.map((p,i)=>`<option value="${i}" ${p.name===settings.profile?.name?'selected':''}>${esc(p.name)} • RMS ${p.rms_px.toFixed(3)} px</option>`).join('')}</select><input id="lens" placeholder="Camera / lens / mode"><input type="file" multiple id="views"><progress max="1" id="progress"></progress><button class="primary" onclick="calibrate()">${L('Calibrate','ضبط الكاميرا')}</button></section>`)
}
async function calibrate(){
 stop=false
 let files=[],name=$('lens').value
 if(!name||settings.profiles.some(p=>p.name===name))throw Error(L('Unique name required','اختر اسماً فريداً'))
 for(let f of $('views').files)files.push((await send(f,'/upload?camera=1')).source)
 let profile
 try{profile=await api('camera',{files,name})}
 catch(error){
  const reason=error.message
  if(reason.includes('tilt'))return toast(L('Retake sharper views with more tilt in both directions.','أعد التصوير بوضوح وميل أكبر في الاتجاهين.'))
  if(reason.includes('7 markers'))return toast(L('Retake at least 8 views with 7 visible markers each.','أعد التقاط ٨ صور على الأقل تظهر في كل منها ٧ علامات واضحة.'))
  if(/resolution|Mixed camera/.test(reason))return toast(L('Use the same lens, resolution and camera settings.','أعد التصوير بنفس العدسة والدقة وإعدادات الكاميرا.'))
  throw error
 }
 await saveSettings({profile,profiles:[...settings.profiles,profile]});camera()
}
function interfaceScale(){return [85,100,115,130].find(value=>value===Number(localStorage.getItem('interfaceScale')))||100}
function setInterfaceScale(value){
 localStorage.setItem('interfaceScale',value)
 document.body.style.zoom=interfaceScale()/100
}
function preferences(){
 shell(`<section><label><input id="animate-brand" type="checkbox" ${localStorage.brandMotion!=='off'?'checked':''} onchange="localStorage.brandMotion=this.checked?'on':'off';syncBrand()">${L('Animate Farahat logo','تشغيل حركة شعار فرحات')}</label><h2>${L("Workspace","مساحة العمل")}</h2><label>${L("Interface font","خط الواجهة")}<select onchange="chooseTypeface(this.value)">${typefaces.map(f=>`<option ${document.body.style.fontFamily===f?"selected":""}>${f}</option>`).join("")}</select></label><label>${L('Interface size','حجم الواجهة')}<select id="interface-scale" onchange="setInterfaceScale(+this.value)">${[85,100,115,130].map(n=>`<option ${n===interfaceScale()?'selected':''} value="${n}">${n}%</option>`).join('')}</select></label></section><section><h2>${L('Drawing','الرسم والتعديل')}</h2><button onclick="shortcutDialog()">${L('Keyboard shortcuts','اختصارات لوحة المفاتيح')}</button>
 <p>${L('Drawing units change the display only.','تغيير الوحدة لا يغيّر مقاسات الاسطمبة.')}</p>
 ${part?.calibration?.units==='px'?unitPicker()+sizeButton(part):part?`<button onclick="go('editor')">${L('Change drawing unit in editor','غيّر وحدة العرض داخل المحرر')}</button>`:''}
 <select id="preferred-unit"  onchange="localStorage.cadUnit=this.value" ${part?'disabled':''}>${['cm','mm','in'].map(u=>`<option ${preferredUnit()===u?'selected':''}>${u}</option>`).join('')}</select></section>
 <section><details><summary>${L('Advanced extraction','إعدادات استخراج الاسطمبة المتقدمة')}</summary><label>${L('Paper brightness threshold','تمييز الورق عن الخلفية')}<input id="threshold" type="number" value="${settings.threshold}"></label><label>${L('Polyline tolerance • mm','دقة رسم الحدود • مم')}<input id="t" type="number" step=".1" value="${settings.t}"></label><button onclick="saveSettings({threshold:+$('threshold').value,t:+$('t').value})">${L('Save','حفظ')}</button></details></section><section><h2>${L("Storage","التخزين")}</h2><a href="/backup">${L('Download full backup','تنزيل نسخة احتياطية كاملة')} ZIP</a></section>`)
}
async function quality(){
 if(part.origin==='manual')return manualQuality()
 if(part.calibration?.units==='px')return pixelQuality()
 let a=part,m=a.metrics,c=a.calibration,v=await api('versions',{id:a.id})
 shell(`${countPanel(a)}<div class="cols"><section><h2>${esc(a.name)}</h2>${stats(m)}${sizeButton(a)}<p>${methodName(c.method)} · ${state(m.status)} • ${L('Check flat, axis-aligned extents independently. Perimeter includes holes.','تحقق مستقلاً من الامتداد على المحورين. يشمل المحيط الفتحات.')}</p>
 ${['width','height','limit'].map((k,i)=>`<label>${L(['Width','Height','Allowed error'][i],['العرض','الارتفاع','الخطأ المسموح'][i])} mm<input type="number" id="${k}" value="${esc(a.physical?.[k])}"></label>`).join('')}
 <label><input type="checkbox" id="review" ${a.reviewed?'checked':''}>${L('I reviewed all edges and separation','راجعت الحدود وانفصال القطع')}</label>
 ${m.delta?`<p>Δ ${m.delta.map(x=>x.toFixed(3))} mm • MAE ${m.mae.toFixed(3)} • RMS ${m.rms.toFixed(3)}</p>`:''}
 ${featureReview(a)}
 ${evidenceForm(a)}${pieceDisposition(a)}
 ${c.method==='dimensions'?L('Manual sizes. Independent verification pending.','مقاسات يدوية بانتظار التحقق المستقل.'):`<h3>${L('Capture','التصوير')}</h3><p>${esc(c.profile?.name||L('No lens correction','دون تصحيح العدسة'))} • ${c.px_mm.toFixed(2)} px/mm<br>${L('Held-out RMS / max','جذر متوسط المربعات / الأقصى لنقاط الفحص')} ${c.check_rms.toFixed(3)} / ${c.check_max.toFixed(3)} mm</p>`}
 <details><summary>${L('Calibration data','بيانات ضبط المقاسات')}</summary><pre>${esc(JSON.stringify(c,null,2))}</pre></details>
 <button onclick="duplicatePattern()">${L('Duplicate','تكرار')}</button> <a href="/original/${a.id}">${L('Download original','تنزيل الأصل')}</a>
 <p>${L('Version history','سجل النسخ')}</p><select id="version">${v.map(n=>`<option>${n}</option>`).join('')}</select><button onclick="restoreVersion()">${L('Restore as new version','استعادة كنسخة جديدة')}</button>
 </section><section>${catalogMetadata(a)}
 <label><input type="checkbox" id="archived" ${a.archived?'checked':''}>${L('Archive','أرشفة')}</label>
 <div class="row"><button class="primary" onclick="review()">${L('Save review','حفظ المراجعة')}</button>${btn('export')}</div></section></div>`)
}
function pieceDisposition(a){
 const rejected=Boolean(a.meta?.extraction_rejected)
 return `<button onclick="setPieceDisposition(${!rejected})">${rejected?
 L('Restore rejected piece','استعادة القطعة المرفوضة'):L('Reject extracted piece','رفض القطعة المستخرجة')}</button>`
}
async function setPieceDisposition(reject){
 const id=part.id
 await api('piece-disposition',{id,reject})
 part=await api('get',{id})
 await quality()
}
function pixelQuality(){
 const a=part
 shell(`<section><h2>${esc(a.name)}</h2>${stats(a.metrics,'px')}${sizeButton(a)}
 <p>${L('Uncalibrated pixel draft. Production export requires calibration and review.','حدد مقاسات الاسطمبة قبل تصديرها للقص')}</p>
 <label>${L('Calibrate original image','خيارات متقدمة لضبط الصورة')}<select id="draft-method">${methodOptions(['grid','manual','scale'])}</select></label>
 <button onclick="recalibrateDraft('${a.id}',$('draft-method').value)">${L('Start calibration','ابدأ ضبط المقاسات')}</button>
 <a href="/original/${a.id}">${L('Download original','تنزيل الأصل')}</a>${pieceDisposition(a)}</section>`)
}
async function manualQuality(){
 const pattern=part,versions=await api('versions',{id:pattern.id})
 shell(`<div class="cols"><section><h2>${esc(pattern.name)}</h2>${stats(pattern.metrics)}
 <p>${L('Manual pattern. No photographic calibration or physical approval. Review the contour to enable digital export.',
 'باترون يدوي بلا معايرة فوتوغرافية أو اعتماد ميداني. راجع الحدود للسماح بالتصدير الرقمي.')}</p>
 <label><input type="checkbox" id="manual-reviewed" ${pattern.reviewed?'checked':''}>
 ${L('I reviewed the cutting outline','راجعت حدود القص')}</label>
 <button onclick="duplicatePattern()">${L('Duplicate','تكرار')}</button> ${btn('export')}
 <label>${L('Version history','سجل النسخ')}<select id="version">${versions.map(v=>`<option>${v}</option>`).join('')}</select></label>
 <button onclick="restoreVersion()">${L('Restore as new version','استعادة كنسخة جديدة')}</button></section>
 <section>${catalogMetadata(pattern)}<label><input type="checkbox" id="archived" ${pattern.archived?'checked':''}>${L('Archive','أرشفة')}</label>
 <button class="primary" onclick="reviewManual()">${L('Save review','حفظ المراجعة')}</button></section></div>`)
}
async function reviewManual(){
 await api('save',{id:part.id,expected_version:part.version,reviewed:$('manual-reviewed').checked,
  archived:$('archived').checked,meta:readCatalogMetadata(part)})
 part=await api('get',{id:part.id})
 manualQuality()
}
async function duplicatePattern(){
 const duplicate=await api('duplicate',{id:part.id})
 await loadPart(duplicate.id)
}
async function restoreVersion(){
 if(part.source){
  return openPart(await api('restore-drawing',{id:part.id,version:+$('version').value,expected_version:part.version}))
 }
 let a=await api('get',{id:part.id,version:+$('version').value})
 a.paths??=a.rings.map(linesFor);a.physical??={};a.reviewed??=false;a.offset??=0
 a.expected_version=part.version
 if(part.construction&&!a.construction)a.construction=[]
 if(part.edge_allowances&&!a.edge_allowances)a.edge_allowances=[]
 await api('save',a);loadPart(a.id)
}
async function review(){
 let d=copy(part);d.reviewed=$('review').checked;d.archived=$('archived').checked
 d.physical=Object.fromEntries(['width','height','limit'].map(k=>[k,+$(k).value]))
 Object.assign(d.physical,{fine_reviewed:$('fineReview')?.checked===true,mode:$('modeCheck').value,board_checked:$('boardCheck').checked,checks:JSON.parse($('checks').value),
 instrument:$('instrument').value,uncertainty:+$('uncertainty').value,record:$('record').value,protocol:$('protocol').checked})
 d.meta=readCatalogMetadata(d)
 await api('save',d);part=await api('get',{id:d.id});quality()
}
function exportsPage(){
 shell(`<section><h2>${selected.length} • ${L('Saved patterns','باترونات محفوظة')}</h2><p>${L('Check geometry before cutting. Print at 100% with fit disabled. Measure the 100 mm ruler. PNG is preview only.','راجع الحدود قبل القص. اطبع بنسبة ١٠٠٪ دون ملاءمة وقس مسطرة ١٠٠ مم. الصورة للمعاينة فقط.')}</p>
 <label><input type="checkbox" id="use-cut">${L('Use reviewed closed outer allowance as CUT. Original becomes STITCH. JSON keeps project geometry.','تصدير البدل الخارجي المغلق المراجع كحد قص والأصل كخط خياطة. يحتفظ JSON بالمشروع الأصلي.')}</label>
 <label><input type="checkbox" id="use-marks">${L('Include matching crosses on ASSEMBLY layers (draw only)','إضافة علامات المطابقة على طبقات ASSEMBLY للرسم فقط')}</label>
 <label>${L('PLT pen plot only · units/mm · pens 1 outlines, 2 guides · check device limits','PLT رسم فقط · وحدة/مم · قلم ١ حدود، ٢ أدلة · تحقق من حدود الجهاز')}<select id="plot-units"><option>40</option><option>20</option></select></label>
 <label>PNG DPI<input type="number" id="dpi" value="96"></label><div class="row">${links()}</div></section><div class="cards">${cards(list.filter(a=>selected.includes(a.id)))}</div>`)
}
async function go(k,direction){
 clearInterval(poll)
 await chain
 if(unfinishedDrawing()&&['quality','export'].includes(k)){
  toast(L('Finish the open drawing first, or press Escape to cancel it.','أغلق الرسم أولاً أو اضغط Escape لإلغائه.'))
  return
 }
 if(page==='editor'){
  if(k==='editor')return
  suspendEditor()
 }
 if(part?.practice&&k!=='editor'){
  if(k==='quality'||k==='export'){
   toast(L('Practice has no saved pattern to review or export.','مساحة التدريب بلا باترون محفوظ للمراجعة أو التصدير.'))
   return
  }
  part=practicePrevious
  practicePrevious=null
 }
 const ids=page==='library'?[...catalogSelection]:[...document.querySelectorAll('.pick:checked')].map(e=>e.value)
 if(k==='export'&&page!=='export')selected=ids.length?ids:part?.id?[part.id]:[]
 if((['quality','editor'].includes(k)&&!part)||(k==='quality'&&part?.scratch)||(k==='export'&&!selected.length)){toast(L('Open or select a pattern first','افتح أو اختر باترون أولاً'));k='library'}
 settings=await api('settings')
 if(['home','library','export'].includes(k))list=await api('list')
 if(page&&page!==k){if(!direction)futureVisits.length=0;(direction==="back"?futureVisits:visits).push(page)}
 page=k
 return ({home,new:acquire,process:processing,editor:resumeEditor,quality,library,export:exportsPage,help:()=>shell(helpMarkup()),board,camera,settings:preferences})[k]()
}
fetch('/desktop-info').then(r=>r.ok?r.json():null).then(info=>{desktopInfo=info;return go('home')},()=>go('home'))
async function repair(job){
 clearInterval(poll)
 const j=(await (await fetch('/jobs')).json())[job],b=j.settings.board
 const free=j.method==='free'
 let region=j.settings.region||null,start=null,selecting=false,revision=0
 let strokes=structuredClone(j.settings.strokes||[]),drawing=false
 const controls=free?`<div class="row">
 <button id="region">${L('Drag around piece','اسحب حول القطعة')}</button>
 <button id="whole">${L('Whole photo','الصورة كاملة')}</button>
 <label>${L('Paper level · blank for auto','تمييز الورق · اتركه فارغًا للتلقائي')}<input id="paper-level" type="number" min="1" max="254" placeholder="${L('Auto','تلقائي')}"  value="${j.settings.paper_level??''}"></label>
 <button id="preview-mask">${L('Preview outlines','معاينة الحدود')}</button>
 <output id="mask-result" role="status"></output>
 <button id="use-auto" hidden>${L('Use automatic separation','استخدام الفصل التلقائي')}</button></div>`:''

 shell(`${controls}<div class="row"><button id="fg" class="on">${L('Paper','ورق')}</button><button id="bg">${L('Board','لوحة')}</button><input id="size" type="range" min="1" max="50" value="6"> ${free?'px':'mm'}<button id="back">↶</button><button class="primary" id="apply">${L('Trace new copies','تتبّع نسخاً جديدة')}</button></div><small>${L('Paint only visible evidence. Manual masks override the shadow guard.','حدّد المناطق المرئية فقط. التعديل اليدوي يتجاوز فحص الظل.')}</small>
 <svg id="mask" style="width:100%;height:68vh;touch-action:none;cursor:crosshair" viewBox="0 0 ${b.width} ${b.height}"><image href="/image/${job}${free?'?original=1':''}" width="${b.width}" height="${b.height}" preserveAspectRatio="none"/><g id="outlines"></g><g id="selection-box"></g><g id="ink"></g></svg>`)
 let svg=$('mask')
 const paint=()=>$('ink').innerHTML=strokes.map(([points,d,f])=>`<polyline stroke="${f?'#3ecbaa':'#ff6744'}" opacity=".7" stroke-linecap="round" fill="none" points="${points.join(' ')}" stroke-width="${d}"/>`).join('')
 const point=e=>{let p=new DOMPoint(e.clientX,e.clientY).matrixTransform(svg.getScreenCTM().inverse());return [Math.max(0,Math.min(b.width,p.x)),Math.max(0,Math.min(b.height,p.y))]}
 const options=()=>({job,strokes,region,paper_level:$('paper-level')?.value?+$('paper-level').value:null})
 function invalidate(){
  revision++
  $('outlines').innerHTML=''
  if(free){
   $('mask-result').textContent=''
   $('use-auto').hidden=true
   $('apply').disabled=$('preview-mask').disabled
  }
  $('selection-box').innerHTML=region?`<rect x="${region[0]}" y="${region[1]}" width="${region[2]-region[0]}" height="${region[3]-region[1]}" fill="none" stroke="orange" stroke-width="2" vector-effect="non-scaling-stroke"/>`:''
 }
 if(free){
  $('region').onclick=()=>{selecting=true;$('region').classList.add('on')}
  $('whole').onclick=()=>{region=null;selecting=false;$('region').classList.remove('on');invalidate()}
  $('paper-level').oninput=invalidate
  $('use-auto').onclick=()=>{
   $('paper-level').value=''
   $('use-auto').hidden=true
   $('mask-result').textContent=L('Automatic separation selected. Check holes and edges before applying.','تم اختيار الفصل التلقائي. راجع الفتحات والحواف قبل التطبيق.')
   $('apply').disabled=false
  }
  $('preview-mask').onclick=async()=>{
   invalidate()
   const token=revision
   const button=$('preview-mask')
   button.disabled=true
   $('apply').disabled=true
   let blocked=true
   try{
    const result=await api('preview-mask',options())
    if(token!==revision||!svg.isConnected)return
    $('outlines').innerHTML=result.rings.map(r=>`<polygon points="${r.join(' ')}" fill="#00e89d" fill-opacity=".16" stroke="#00e89d" stroke-width="2" vector-effect="non-scaling-stroke"/>`).join('')
    $('mask-result').textContent=result.exterior_only?exteriorNotice():result.count+L(' · Check holes and notches, then trace copies',' · راجع الفتحات والشقوق ثم استخرج نسخًا')
    blocked=result.alternative
    if(blocked){
     $('mask-result').textContent=L('The brightness mask reached the frame. Showing an automatic alternative only. ','قناع السطوع وصل للحافة. المعروض بديل تلقائي للمراجعة فقط. ')+$('mask-result').textContent
     $('use-auto').hidden=false
    }
   }catch(error){
    if(token===revision&&svg.isConnected)$('mask-result').textContent=error.message
   }finally{
    button.disabled=false
    if(svg.isConnected)$('apply').disabled=token===revision&&blocked
   }
  }
  invalidate()
 }
 $('fg').onclick=$('bg').onclick=e=>{selecting=false;$('region')?.classList.remove('on');for(let k of ['fg','bg'])$(k).classList.toggle('on',k===e.target.id)}
 svg.onpointerdown=e=>{svg.setPointerCapture(e.pointerId);invalidate()
  if(selecting){start=point(e);return}
  drawing=true;strokes.push([[point(e),point(e)],+$('size').value,$('fg').classList.contains('on')]);paint()}
 svg.onpointermove=e=>{
  if(start){
   const [x,y]=point(e)
   region=[Math.min(x,start[0]),Math.min(y,start[1]),Math.max(x,start[0]),Math.max(y,start[1])].map(Math.round)
   invalidate()
  }
  if(drawing){strokes.at(-1)[0].push(point(e));paint()}}
 svg.onpointerup=svg.onpointercancel=()=>{
  drawing=false
  start=null
  selecting=false
  $('region')?.classList.remove('on')
  invalidate()
 }
 $('back').onclick=()=>{strokes.pop();invalidate();paint()}
 $('apply').onclick=async()=>{await api('repair',options());go('process')}
 paint()
}
function inspection(j){
 if(!j.rectified)return ''
 let i=j.inspection
 if(j.method&&j.method!=='aruco')return `${j.method==='free'?L('Check boundaries, then set sizes. If incomplete, select a region or adjust paper level.','راجع الحدود ثم حدّد المقاسات. إذا نقصت الحدود، حدّد المنطقة أو اضبط تمييز الورق.'):''}${componentText(j.components)}<button onclick="repair('${j.job}')">${L('Assisted correction · mask brush','تصحيح مساعد · فرشاة القناع')}</button>`
 return `${componentText(j.components)}<small>${i.shape.join(' × ')} • ${L('Focus','التركيز')} ${i.focus.toFixed(1)} • ${L('Contrast','التباين')} ${i.contrast.toFixed(1)} • ${i.warnings.length?L('Warnings','تنبيهات')+' '+i.warnings.map(w=>ar?({lens:'غياب معايرة العدسة',markers:'علامات ناقصة',blur:'ضبابية',exposure:'تعريض',sampling:'دقة محلية منخفضة',identity:'هوية العدسة غير مؤكدة',residual:'خطأ إسقاط',profile_rms:'خطأ العدسة',holdout:'نقاط ناقصة'})[w]:w).join(', '):L('Inspection passed','تم الفحص')}</small> <button onclick="repair('${j.job}')">${L('Correct mask','تعديل القناع')}</button>`
}
function exteriorNotice(){
 return L('Draft: compare dark strokes at edges, openings and notches against the original. Correct any mismatch before approval.',
 'مسودة. راجع خطوط القلم عند الحواف والفتحات والشقوق على الصورة الأصلية وصحّح الحدود قبل الاعتماد.')
}
// Nearby marks share a review box. Keep every original location in the record.
function reviewGroups(c){
 const bins=new Map()
 for(const [x,y,w,h] of c.uncertain){
  const key=[Math.floor(x/96),Math.floor(y/96)].join('/')
  const [l,t,r,b]=bins.get(key)||[x,y,x+w,y+h]
  bins.set(key,[Math.min(x,l),Math.min(y,t),Math.max(r,x+w),Math.max(b,y+h)])
 }
 return [...bins.values()]
}
function componentText(c){
 if(!c)return ''
 const flags=c.warnings.map(k=>({
   printed_background:L('Printed lines detected. Check every edge','خطوط مطبوعة، راجع كل حد'),
   selected_region:L('Selected region only','المنطقة المحددة فقط'),
   verify_separation:L('Check for touching or overlapping sheets','تحقق من التلامس والتراكب'),
   check_marker_zones:L('Inspect excluded marker zones for hidden pieces','راجع مناطق العلامات المستبعدة'),
   fine_review:L('Check flagged fine details in Quality inspection','راجع التفاصيل الدقيقة المحددة في فحص الجودة'),
   small:L('Small component retained','تم الاحتفاظ بقطعة صغيرة'),
   unresolved_marks:L('Possible axis text or missed components','قد تكون أرقام محاور أو قطعاً مفقودة'),
   manual_mask:L('Manual mask','قناع يدوي'),
   repaired:L('Pixel contour corrected. Review the repair log','تم تصحيح أثر بكسل. راجع السجل')
 })[k]||esc(k))
 if(c.exterior_only)flags.unshift(exteriorNotice(),L('Review groups','مجموعات المراجعة')+' '+reviewGroups(c).length)
 return `<p><b>${L('Traced pieces','القطع المستخرجة')} • ${c.count}</b> &nbsp; ${L('Unresolved marks','علامات غير محسومة')} • ${c.uncertain.length}<br>${flags.join(' • ')}</p>`
}
function countPanel(a){
 const c=a.calibration.components
 if(!c&&a.transformed)return ''
 if(!c)return `<p>${L('Legacy trace • count unknown. Reprocess to check exclusions.','تتبع سابق. أعد المعالجة للتحقق من العدد.')}</p>`
 return `<section>${componentText(c)}<details><summary>${L('Inspect full board and marked regions','فحص اللوحة كاملة والمناطق المحددة')}</summary>
 <svg style="width:100%" viewBox="0 0 ${a.calibration.board.width} ${a.calibration.board.height}"><image width="100%" height="100%" preserveAspectRatio="none" href="/image/${a.job}"/>
 ${c.boxes_mm.map(([x,y,w,h])=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" stroke="#00efac" stroke-width="2" fill="none"/>`).join('')}
 ${c.uncertain.map(([x,y])=>`<circle cx="${x}" cy="${y}" r="7" stroke="orange" stroke-width="2" fill="none"/>`).join('')}</svg></details>
 ${a.count_check?`<b id="confirmed">✓ ${L('Count confirmed','تم تأكيد العدد')} • ${a.count_check.total}</b>`:`<label>${L('Actual number of paper pieces','عدد القطع الفعلي')}<input id="total" type="number" min="1"></label><label><input type="checkbox" id="separate">${L('I checked separation, visibility and all small details against the paper. Thin features can disappear entirely.','تحققت من الانفصال ووضوح القطع وقارنت التفاصيل الصغيرة بالورق. قد تختفي التفاصيل الرفيعة تماماً.')}</label><button id="confirmCount" onclick="confirmCount()">${L('Confirm count','تأكيد العدد')}</button>`}</section>`
}
async function confirmCount(){
 part.count_check=await api('confirm',{id:part.id,total:+$('total').value,separate:$('separate').checked})
 $('confirmCount').closest('section').outerHTML=countPanel(part)
}
function featureReview(a){
 const features=a.fine_features
 if(!features?.length)return ''
 const labels={
  spur:L('Possible missing sharp point','طرف حاد محتمل لم يتم تتبعه'),
  mark:L('Possible missing hole or ink mark','ثقب محتمل أو أثر حبر'),
  hole:L('Hole','ثقب'),point:L('Point','طرف حاد'),
  cut:L('Notch or slot','شق أو فتحة')
 }
 return `<h3>${L('Manual review required','المراجعة اليدوية مطلوبة')}</h3>
 <p>${L('Fine details may be incomplete. Compare the original paper with this version. Measure each tip, depth, opening and hole. Retake if uncertain.','قد تكون التفاصيل الدقيقة ناقصة. قارن هذه النسخة بالورق الأصلي. قس كل رأس وعمق وعرض فتحة وقطر ثقب. أعد التصوير عند الشك.')}</p>
 <details open><summary>${L('Source locations and local sampling','مواضع التفاصيل في الأصل ودقة أخذ العينات المحلية')} • ${features.length}</summary>
 ${features.map(f=>`<p>${labels[f.kind]}${f.additional?' (+'+f.additional+')':''} • <bdi>(${f.position.map(x=>x.toFixed(1)).join(', ')}) mm • ${f.rate.toFixed(2)} px/mm</bdi><br>
 ${f.model==='inspect'?L('Unresolved. No reliable measurement.','غير محسوم. لا يوجد قياس موثوق.'):f.fragment_rings?L('Possible detached tip or separate hole. Check topology.','قد يكون رأساً منفصلاً أو ثقباً مستقلاً. راجع اتصال الحدود.'):f.limited?L('Limited image detail. The tip or width may be lost.','تفاصيل الصورة محدودة. قد يضيع الرأس أو العرض.'):L('Verify on paper.','تحقّق على الورق.')}</p>`).join('')}</details>
 <label><input type="checkbox" id="fineReview" ${a.physical?.fine_reviewed?'checked':''}>${L('I compared all fine details against the original. Check the edge review box too before export.','قارنت جميع التفاصيل الدقيقة بالأصل. حدّد أيضاً مراجعة الحدود قبل التصدير.')}</label>`
}
function evidenceForm(a){
 const c=a.calibration,m=a.physical||{},v=a.metrics.validation||{}
 return `<h3>${L('Evidence for this version','أدلة هذه النسخة')}</h3>
 ${[['calibration','Calibration checks','فحوص ضبط المقاسات'],['dimensions','Bounding dimensions','الأبعاد الخارجية'],['contour','Contour review','مراجعة الحدود'],['shape','Independent distances','قياسات مستقلة']].map(([k,en,ar])=>`<div>${v[k]?'✓':'—'} ${L(en,ar)}</div>`).join('')}
 <b>${L('Full physical validation','التحقق الميداني الكامل')} • ${v.full==='operator_passed'?L('Signed by operator','اعتماد المشغل'):v.failed?L('Failed','فشل'):L('Pending','قيد الانتظار')}</b>
 <p>${esc(c.warnings?.join(' • '))} ${c.sampling?L('Minimum sampling','أقل دقة')+' '+c.sampling.minimum.toFixed(2)+' px/mm':''}</p>
 ${c.sampling?samplingTable(c.sampling):''}
 <p>${L('Edge refinement • max sampled shift','تدقيق الحافة • أكبر انحراف مقاس')} ${a.refinement_mm?.toFixed(3)??'—'} mm</p>
 ${a.fallback?.length?`<p>${L('Raw polyline fallback • rings','الرجوع للحدود الأصلية • الحلقات')} ${a.fallback.join(', ')}</p>`:''}
 ${a.repair?`<p>${L('Pixel repair','تصحيح بكسل')} Δ ${a.repair.hausdorff_mm.toFixed(4)} mm</p>`:''}
 <details><summary>${L('Independent measurements and sign-off','القياسات المستقلة والاعتماد')}</summary>
 <label>${L('Confirmed camera mode • exact profile name','وضع الكاميرا المؤكد • اسم الملف المطابق')}<input id="modeCheck" value="${esc(m.mode)}"></label>
 <label><input type="checkbox" id="boardCheck" ${m.board_checked?'checked':''}>${L('Board measured independently','قياس مستقل للوحة')}</label>
 <label>${L('Instrument','الأداة')}<input id="instrument" value="${esc(m.instrument)}"></label>
 <label>${L('Uncertainty mm','عدم اليقين مم')}<input id="uncertainty" type="number" min="0" step=".01" value="${esc(m.uncertainty)}"></label>
 <p>${L('Three independent boundary distances or more. Each entry uses [[x1,y1],[x2,y2],measured mm].','ثلاث قياسات بين نقاط الحدود على الأقل. صيغة كل صف [[س١،ص١],[س٢،ص٢],القياس] بأرقام وفواصل إنجليزية.')}</p>
 <textarea style="height:100px" id="checks">${esc(JSON.stringify(m.checks||[]))}</textarea>
 <pre>${esc(JSON.stringify(a.metrics.landmarks||[]))}</pre>
 <label>${L('Signed test record ID','مرجع سجل الاختبار الموقّع')}<input id="record" value="${esc(m.record)}"></label>
 <label><input id="protocol" type="checkbox" ${m.protocol?'checked':''}>${L('I completed the physical protocol, repeats, ruler and printed overlay.','أتممت التحقق الميداني والتكرار وفحص المسطرة والمطابقة المطبوعة.')}</label>
 </details>`
}
function samplingTable(s){
 return `<details><summary>${L('Local sampling • weakest direction','أقل دقة محلية حسب الاتجاه')} px/mm</summary>
 <div dir="ltr" style="overflow:auto"><table>${s.map.map(row=>'<tr>'+row.map(n=>`<td style="background:${n<1.25?'#bf71234a':'#289c8240'};padding:3px">${n.toFixed(2)}</td>`).join('')+'</tr>').join('')}</table></div></details>`
}
