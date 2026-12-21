'use strict'
const view=$('view'), tell=text=>$('status').textContent=text
let track, generation=0
$('tips').textContent=guide
$('start').textContent=L('Start camera','فتح الكاميرا')
$('shoot').textContent=L('Capture','تصوير')
$('end').textContent=L('Stop','إيقاف')
function closeCamera(){
 generation++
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
