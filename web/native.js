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
function nativeMarkup(a,z,line){
 let edges='',nodes=''
 const knob=(x,y,i,j,key,color)=>`<circle cx="${x}" cy="${y}" r="${z*(key==='p'?4:5)}" fill="${color}" stroke="#07121c" stroke-width="${z}" data-ring="${i}" data-node="${j}" data-key="${key}"/>`
 a.paths.forEach((r,i)=>{
  if(!$(i?'hole':'cut').checked)return
  r.forEach((n,j)=>{
   const q=r[(j+1)%r.length].p,d='M'+n.p+pathD(n,q)
   edges+=`<path d="${d}" fill="none" stroke="${i?'#83caff':'#12d5b1'}" stroke-width="${2*z}"/><path d="${d}" fill="none" stroke="transparent" stroke-width="${12*z}" data-ring="${i}" data-seg="${j}"/>`
   if(mode==='move'&&n.c){
    nodes+=line([n.p,n.c,n.d,...(n.e?[n.e]:[]),q],'#d68aff',false,'pointer-events="none"')
    for(let key of ['c','d','e'])if(n[key])nodes+=knob(...n[key],i,j,key,'#d68aff')
   }
   if(['move','delete','join'].includes(mode))nodes+=knob(...n.p,i,j,'p',n.corner?'#ffb65c':n.parent?'white':'#20daba')
  })
 })
 return edges+nodes
}
function segmentClick(e,p){
 const {ring:i,seg:s,node:j,key}=e.target.dataset,r=part.paths[i]
 if(j!=null){
  if(mode==='move')drag={i,j,key,before:copy(part)}
  if(mode==='join')joinSegment(r,+j)
  if(mode==='delete'&&r.length>3)change(()=>{
    const u=(+j+r.length-1)%r.length
    r[u]={k:'L',p:r[u].p};r.splice(+j,1)
  })
  return
 }
 if(curve&&['curve','arc','vcut'].includes(mode)){
  let [i,k]=curve,path=part.paths[i],a=path[k].p,b=path[(k+1)%path.length].p
  const dx=b[0]-a[0],dy=b[1]-a[1],len=dist(a,b)
  curve=null;pending=[]
  if(mode==='curve')change(()=>path[k]={p:a,k:'C',c:a.map((v,i)=>(v+2*p[i])/3),d:b.map((v,i)=>(v+2*p[i])/3)})
  if(mode==='arc'){
   // The second click sets the signed perpendicular midpoint sagitta.
   const bulge=2*((p[0]-a[0])*dy-(p[1]-a[1])*dx)/(len*len)
   if(Math.abs(bulge)>1||Math.abs(bulge)<1e-6)return toast(L('Choose a nonzero sagitta up to half the chord','اختر ارتفاعًا حتى نصف طول الوتر'))
   change(()=>path[k]={p:a,k:'A',b:bulge})
  }
  if(mode==='vcut'){
   let w=+$('notchWidth').value,t=((p[0]-a[0])*dx+(p[1]-a[1])*dy)/(len*len)
   if(!(w>0&&w/2<len*Math.min(t,1-t)))return toast(L('Notch exceeds segment','الشق خارج الضلع'))
   const at=f=>[a[0]+dx*f,a[1]+dy*f]
   change(()=>path.splice(k,1,...linesFor([a,at(t-w/(2*len)),p,at(t+w/(2*len))]).map(n=>({...n,corner:true}))))
  }
  return
 }
 if(s==null)return
 let k=+s,n=r[k],q=r[(k+1)%r.length].p
 if(mode==='length'){
  let m=part.metrics.segments?.[i]?.[k]||{length:dist(n.p,q)}
  $('hint').textContent=n.k+' • '+m.length.toFixed(4)+' mm'+(m.radius?' • R '+m.radius.toFixed(4)+' mm':'')
 }
 if(mode==='split')change(()=>splitSegment(r,k))
 if(mode==='add'){
  if(n.k!=='L')return change(()=>splitSegment(r,k))
  change(()=>r.splice(k+1,0,{p,k:'L'}))
 }
 if(['curve','arc','vcut'].includes(mode)){
  if(mode==='vcut'&&n.k!=='L')return toast(L('Select a straight edge','اختر ضلعاً مستقيماً'))
  curve=[i,k];pending=[n.p,q];paint()
 }
}
function snapped(p,z){
 if(!$('nodeSnap').checked)return p
 let best=8*z,hit=p
 for(let [i,r] of part.paths.entries())for(let [j,n] of r.entries()){
  if(drag?.i==i&&drag?.j==j)continue
  let d=dist(p,n.p)
  if(d<best){best=d;hit=n.p}
 }
 return [...hit]
}
