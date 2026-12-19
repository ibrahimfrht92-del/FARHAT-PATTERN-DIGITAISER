// A path is cyclic. Each start node owns its outgoing segment.
const linesFor=r=>r.map(p=>({k:'L',p}))
const mid=(a,b)=>a.map((x,i)=>(x+b[i])/2)
const dist=(p,q)=>Math.hypot(p[0]-q[0],p[1]-q[1])
function splitNodes(n,end){
 const p=n.p,c=n.c,d=n.d
 let left,right
 if(n.k==='L'){left={p,k:'L'};right={p:mid(p,end),k:'L'}}
 if(n.k==='A'){
  const m=mid(p,end),b=n.b,r=Math.tan(Math.atan(b)/2)
  left={p,k:'A',b:r};right={p:[m[0]+b*(end[1]-p[1])/2,m[1]-b*(end[0]-p[0])/2],k:'A',b:r}
 }
 if(n.k==='C'){
  const u=mid(p,c),v=mid(c,d),w=mid(d,end),l=mid(u,v),r=mid(v,w)
  left={p,k:'C',c:u,d:l};right={p:mid(l,r),k:'C',c:r,d:w}
 }
 if(n.k==='B'){
  const l=mid(c,d),r=mid(d,n.e)
  left={p,k:'C',c,d:l};right={p:mid(l,r),k:'C',c:r,d:n.e}
 }
 if(n.corner)left.corner=true
 return [left,right]
}
function splitSegment(r,j){
 const end=r[(j+1)%r.length].p,parent=copy(r[j])
 delete parent.parent
 const pair=splitNodes(parent,end)
 pair[1].parent=parent
 r.splice(j,1,...pair)
}
function joinSegment(r,j){
 const n=r[j],prev=r[(j+r.length-1)%r.length],end=r[(j+1)%r.length].p
 if(!n.parent||j===0)return toast(L('Select a split midpoint','اختر نقطة تقسيم'))
 const [a,b]=splitNodes(n.parent,end)
 const same=(x,y)=>['k','p','c','d','b','e'].every(k=>JSON.stringify(x[k])===JSON.stringify(y[k]))
 if(!same(prev,a)||!same(n,b))return toast(L('Edited halves cannot be joined exactly','تعذّر دمج النصفين بعد التحرير'))
 change(()=>r.splice(j-1,2,n.parent))
}
function pathD(n,q){
 if(n.k==='L')return 'L'+q
 if(n.k==='A'){
  const radius=dist(n.p,q)*(1+n.b*n.b)/(4*Math.abs(n.b))
  return 'A'+radius+' '+radius+' 0 0 '+(n.b>0?1:0)+' '+q
 }
 if(n.k==='C')return 'C'+n.c+' '+n.d+' '+q
 let [l,r]=splitNodes(n,q)
 return pathD(l,r.p)+pathD(r,q)
}
const ringVisible=i=>$(i?'hole':'cut').checked
function nativeMarkup(a,z,line){
 let edges='',nodes=''
 const knob=(x,y,i,j,key,color)=>`<circle class="cad-native-handle" cx="${x}" cy="${y}" r="${z*(key==='p'?4:5)}" fill="${color}" stroke="#07121c" stroke-width="1" vector-effect="non-scaling-stroke" data-ring="${i}" data-node="${j}" data-key="${key}"/>`
 a.paths.forEach((r,i)=>{
  if(!ringVisible(i))return
  r.forEach((n,j)=>{
   const q=r[(j+1)%r.length].p,d='M'+n.p+pathD(n,q)
   edges+=`<path d="${d}" fill="none" stroke="${selection.has(i+'/'+j)?'#fff0bf':i?'#83caff':'#12d5b1'}" stroke-width="2" vector-effect="non-scaling-stroke"/><path d="${d}" fill="none" stroke="transparent" stroke-width="12" vector-effect="non-scaling-stroke" data-ring="${i}" data-seg="${j}" data-selected="${selection.has(i+'/'+j)}"/>`
   if(mode==='move'&&n.c){
    nodes+=line([n.p,n.c,n.d,...(n.e?[n.e]:[]),q],'#d68aff',false,'pointer-events="none"')
    for(let key of ['c','d','e'])if(n[key])nodes+=knob(...n[key],i,j,key,'#d68aff')
   }
   if(['move','delete','join'].includes(mode))nodes+=knob(...n.p,i,j,'p',n.corner?'#ffb65c':n.parent?'white':'#20daba')
  })
 })
 return edges+nodes
}
function edgeCandidate(point){
 const [i,k]=curve
 const ring=part.paths[i],a=ring[k].p,b=ring[(k+1)%ring.length].p
 const dx=b[0]-a[0],dy=b[1]-a[1],length=dist(a,b)
 if(length<1e-8)return {error:L('Choose a nonzero edge','اختر ضلعاً غير صفري')}
 if(mode==='curve'){
  const control=p=>p.map((v,i)=>(v+2*point[i])/3)
  return {nodes:[{p:a,k:'C',c:control(a),d:control(b)},{p:b,k:'L'}]}
 }
 if(mode==='arc'){
  // Signed perpendicular midpoint sagitta expressed as a bulge.
  const bulge=2*((point[0]-a[0])*dy-(point[1]-a[1])*dx)/(length*length)
  if(Math.abs(bulge)>1||Math.abs(bulge)<1e-6){
   return {error:L('Choose a nonzero sagitta up to half the chord','اختر ارتفاعًا غير صفري حتى نصف طول الوتر')}
  }
  return {nodes:[{p:a,k:'A',b:bulge},{p:b,k:'L'}]}
 }
 const width=inputLength('notchWidth')
 const t=((point[0]-a[0])*dx+(point[1]-a[1])*dy)/(length*length)
 if(!(width>0&&width/2<length*Math.min(t,1-t))){
  return {error:L('Notch exceeds segment','الشق خارج الضلع')}
 }
 if($('notchDepth').value!==''||$('notchDepth').validity.badInput){
  const depth=inputLength('notchDepth')
  const side=Math.sign(dx*(point[1]-a[1])-dy*(point[0]-a[0]))
  if(!side||!(depth>0))return {error:L('Enter a positive depth and pick the notch side.','أدخل عمقاً موجباً وحدّد جهة الشق.')}
  point=[a[0]+t*dx-side*dy*depth/length,a[1]+t*dy+side*dx*depth/length]
 }
 if(mode==='ucut')return +i===0?uNotch(a,b,point,width,t):{error:L('Use the outside outline.','استخدم الحد الخارجي.')}
 const at=f=>[a[0]+dx*f,a[1]+dy*f]
 return {nodes:linesFor([a,at(t-width/(2*length)),point,at(t+width/(2*length)),b])
  .map(n=>({...n,corner:true}))}
}
function segmentClick(hit,p){
 const {ring:i,seg:s,node:j}=hit,r=part.paths[i]
 if(curve&&edgeTools.includes(mode)){
  const result=edgeCandidate(p)
  if(result.error)return feedback(result.error)
  const [ring,k]=curve
  cancelDrawing()
  change(()=>part.paths[ring].splice(k,1,...result.nodes.slice(0,-1)))
  return
 }
 if(j!==undefined){
  if(mode==='join')joinSegment(r,+j)
  if(mode==='delete'){
   if(r.length<=3)return feedback(L('A closed contour needs at least three nodes.', 'يحتاج الحد المغلق إلى ثلاث نقاط على الأقل.'))
   const previous=(+j+r.length-1)%r.length
   if(r[previous].k!=='L'||r[j].k!=='L'){
    return feedback(L('Removing this node would replace a curve. Undo its split or choose a straight junction.', 'حذف هذه النقطة يستبدل منحنى. تراجع عن التقسيم أو اختر نقطة بين ضلعين مستقيمين.'))
   }
   change(()=>r.splice(+j,1))
  }
  return
 }
 if(s===undefined){
  if(edgeTools.includes(mode)||['add','split','length'].includes(mode)){
   feedback(L('Click an editable edge first.', 'حدّد ضلعاً قابلاً للتحرير أولاً.'))
  }
  return
 }
 const k=+s,n=r[k],q=r[(k+1)%r.length].p
 editorMessage=''
 if(mode==='length'){
  const m=part.metrics.segments?.[i]?.[k]
  if(!m&&n.k!=='L')return feedback(L('Curve length is unavailable until the boundary is saved.', 'طول المنحنى غير متاح حتى حفظ الحدود.'))
  feedback(n.k+' • '+displayLength((m?.length??dist(n.p,q)),4)+' '+documentUnit()+(m?.radius?' • R '+displayLength(m.radius,4)+' '+documentUnit()+' • Ø '+displayLength((2*m.radius),4)+' '+documentUnit():''))
 }
 if(mode==='split')change(()=>splitSegment(r,k))
 if(mode==='add'){
  if(n.k!=='L')return change(()=>splitSegment(r,k))
  const v=q.map((x,i)=>x-n.p[i])
  const fraction=v.reduce((sum,x,i)=>sum+x*(p[i]-n.p[i]),0)/(dist(n.p,q)**2)
  if(!(fraction>1e-7&&fraction<1-1e-7)){
   return feedback(L('Place the node between the endpoints.', 'ضع النقطة بين طرفي الضلع.'))
  }
  const point=n.p.map((x,i)=>x+fraction*v[i])
  change(()=>r.splice(k+1,0,{p:point,k:'L'}))
 }
 if(edgeTools.includes(mode)){
  if(['vcut','ucut'].includes(mode)&&n.k!=='L')return feedback(L('Select a straight edge','اختر ضلعاً مستقيماً'))
  curve=[i,k]
  pending=[n.p,q]
  updateHint()
 }
}
