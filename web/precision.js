const snapLabels={
 start:['Close at start','إغلاق عند البداية'],
 endpoint:['Open path endpoint','طرف مسار مفتوح'],vertex:['Vertex','رأس'],midpoint:['Midpoint','منتصف'],intersection:['Intersection','تقاطع'],
 center:['Arc/circle centre','مركز القوس أو الدائرة'],nearest:['Nearest point','أقرب نقطة'],
 tick:['Step','تدريج'],guide:['Guide','دليل'],grid:['Grid','شبكة'],ortho:['Ortho','تعامد']
}
let cursorSnap=null
function precisionPanel(){
 return `<details id="precision-panel"><summary>${L('Precision input and snaps','الدقة والمحاذاة')}</summary>
 <label>${L('Object snap','محاذاة العنصر')}<select id="precision-snap">
 <option value="">${L('Off','إيقاف')}</option>
 ${Object.entries(snapLabels).filter(([k])=>!['grid','ortho','guide'].includes(k))
 .map(([k,labels])=>`<option value="${k}">${L(...labels)}</option>`).join('')}</select></label>
 <label>${L('Cursor tolerance (screen dots)','نطاق المؤشر (نقاط الشاشة)')}<input id="precision-radius" type="number" min="2" max="30" value="8"></label>
 <label>${L('Grid step','خطوة الشبكة')+' ('+unitLabel()+')'}<input id="precision-grid" type="number" min=".01" max="1000" step="any" value="1"></label>
 <label><input type="checkbox" id="precision-ortho">${L('Horizontal / vertical','أفقي / عمودي')}</label>
 <form id="precision-form">
 <label>${L('Coordinate type','نوع الإحداثيات')}<select id="precision-system">
 <option value="absolute">${L('Absolute X/Y','مطلق س/ص')}</option>
 <option value="relative">${L('Relative ΔX/ΔY','نسبي Δس/Δص')}</option>
 <option value="polar">${L('Length / angle','طول / زاوية')}</option></select></label>
 <label>${L('X or length','س أو الطول')}<input id="precision-first" type="number" step="any" required></label>
 <label>${L('Y or angle (°)','ص أو الزاوية (°)')}<input id="precision-second" type="number" step="any" required></label>
 <button>${L('Enter exact point','إدخال نقطة دقيقة')}</button></form></details>`
}
function unfinishedPoint(){
 return (mode==='measure'&&pending.length===2||mode==='ANGLE'&&pending.length===3)?undefined:pending.at(-1)
}
function bindPrecision(){
 $('precision-grid').oninput=scheduleViewport
 $('precision-form').onsubmit=e=>{
  e.preventDefault()
  if(!canEdit())return
  const system=$('precision-system').value
  const a=inputLength('precision-first')
  const b=system==='polar'?$('precision-second').valueAsNumber:inputLength('precision-second')
  const start=unfinishedPoint()
  if(![a,b].every(Number.isFinite)||system==='polar'&&a<0)return feedback(L('Enter valid numbers.','أدخل أرقاماً صالحة.'))
  if(system!=='absolute'&&!start)return feedback(L('Place a reference point first.','حدّد نقطة مرجعية أولاً.'))
  const point=system==='absolute'?[a,b]:system==='relative'?[start[0]+a,start[1]+b]:
   [start[0]+a*Math.cos(b*Math.PI/180),start[1]+a*Math.sin(b*Math.PI/180)]
  if(!point.every(v=>Math.abs(v)<10000))return feedback(L('Point outside drawing limits.','النقطة خارج حدود الرسم.'))
  if(mode==='draft')addConstructionPoint(point)
  else if(pointTools.includes(mode))editPoint(point)
  else if(curve&&edgeTools.includes(mode))segmentClick({},point)
  else feedback(L('Activate a drawing or measurement tool first.','فعّل أداة رسم أو قياس أولاً.'))
 }
}
function arcData(n,q){
 const p=n.p,b=n.b,dx=q[0]-p[0],dy=q[1]-p[1],f=(1-b*b)/(4*b)
 const center=[(p[0]+q[0])/2-dy*f,(p[1]+q[1])/2+dx*f]
 return {center,radius:dist(p,center),start:Math.atan2(p[1]-center[1],p[0]-center[0]),sweep:4*Math.atan(b)}
}
function pointOnSpan(n,q,t){
 if(n.k==='A'){
  const a=arcData(n,q),theta=a.start+a.sweep*t
  return [a.center[0]+a.radius*Math.cos(theta),a.center[1]+a.radius*Math.sin(theta)]
 }
 if(n.k==='B'){
  const [l,r]=splitNodes(n,q)
  return t<.5?pointOnSpan(l,r.p,2*t):pointOnSpan(r,q,2*t-1)
 }
 if(n.k==='C'){
  const u=1-t
  return n.p.map((p,i)=>u*u*u*p+3*u*u*t*n.c[i]+3*u*t*t*n.d[i]+t*t*t*q[i])
 }
 return n.p.map((p,i)=>p+(q[i]-p)*t)
}
function nearestPoint(n,q,p){
 if(n.k==='L'){
  const v=q.map((x,i)=>x-n.p[i]),d=dist(n.p,q)**2
  const t=d?v.reduce((s,x,i)=>s+x*(p[i]-n.p[i]),0)/d:0
  return pointOnSpan(n,q,Math.max(0,Math.min(1,t)))
 }
 if(n.k==='A'){
  const a=arcData(n,q),sign=Math.sign(a.sweep)
  const theta=Math.atan2(p[1]-a.center[1],p[0]-a.center[0])
  const angular=((theta-a.start)*sign+2*Math.PI)%(2*Math.PI)
  if(angular<=Math.abs(a.sweep))return pointOnSpan(n,q,angular/Math.abs(a.sweep))
  return dist(p,n.p)<dist(p,q)?n.p:q
 }
 // Refine about the closest sampled parameter. The returned point stays on the native curve.
 let best=0
 const distance=t=>dist(p,pointOnSpan(n,q,t))
 for(let i=1;i<=24;i++)if(distance(i/24)<distance(best))best=i/24
 let a=Math.max(0,best-1/24),b=Math.min(1,best+1/24)
 for(let i=0;i<16;i++){
  const c=(2*a+b)/3,d=(a+2*b)/3
  if(distance(c)<distance(d))b=d
  else a=c
 }
 return pointOnSpan(n,q,(a+b)/2)
}
function snapSpans(kind,p,radius){
 const items=[]
 function gather(nodes,closed,ring,id){
  nodes.forEach((n,index)=>{
   const end=(index+1)%nodes.length
   const moving=drag?.type==='node'&&drag.ring===ring||drag?.type==='cad-node'&&drag.id===id
   if(moving&&(index===drag.index||kind!=='vertex'&&end===drag.index))return
   const q=nodes[end].p
   if(kind==='vertex'||kind==='endpoint'){
    const endpoint=!closed&&(index===0||index===nodes.length-1)
    if((kind==='vertex'||endpoint)&&dist(n.p,p)<=radius)items.push([n,q])
    return
   }
   if(!closed&&end===0)return
   if(kind==='intersection'&&n.k!=='L')return
   if(n.k==='A'){
    const arc=arcData(n,q)
    if(kind==='center'?dist(p,arc.center)<=radius:Math.abs(dist(p,arc.center)-arc.radius)<=radius)items.push([n,q])
    return
   }
   if(kind==='center')return
   const bounds=[n.p,q,...[n.c,n.d,n.e].filter(Boolean)]
   if(p.every((v,i)=>v>=Math.min(...bounds.map(x=>x[i]))-radius&&v<=Math.max(...bounds.map(x=>x[i]))+radius)){
    items.push([n,q])
   }
  })
 }
 part.paths.forEach((r,i)=>{if(ringVisible(i))gather(r,true,i)})
 if($('cad-visible')?.checked)for(const e of part.construction)gather(e.nodes,e.closed,undefined,e.id)
 return items
}
function segmentIntersection(a,b,c,d){
 const u=b.map((x,i)=>x-a[i]),v=d.map((x,i)=>x-c[i]),w=c.map((x,i)=>x-a[i])
 const cross=(x,y)=>x[0]*y[1]-x[1]*y[0]
 const den=cross(u,v)
 if(Math.abs(den)<1e-10)return null
 const t=cross(w,v)/den,s=cross(w,u)/den
 return t>=0&&t<=1&&s>=0&&s<=1?a.map((x,i)=>x+t*u[i]):null
}
function closingPath(){
 return mode==='HOLE'||mode==='draft'&&['polygon','polyline'].includes($('cad-kind').value)
}
function screenUnit(){
 const m=svg.getScreenCTM()
 return 1/Math.hypot(m.a,m.b)
}
function resolveSnap(raw){
 if(pending.length>=3&&closingPath()&&dist(raw,pending[0])<=10*screenUnit()){
  return {p:pending[0],kind:'start'}
 }
 const start=unfinishedPoint()
 const ortho=$('precision-ortho').checked&&start&&!curve&&(mode==='draft'||pointTools.includes(mode))
 const axis=ortho?(Math.abs(raw[0]-start[0])>=Math.abs(raw[1]-start[1])?1:0):-1
 const point=[...raw]
 if(ortho)point[axis]=start[axis]
 const kind=$('precision-snap').value||($('nodeSnap').checked?'vertex':'')
 const radius=Math.max(2,Math.min(30,$('precision-radius').valueAsNumber||8))*screenUnit()
 let best=radius,hit
 const use=p=>{
  if(!p||ortho&&Math.abs(p[axis]-start[axis])>1e-8)return
  const d=dist(p,point)
  if(d<best){best=d;hit=p}
 }
 if(kind){
  if(kind==='vertex'||kind==='endpoint')pending.forEach(use)
  const spans=snapSpans(kind,point,radius)
  if(kind==='intersection'){
   // Limit pairwise work to the closest straight spans in this screen neighbourhood.
   const nearby=spans.map(([n,q])=>({n,q,d:dist(nearestPoint(n,q,point),point)}))
    .filter(s=>s.d<=radius).sort((a,b)=>a.d-b.d).slice(0,64)
   for(let i=0;i<nearby.length;i++)for(let j=i+1;j<nearby.length;j++){
    const a=nearby[i],b=nearby[j]
    use(segmentIntersection(a.n.p,a.q,b.n.p,b.q))
   }
  }else for(const [n,q] of spans){
   if(kind==='vertex'||kind==='endpoint')use(n.p)
   if(kind==='midpoint')use(pointOnSpan(n,q,.5))
   if(kind==='center')use(arcData(n,q).center)
   if(kind==='nearest')use(nearestPoint(n,q,point))
  }
 }
 if(hit)return {p:[...hit],kind}
 if($('guide-snap')?.checked){
  for(const guide of alignmentGuides){
   if(guide.axis===axis)continue
   const candidate=point.slice()
   candidate[guide.axis]=guide.value
   use(candidate)
  }
  if(hit)return {p:[...hit],kind:'guide'}
 }
 if($('snap').checked){
  const step=gridSpacing()
  return {p:point.map((x,i)=>i===axis?x:Math.round(x/step)*step),kind:'grid'}
 }
 const tick=$('tick-step')?.valueAsNumber*factor()
 if(mode==='draft'&&pending.length&&tick>0)return {p:point.map((v,i)=>i===axis?v:rulerOrigin(i)+Math.round((v-rulerOrigin(i))/tick)*tick),kind:'tick'}
 return {p:point,kind:ortho?'ortho':null}
}
