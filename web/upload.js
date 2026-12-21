const $=id=>document.getElementById(id)
let ar=localStorage.lang==='ar',L=(e,a)=>ar?a:e,transfer,stop=false
function language(){localStorage.lang=ar?'en':'ar';location.reload()}
document.documentElement.dir=ar?'rtl':'ltr'
document.documentElement.lang=ar?'ar':'en'
function send(file,url,pairKey){
 return new Promise((resolve,reject)=>{
 let expected
 const r=transfer=new XMLHttpRequest()
 r.open('POST',url);r.setRequestHeader('X-Farahat','1')
 if(pairKey){
  r.setRequestHeader('X-Capture',pairKey)
  r.timeout=180000
  r.ontimeout=()=>reject(Error('Timeout'))
 }
 r.upload.onprogress=e=>{if($('progress'))$('progress').value=e.loaded/e.total}
 r.onerror=r.onabort=()=>reject(Error(L('Transfer stopped','توقف النقل')))
 r.onload=()=>{if(r.status!==200)return reject(Error(r.responseText));try{
  const result=JSON.parse(r.responseText)
  if(pairKey&&result.sha!==expected)throw Error('SHA-256')
  resolve(result)
 }catch(error){reject(error)}}
 file.arrayBuffer().then(b=>{
 // LAN HTTP lacks Web Crypto. Use local SHA-256 when unavailable.
 return window.crypto?.subtle?crypto.subtle.digest('SHA-256',b).then(a=>Array.from(new Uint8Array(a),n=>n.toString(16).padStart(2,'0')).join('')):digest(b)
 }).then(hash=>{expected=hash;r.setRequestHeader('X-Digest',hash);if(stop)reject(Error('Cancelled'));else r.send(file)}).catch(reject)
 })
}
function digest(b){
 let h=[],k=[]
 for(let n=2;k.length<64;n++){
 let prime=true
 for(let i=2;i*i<=n;i++)if(n%i===0)prime=false
 if(prime){k.push(Math.cbrt(n)*4294967296|0);if(h.length<8)h.push(Math.sqrt(n)*4294967296|0)}
 }
 let data=new Uint8Array(Math.ceil((b.byteLength+9)/64)*64)
 data.set(new Uint8Array(b));data[b.byteLength]=128
 let v=new DataView(data.buffer);v.setUint32(data.length-4,b.byteLength*8)
 const rot=(x,n)=>x>>>n|x<<(32-n)
 for(let o=0;o<data.length;o+=64){
 let [a,b,c,d,e,f,g,j]=h,w=[]
 for(let i=0;i<64;i++){
 let x=w[i-15],y=w[i-2]
 w[i]=i<16?v.getInt32(o+i*4):(w[i-16]+(rot(x,7)^rot(x,18)^x>>>3)+w[i-7]+(rot(y,17)^rot(y,19)^y>>>10))|0
 let t=j+(rot(e,6)^rot(e,11)^rot(e,25))+((e&f)^(~e&g))+k[i]+w[i]
 let next=t+(rot(a,2)^rot(a,13)^rot(a,22))+((a&b)^(a&c)^(b&c))|0;j=g;g=f;f=e;e=d+t|0;d=c;c=b;b=a;a=next
 }
 h=[a,b,c,d,e,f,g,j].map((x,i)=>x+h[i]|0)
 }
 return h.map(x=>(x>>>0).toString(16).padStart(8,'0')).join('')
}
const guide=L('Use the main rear camera on a stable overhead mount. No zoom or ultra-wide. Include the whole board and all markers. Use diffuse light without shadows or glare. Keep paper flat, separated and clear of all markers and 5 mm inside each edge. Accuracy depends on lens, distance, sampling, calibration and flatness.','استخدم الكاميرا الخلفية الرئيسية على حامل ثابت فوق اللوحة دون تقريب أو عدسة واسعة جداً. أظهر اللوحة والعلامات كاملة. استخدم إضاءة موزعة دون ظلال أو انعكاس. افرد الورق وافصل القطع واترك ٥ مم من الحواف وابتعد عن العلامات. تعتمد الدقة على العدسة والمسافة والدقة الفعلية والمعايرة والاستواء.')
