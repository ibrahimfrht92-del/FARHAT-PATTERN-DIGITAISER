let curve,part,view,mode,undo=[],redo=[],pending=[],active=0,drag,svg,revision=0,timer,chain=Promise.resolve()
const copy=structuredClone
function openPart(a){
 a.paths??=a.rings.map(linesFor);part=a;undo=[];redo=[];active=0;mode='move';pending=[];page='editor';editor()
}
function editor(){
 if(!part)return go('library')
 const a=part
 shell(`<div class="studio"><div id="tools">${[
 ['move','↖','Move nodes','تحريك'],['pan','✥','Pan','سحب'],['curve','∿','Select segment then place Bézier control','اختر ضلعاً ثم ضع نقطة التحكم'],['add','＋','Insert node','إدراج'],['delete','−','Delete node','حذف'],['split','✂','Split at midpoint','تقسيم من الوسط'],['join','⋈','Join split halves','دمج نصفين'],['arc','◠','Arc • edge then sagitta','قوس • الضلع ثم الارتفاع'],['length','∫','Length and radius','الطول ونصف القطر'],['vcut','Ⅴ','V-cut • edge then tip','شق • الضلع ثم الرأس'],['measure','↔','Measure','قياس'],['HOLE','⬡','Cutout','فتحة'],['STITCH','┄','Stitch','خياطة'],['NOTCH','∨','Notch','شق'],['GRAIN','↗','Direction','اتجاه']
 ].map(([k,icon,en,ar])=>`<button data-tool="${k}" title="${L(en,ar)}" onclick="tool('${k}')">${icon}</button>`).join('')}
 <hr><button onclick="historyStep(undo,redo)" title="Undo">↶</button><button onclick="historyStep(redo,undo)" title="Redo">↷</button><button onclick="fitView()">⊡</button><button onclick="fitView(true)">⛶</button></div>
 <section class="draft"><svg id="cad" xmlns="http://www.w3.org/2000/svg"></svg><output id="coords"></output></section>
 <aside><input id="name" value="${esc(a.name)}" onchange="change(()=>part.name=this.value,copy(part),false)">
 <div id="metrics"></div><p id="hint"></p>
 <div class="row"><button onclick="rotate()">↻ 90°</button><button onclick="mirror()">⇆ ${L('Mirror','عكس')}</button></div>
 <label>${L('Refit raw • mm','إعادة التقريب • مم')}<input type="number" id="tol" value="${a.tolerance}" min="0" max="5" step=".1"></label>
 <button onclick="refit()">${L('Replace boundary from raw','استعادة الحدود الأصلية وتقريبها')}</button>
 <label>${L('Seam • mm','بدل الخياطة • مم')}<input type="number" min="0" max="100" value="${a.offset||0}" onchange="change(()=>part.offset=+this.value)"></label>
 <label>${L('V-cut width • mm','عرض الشق • مم')}<input id="notchWidth" value="5" type="number" min=".1"></label>
 <h4>${L('LAYERS','الطبقات')}</h4>
 ${[['extracted','Pixel contour','حدود البكسل'],['raw','Fitting reference','مرجع التقريب'],['cut','Cut','القص'],['hole','Holes','الفتحات'],['seam','Seam','البدل'],['STITCH','Stitch','الغرز'],['GRAIN','Direction','الاتجاه'],['NOTCH','Notches','الشقوق'],['nodeSnap','Snap to nodes','محاذاة نقاط'],['snap','Snap 1 mm','محاذاة ١ مم']].map(([k,e,r])=>`<label><input type="checkbox" id="${k}" onchange="paint()" ${['snap','nodeSnap','extracted'].includes(k)?'':'checked'}>${L(e,r)}</label>`).join('')}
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
 if($('extracted').checked)for(let p of a.extracted||a.raw)html+=line(p,'#fceb63')
 if($('raw').checked)for(let p of a.raw)html+=line(p,'#ffac57')
 if($('seam').checked)for(let p of m.seams)html+=line(p,'#f681bb')
 for(let [k,p] of a.lines)if($(k).checked)html+=line(p,'#9e8aff',false)
 html+=nativeMarkup(a,z,line)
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
function finishHole(){if(pending.length>=3){let p=pending;pending=[];change(()=>part.paths.push(linesFor(p)))}}
function transform(fn,flip=false){change(()=>{for(let r of part.paths)for(let n of r){
 for(let k of ['p','c','d','e'])if(n[k])n[k]=fn(n[k])
 if(flip&&n.b)n.b=-n.b
 delete n.parent
 };part.rings=part.rings.map(p=>p.map(fn));part.lines=part.lines.map(([k,p])=>[k,p.map(fn)])});fitView()}
function rotate(){let [x,y,u,v]=box();transform(([a,b])=>[(x+u+y+v)/2-b,(y+v-x-u)/2+a])}
function mirror(){let [x,,u]=box();transform(([a,b])=>[x+u-a,b],true)}
async function refit(){
 const a=part,t=+$('tol').value,r=await api('reconstruct',{id:a.id,t})
 if(a===part)change(()=>{Object.assign(part,r);part.tolerance=t})
}
function historyStep(from,to){
 if(!from.length)return
 to.push(copy(part));let v=part.version
 part=from.pop();part.version=v;part.reviewed=false;part.physical={};pending=[];editor();save()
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
 part.rings=r.rings;part.metrics=r.metrics;part.version=r.version;part.invalid=false;paint()
 if($('saved'))$('saved').textContent=L('Saved','محفوظ')+' · v'+r.version
 }
 }catch(e){if(n===revision){part.invalid=true;if($('saved'))$('saved').textContent=L('Unsaved — undo invalid edit','لم يحفظ، تراجع');toast(e.message)}}
 })
}
function bind(){
 const point=e=>{let p=new DOMPoint(e.clientX,e.clientY).matrixTransform(svg.getScreenCTM().inverse());return snapped([p.x,p.y].map(x=>$('snap').checked?Math.round(x):x),Math.max(view[2]/svg.clientWidth,view[3]/svg.clientHeight))}
 svg.onwheel=e=>{e.preventDefault();let [x,y]=point(e),s=e.deltaY>0?1.2:1/1.2
 if(view[2]*s<1||view[2]*s>6000)return
 view=[x+(view[0]-x)*s,y+(view[1]-y)*s,view[2]*s,view[3]*s];paint()}
 svg.onpointerdown=e=>{
 svg.setPointerCapture(e.pointerId)
 const p=point(e)
 if(mode==='pan'||e.button===1){drag={p};return}
 segmentClick(e,p)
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
 else part.paths[drag.i][drag.j][drag.key]=p
 paint()
 }
 svg.onpointerup=svg.onpointercancel=()=>{if(drag?.before)change(()=>{},drag.before);drag=null}
}
