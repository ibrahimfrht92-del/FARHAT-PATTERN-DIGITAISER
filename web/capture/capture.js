'use strict'
const view=$('view'), tell=text=>$('status').textContent=text
let track, generation=0
$('tips').textContent=guide
$('start').textContent=L('Start camera','فتح الكاميرا')
$('shoot').textContent=L('Capture','تصوير')
$('end').textContent=L('Stop','إيقاف')
function closeCamera(){
 generation++
 stable=0;previous=null;tilt=null;$('quality').textContent=$('markers').textContent=$('angles').textContent='';$('auto').checked=false;$('modes').replaceChildren()
 view.srcObject?.getTracks().forEach(t=>t.stop())
 view.srcObject=null
 track=null
 $('shoot').disabled=true
 $('start').disabled=false
 $('info').textContent=''
}
$('end').onclick=closeCamera
document.addEventListener('visibilitychange',()=>{if(document.hidden)closeCamera()})
window.addEventListener('pagehide',closeCamera)
$('start').onclick=async()=>{
 closeCamera()
 const session=generation
 $('start').disabled=true
 try{
  const stream=await navigator.mediaDevices.getUserMedia({audio:false,video:{facingMode:{ideal:'environment'},width:{ideal:4096},height:{ideal:3072}}})
  if(session!==generation){stream.getTracks().forEach(t=>t.stop());return}
  view.srcObject=stream
  track=stream.getVideoTracks()[0]
  track.onended=closeCamera
  await view.play()
  if(session!==generation)return
  const s=track.getSettings()
 modes()
  $('info').textContent=track.label+' · '+s.width+' × '+s.height
  $('shoot').disabled=!window.ImageCapture?.prototype.takePhoto
  tell($('shoot').disabled?L('Use original file selection','اختر ملف الصورة الأصلية'):L('Preview only • check framing','معاينة فقط • راجع الإطار'))
 }catch{
  if(session===generation){
   closeCamera()
   tell(L('Check HTTPS, camera access and permissions','تحقق من HTTPS وإذن الكاميرا وتوفرها'))
  }
 }
}

let key='', tilt=null, tiltAt=0, previous, checking=false, stable=0, lastCheck=0, busy=false
const frame=document.createElement('canvas')
const ctx=frame.getContext('2d',{willReadFrequently:true})
$('controls').innerHTML=`<button id="level">${L('Enable level','تفعيل الميزان')}</button>
<span id="angles"></span><p><label><input type="checkbox" id="inspect">${L('Send small previews to paired laptop for marker checks','إرسال معاينات صغيرة للحاسوب المرتبط لفحص العلامات')}</label></p>
<output id="markers"></output><output id="quality"></output>`
$('level').onclick=async()=>{
 try{
  if(DeviceOrientationEvent.requestPermission && await DeviceOrientationEvent.requestPermission()!=='granted')throw Error()
  window.addEventListener('deviceorientation',updateTilt)
  $('angles').textContent=L('Waiting for sensor','انتظار الحساس')
 }catch{$('angles').textContent=L('Sensor unavailable','الحساس غير متاح')}
}
function updateTilt(e){
 if(!track||![e.beta,e.gamma].every(Number.isFinite))return
 tilt=[e.beta,e.gamma]
 tiltAt=Date.now()
 $('angles').textContent=tilt.map(n=>n.toFixed(1)+'°').join(' / ')
}
async function check(){
 if(!track||!view.videoWidth||checking||busy)return
 const id=generation
 checking=true
 try{
  const scale=Math.min(1,1024/Math.max(view.videoWidth,view.videoHeight))
  frame.width=view.videoWidth*scale
  frame.height=view.videoHeight*scale
  ctx.drawImage(view,0,0,frame.width,frame.height)
  const {width:w,height:h}=frame, pixels=ctx.getImageData(0,0,w,h).data
  let n=0,light=0,white=0,dark=0,motion=0,edge=0
  const sample=[]
  for(let y=1;y<h-1;y+=5)for(let x=1;x<w-1;x+=5){
   const i=(y*w+x)*4+1,v=pixels[i]
   light+=v;white+=v>=253;dark+=v<=18
   edge+=(2*v-pixels[i-4]-pixels[i+4])**2
   motion+=Math.abs(v-(previous?.[n]??-255))
   sample.push(v);n++
  }
  previous=sample
  const warnings=[]
  if(!tilt||Date.now()-tiltAt>2500||tilt.some(v=>Math.abs(v)>3))warnings.push(L('Check level','راجع الاستواء'))
  if(motion/n>5)warnings.push(L('Hold still','ثبّت الهاتف'))
  if(light/n<60||dark/n>.35)warnings.push(L('Check shadows','راجع الظلال والإضاءة'))
  if(white/n>.08)warnings.push(L('Reduce glare','قلل الانعكاس'))
  if(edge/n<40)warnings.push(L('Check focus','راجع التركيز'))
  let board=false
  if(key&&$('inspect').checked){
   const body=await new Promise(r=>frame.toBlob(r,'image/jpeg',.9))
   if(id!==generation||!$('inspect').checked)return
   const response=await fetch('inspect',{method:'POST',body,headers:{'X-Capture':key},signal:AbortSignal.timeout(3500)})
   if(!response.ok)throw Error()
   const info=await response.json()
   if(id!==generation||!$('inspect').checked)return
   board=info.visible
   $('markers').textContent=L('Found ','ظاهر ')+info.ids.join(',')+L(' • Missing ',' • ناقص ')+info.missing.join(',')
  }else $('markers').textContent=''
  if(!board)warnings.push(L('Check full board and piece edges','راجع ظهور اللوح والقطعة بالكامل'))
  if(warnings.length||Date.now()-lastCheck>2000)stable=0
  lastCheck=Date.now()
  stable=warnings.length?0:stable+1
  $('quality').textContent=warnings.join(' · ')||(stable>=3?L('Preview stable • verify edges','معاينة مستقرة • راجع الحواف'):L('Hold still','ثبّت الهاتف'))
  if(stable>=3&&$('auto')?.checked&&!$('shoot').disabled){$('auto').checked=false;$('shoot').click()}
 }catch{
  stable=0
  $('markers').textContent=''
  $('quality').textContent=L('Cannot check board. Reconnect or renew QR.','تعذر فحص اللوح. راجع الاتصال أو جدد الرمز.')
 }finally{checking=false}
}
setInterval(check,850)

$('controls').insertAdjacentHTML('beforeend',`<label><input type="checkbox" id="auto">${L('One automatic shot after stable checks (requires level and board checks)','صورة تلقائية واحدة بعد الاستقرار وفحص الميزان واللوح')}</label><section id="modes"></section>`)
function modes(){
 const caps=track.getCapabilities?.()||{}
 for(const [name,title] of [['focusMode',L('Focus','تركيز')],['exposureMode',L('Exposure','تعريض')],['whiteBalanceMode',L('White balance','توازن الأبيض')]]){
  if(!caps[name]?.length)continue
  const field=document.createElement('select')
  field.add(new Option(title,''))
  for(const mode of caps[name])field.add(new Option(mode,mode))
  field.onchange=async()=>{
   if(!field.value)return
   try{
    await track.applyConstraints({advanced:[{[name]:field.value}]})
    if(track.getSettings()[name]!==field.value)throw Error()
    stable=0
   }catch{field.value='';tell(L('Setting not confirmed','تعذر تأكيد الإعداد'))}
  }
  $('modes').append(field)
 }
}
$('shoot').onclick=async()=>{
 if(busy||!track)return
 const camera=new ImageCapture(track), settings=track.getSettings()
 busy=true
 try{
  const blob=await camera.takePhoto()
  if(!blob.size)throw Error()
  await retain(blob,{settings,level:tilt,preview:$('quality').textContent,markers:$('markers').textContent})
 }catch{tell(L('Capture or storage failed. Check space or select original file.','تعذر التصوير أو الحفظ. راجع المساحة أو اختر الملف الأصلي.'))}
 finally{replacing=null;busy=false;stable=0}
}

$('queue').innerHTML=`<section><input type="password" autocomplete="off" id="link" placeholder="${L('New QR link','رابط QR جديد')}"><button id="pair">${L('Pair','ربط')}</button><span id="paired"></span></section>
<progress value="0" max="1" id="progress"></progress>`
function pair(text){
 try{
  const u=new URL(text)
  if(!isSecureContext||u.origin!==location.origin||u.pathname!=='/capture/'||!/^#[\w-]{8,64}$/.test(u.hash))throw Error()
  key=u.hash.slice(1)
  $('paired').textContent=L('Code loaded • 10 minutes from issue','تم إدخال الرمز • ١٠ دقائق من إنشائه')
 }catch{key='';$('paired').textContent=L('Use a new QR link for this laptop','استخدم رابطًا جديدًا لنفس الحاسوب')}
 $('link').value=''
}
$('pair').onclick=()=>pair($('link').value)
function acceptLink(){
 if(location.hash){pair(location.href);history.replaceState(null,'','./')}
}
acceptLink()
window.addEventListener('hashchange',acceptLink)

$('queue').insertAdjacentHTML('beforeend',`<section>
<label>${L('Vehicle / session','السيارة / الجلسة')} <input id="session" list="sessions" maxlength="80"></label><datalist id="sessions"></datalist>
<label>${L('Piece','القطعة')} <input id="piece" maxlength="80"></label>
<label>${L('Original files','الصور الأصلية')} <input type="file" id="files" accept="image/jpeg,image/png" multiple></label>
<button id="batch">${L('Send pending in session','إرسال المعلق بالجلسة')}</button></section>
<div id="items"></div><img id="preview" alt="">`)
$('session').value=localStorage.lastSession||new Date().toISOString().slice(0,10)
const database=new Promise((resolve,reject)=>{
 const open=indexedDB.open('farhat-capture',1)
 open.onupgradeneeded=()=>open.result.createObjectStore('shots',{keyPath:'id'})
 open.onsuccess=()=>resolve(open.result)
 open.onerror=()=>reject(open.error)
})
async function store(method,arg){
 const db=await database
 return new Promise((resolve,reject)=>{
  const tx=db.transaction('shots',method.startsWith('get')?'readonly':'readwrite')
  const request=tx.objectStore('shots')[method](arg)
  tx.oncomplete=()=>resolve(request.result)
  tx.onabort=()=>reject(tx.error)
 })
}
let replacing=null,sending=false
const sessionName=()=>$('session').value.trim()||'1'
async function retain(blob,meta){
 const id=replacing||crypto.randomUUID()
 if(blob.type==='image/jpeg'||blob.type==='image/png'){
  const photo=new Image(),src=URL.createObjectURL(blob)
  try{photo.src=src;await photo.decode();meta.width=photo.naturalWidth;meta.height=photo.naturalHeight}
  finally{URL.revokeObjectURL(src);photo.removeAttribute('src')}
 }
 const row={id,session:sessionName(),name:$('piece').value.trim()||blob.name||new Date().toLocaleTimeString(),time:Date.now(),blob,meta}
 await store('put',row)
 replacing=null
 $('piece').value=''
 tell(L('Saved locally • review before sending','حُفظت محليًا • راجع قبل الإرسال'))
 show(blob)
 await refresh()
}
function show(blob){
 URL.revokeObjectURL($('preview').src)
 $('preview').src=blob?URL.createObjectURL(blob):''
 if(!blob)$('preview').removeAttribute('src')
}
async function uploadRows(rows){
 if(!key)return tell(L('Scan or paste a new QR link','امسح أو الصق رابط QR جديد'))
 if(sending||replacing)return
 sending=true
 try{
  for(const row of rows){
   if(row.sha)continue
   $('progress').value=0
   tell(row.name)
   const result=await send(row.blob,'send',key)
   await store('put',{...row,sha:result.sha,job:result.job})
   tell(L('Received • SHA-256 verified','تم الاستلام • البصمة متطابقة'))
  }
 }catch{tell(L('Receipt unconfirmed. Check network, file and code. Retry pending.','الاستلام غير مؤكد. راجع الشبكة والملف والرمز وأعد إرسال المعلق.'))}
 finally{sending=false;await refresh()}
}
async function refresh(){
 const rows=await store('getAll')
 $('sessions').replaceChildren(...[...new Set(rows.map(r=>r.session))].map(n=>new Option(n,n)))
 const visible=rows.filter(r=>r.session===sessionName()).sort((a,b)=>b.time-a.time)
 $('items').replaceChildren()
 $('batch').onclick=()=>uploadRows(visible)
 for(const row of visible){
  const section=document.createElement('section')
  section.textContent=row.name+' · '+(row.meta.width?row.meta.width+'×'+row.meta.height+' · ':'')+(row.sha?'✓ SHA-256':L('Pending','معلقة'))
  const action=(label,fn)=>{
   const b=document.createElement('button')
   b.textContent=label;b.onclick=fn;section.append(b)
  }
  action(L('Preview','معاينة'),()=>show(row.blob))
  if(!row.sha){
   action(L('Send','إرسال'),()=>uploadRows([row]))
   action(L('Retake','إعادة تصوير'),()=>{
    if(sending||busy||!track||$('shoot').disabled)return tell(L('Start a supported camera first','افتح كاميرا تدعم التصوير أولاً'))
    if(confirm(L('Replace this local shot?','استبدال هذه الصورة المحلية؟'))){
     replacing=row.id;$('piece').value=row.name;$('shoot').click()
    }
   })
  }
  action(L('Delete','حذف'),async()=>{
   if(!sending&&!busy&&confirm(L('Delete local original?','حذف الأصل المحلي؟'))){await store('delete',row.id);show(null);refresh()}
  })
  $('items').append(section)
 }
}
$('files').onchange=async()=>{
 if(busy)return
 busy=true
 try{for(const f of $('files').files)await retain(f,{source:'file'})}
 catch{tell(L('Check storage space','راجع مساحة التخزين'))}
 finally{busy=false;$('files').value=''}
}
$('session').onchange=()=>{localStorage.lastSession=sessionName();show(null);refresh()}
refresh().catch(()=>tell(L('Local storage unavailable','التخزين المحلي غير متاح')))

if(isSecureContext&&'serviceWorker' in navigator){
 navigator.serviceWorker.register('./sw.js').catch(()=>tell(L('Offline setup failed','تعذر تهيئة العمل دون اتصال')))
}else tell(L('Use trusted HTTPS for installation and camera','يلزم اتصال HTTPS موثوق للتثبيت والكاميرا'))
