let curve,part,view,mode,undo=[],redo=[],pending=[],active=0,drag,svg,revision=0,timer,chain=Promise.resolve()
const copy=structuredClone
function openPart(a){
 part=a;undo=[];redo=[];active=0;mode='move';pending=[];page='editor';editor()
}
function editor(){
 if(!part)return go('library')
 const a=part
 shell(`<div class="studio"><div id="tools">${[
 ['move','↖','Move nodes','تحريك'],['pan','✥','Pan','سحب'],['curve','∿','Select segment then place Bézier control','اختر ضلعاً ثم ضع نقطة التحكم'],['add','＋','Insert node','إدراج'],['delete','−','Delete node','حذف'],['measure','↔','Measure','قياس'],['HOLE','⬡','Cutout','فتحة'],['STITCH','┄','Stitch','خياطة'],['NOTCH','∨','Notch','شق'],['GRAIN','↗','Direction','اتجاه']
 ].map(([k,icon,en,ar])=>`<button data-tool="${k}" title="${L(en,ar)}" onclick="tool('${k}')">${icon}</button>`).join('')}
 <hr><button onclick="historyStep(undo,redo)" title="Undo">↶</button><button onclick="historyStep(redo,undo)" title="Redo">↷</button><button onclick="fitView()">⊡</button><button onclick="fitView(true)">⛶</button></div>
 <section class="draft"><svg id="cad" xmlns="http://www.w3.org/2000/svg"></svg><output id="coords"></output></section>
 <aside><input id="name" value="${esc(a.name)}" onchange="change(()=>part.name=this.value)">
 <div id="metrics"></div><p id="hint"></p>
 <div class="row"><button onclick="rotate()">↻ 90°</button><button onclick="mirror()">⇆ ${L('Mirror','عكس')}</button></div>
 <label>${L('Refit raw • mm','إعادة التقريب • مم')}<input type="number" id="tol" value="${a.tolerance}" min="0" max="5" step=".1"></label>
 <button onclick="refit()">${L('Replace boundary from raw','استعادة الحدود الأصلية وتقريبها')}</button>
 <label>${L('Seam • mm','بدل الخياطة • مم')}<input type="number" min="0" max="100" value="${a.offset||0}" onchange="change(()=>part.offset=+this.value)"></label>
 <h4>${L('LAYERS','الطبقات')}</h4>
 ${[['raw','Original','الأصل'],['cut','Cut','القص'],['hole','Holes','الفتحات'],['seam','Seam','البدل'],['STITCH','Stitch','الغرز'],['GRAIN','Direction','الاتجاه'],['NOTCH','Notches','الشقوق'],['snap','Snap 1 mm','محاذاة ١ مم']].map(([k,e,r])=>`<label><input type="checkbox" id="${k}" onchange="paint()" ${k==='snap'?'':'checked'}>${L(e,r)}</label>`).join('')}
 <label>${L('Image','الصورة')}<input type="range" id="alpha" oninput="paint()" value="68"></label>
 <button class="primary" onclick="go('quality')">${L('Inspect geometry','فحص الشكل')} →</button><small id="saved"></small></aside></div>`)
 svg=$('cad');bind();fitView();tool(mode)
}
function box(){
 const p=part.rings[0],x=p.map(q=>q[0]),y=p.map(q=>q[1])
 return [Math.min(...x),Math.min(...y),Math.max(...x),Math.max(...y)]
}
function fitView(all=false){
 const [x,y,u,v]=box()
 view=all?[0,0,1500,1500]:[x-40,y-40,u-x+80,v-y+80];paint()
}
function paint(){
 if(!$('cad'))return
 const a=part,m=a.metrics,b=a.calibration.board,z=Math.max(view[2]/svg.clientWidth,view[3]/svg.clientHeight)
 svg.setAttribute('viewBox',view.join(' '))
 const line=(p,c,closed=true,props='')=>`<${closed?'polygon':'polyline'} points="${p.join(' ')}" fill="none" stroke="${c}" stroke-width="${2*z}" ${props}/>`
 let html=`<image href="/image/${a.job}" width="${b.width}" height="${b.height}" preserveAspectRatio="none" opacity="${$('alpha').value/100}"/>`
 if($('raw').checked)for(let p of a.raw)html+=line(p,'#ffac57')
 if($('seam').checked)for(let p of m.seams)html+=line(p,'#f681bb')
 for(let [k,p] of a.lines)if($(k).checked)html+=line(p,'#9e8aff',false)
 a.rings.forEach((p,i)=>{
 if(!$(i?'hole':'cut').checked)return
 html+=line(p,i?'#83caff':'#12d5b1')+line(p,'transparent',true,`style="stroke-width:${12*z}" data-ring="${i}"`)
 if(['move','delete'].includes(mode))p.forEach(([x,y],j)=>{
 if(x>view[0]-50&&y>view[1]-50&&x<view[0]+view[2]+50&&y<view[1]+view[3]+50)html+=`<circle cx="${x}" cy="${y}" r="${4*z}" fill="#102632" stroke="#36edcc" stroke-width="${1.5*z}" data-ring="${i}" data-node="${j}"/>`
 })
 })
 if(m.outside) for(let [x,y] of m.outside)html+=`<circle cx="${x}" cy="${y}" r="${6*z}" fill="none" stroke="#ff4234" stroke-width="${2*z}" pointer-events="none"/>`
 svg.innerHTML=html+line(pending,'#fa5',false)+pending.map(([x,y])=>`<circle cx="${x}" cy="${y}" r="${4*z}" fill="#fa5"/>`).join('')
 $('metrics').innerHTML=stats(m)
}
function tool(k){
 curve=null;mode=k;pending=[]
 document.querySelectorAll('[data-tool]').forEach(b=>b.classList.toggle('on',b.dataset.tool===mode))
 $('hint').textContent=document.querySelector('.on[data-tool]').title
 if(k==='HOLE')$('hint').innerHTML+=` <button onclick="finishHole()">${L('Close','إغلاق')}</button>`
 paint()
}
function finishHole(){if(pending.length>=3){let p=pending;pending=[];change(()=>part.rings.push(p))}}
function transform(fn){change(()=>{part.rings=part.rings.map(p=>p.map(fn));part.lines=part.lines.map(([k,p])=>[k,p.map(fn)])});fitView()}
function rotate(){let [x,y,u,v]=box();transform(([a,b])=>[(x+u+y+v)/2-b,(y+v-x-u)/2+a])}
function mirror(){let [x,,u]=box();transform(([a,b])=>[x+u-a,b])}
async function refit(){
 const a=part,t=+$('tol').value,r=await api('fit',{id:a.id,t})
 if(a===part)change(()=>{part.rings=r;part.tolerance=t})
}
function historyStep(from,to){
 if(!from.length)return
 to.push(copy(part));let v=part.version
 part=from.pop();part.version=v;pending=[];editor();save()
}
function change(fn,before=copy(part),geometry=true){
 undo.push(before);if(undo.length>40)undo.shift();redo=[];fn()
 if(geometry){part.reviewed=false;part.physical={}}
 paint();save()
}
function save(){
 const a=part,n=++revision,payload=copy(a)
 if($('saved'))$('saved').textContent=L('Checking…','جاري الفحص')
 chain=chain.then(async()=>{
 try{
 const r=await api('save',payload)
 if(n===revision&&part.id===a.id){
 part.metrics=r.metrics;part.version=r.version;part.invalid=false;paint()
 if($('saved'))$('saved').textContent=L('Saved','محفوظ')+' · v'+r.version
 }
 }catch(e){if(n===revision){part.invalid=true;if($('saved'))$('saved').textContent=L('Unsaved — undo invalid edit','لم يحفظ، تراجع');toast(e.message)}}
 })
}
function bind(){
 const point=e=>{let p=new DOMPoint(e.clientX,e.clientY).matrixTransform(svg.getScreenCTM().inverse());return [p.x,p.y].map(x=>$('snap').checked?Math.round(x):x)}
 svg.onwheel=e=>{e.preventDefault();let [x,y]=point(e),s=e.deltaY>0?1.2:1/1.2
 if(view[2]*s<1||view[2]*s>6000)return
 view=[x+(view[0]-x)*s,y+(view[1]-y)*s,view[2]*s,view[3]*s];paint()}
 svg.onpointerdown=e=>{
 svg.setPointerCapture(e.pointerId)
 const p=point(e),{ring:i,node:j}=e.target.dataset,r=part.rings[i]
 if(mode==='pan'||e.button===1){drag={p};return}
 if(j!=null&&mode==='move')drag={i,j,before:copy(part)}
 if(j!=null&&mode==='delete'&&r.length>3)change(()=>r.splice(j,1))
 if(mode==='curve'&&curve){
 let [ring,index]=curve,a=part,pair=pending;curve=null;pending=[]
 api('curve',{points:[pair[0],p,pair[1]],t:+$('tol').value}).then(nodes=>{if(part===a)change(()=>a.rings[ring].splice(index+1,0,...nodes))})
 return
 }
 if(i!=null&&['curve','add'].includes(mode)){
 let best=Infinity,index
 r.forEach(([x,y],k)=>{let [u,v]=r[(k+1)%r.length],dx=u-x,dy=v-y,t=Math.max(0,Math.min(1,((p[0]-x)*dx+(p[1]-y)*dy)/(dx*dx+dy*dy))),d=Math.hypot(x+t*dx-p[0],y+t*dy-p[1]);if(d<best){index=k;best=d}})
 if(mode==='curve'){curve=[i,index];pending=[r[index],r[(index+1)%r.length]];paint()}
 else change(()=>r.splice(index+1,0,p))
 }
 if(['measure','STITCH','GRAIN','NOTCH','HOLE'].includes(mode)){
 if(mode==='measure'&&pending.length===2)pending=[]
 pending.push(p)
 if(mode!=='HOLE'&&pending.length===2){
 if(mode==='measure'){
 let x=p[0]-pending[0][0],y=p[1]-pending[0][1]
 $('hint').textContent=`${Math.hypot(x,y).toFixed(2)} mm • ΔX ${x.toFixed(2)} • ΔY ${y.toFixed(2)} • ${(Math.atan2(y,x)*180/Math.PI).toFixed(2)}°`
 }else{let q=pending;pending=[];change(()=>part.lines.push([mode,q]))}
 }
 paint()
 }
 }
 svg.onpointermove=e=>{
 let p=point(e);$('coords').textContent=p.map(v=>v.toFixed(2)).join(' , ')+' mm  •  '+(150000/view[2]).toFixed(0)+'%'
 if(!drag)return
 if(drag.p){view[0]+=drag.p[0]-p[0];view[1]+=drag.p[1]-p[1]}
 else part.rings[drag.i][drag.j]=p
 paint()
 }
 svg.onpointerup=svg.onpointercancel=()=>{if(drag?.before)change(()=>{},drag.before);drag=null}
}
