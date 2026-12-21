function upholsteryPanel(){
 return `<details id="upholstery-panel"><summary>${L('Upholstery tools','أدوات التنجيد')}</summary>
 ${documentUnit()==='px'?`<p>${L('Calibrate the draft to enable edge allowances.','عاير المسودة لإتاحة بدل الأضلاع.')}</p>`: `<label>${L('Edge allowance','بدل الضلع')+' · '+unitLabel()}<input id="edge-width" type="number" min="0" max="100" step="any" value="10"></label>
 <p>${L('Use Move nodes to select an outside line or curve. Zero removes its guide.',
 'استخدم تحريك النقاط لتحديد ضلع خارجي مستقيم أو منحني. الصفر يزيل خط البدل.')}</p>
 <label><input type="checkbox" id="join-guides">${L('Join adjacent guides (apply to both edges)','وصل البدلات المتجاورة (طبّق على الضلعين)')}</label>
 <button id="apply-edge-seam" onclick="applyEdgeSeam()">${L('Apply to selected edges','طبّق على الأضلاع المحددة')}</button>
 <button id="clear-edge-seams" onclick="clearEdgeSeams()">${L('Remove all edge guides','احذف كل بدلات الأضلاع')}</button>`}
 <label>${L('Alignment mark size','حجم علامة المحاذاة')+' ('+unitLabel()+')'}<input id="align-size" type="number" min=".1" max="100" step="any" value="6"></label>
 </details>`
}
const samePoint=(a,b)=>a[0]===b[0]&&a[1]===b[1]
function applyEdgeSeam(){
 if(!canEdit())return
 const width=inputLength('edge-width')
 if(!Number.isFinite(width)||width<0||width>100||(width>0&&width<.01)){
  return feedback(L('Use zero or a width of 0.01–100 mm.','استخدم صفراً أو عرضاً بين ٠٫٠١ و١٠٠ مم.'))
 }
 if(width&&part.offset)return feedback(L('Set the whole seam to zero first.','صفّر بدل الخياطة الكلي أولاً.'))
 if(!selection.size)return feedback(L('Select at least one outside edge.','حدّد ضلعاً خارجياً واحداً على الأقل.'))
 const edges=[]
 for(const key of selection){
  const [i,j]=key.split('/').map(Number),path=part.paths[i]
  if(i!==0||!ringVisible(i)||!['L','A','B','C'].includes(path?.[j]?.k)){
   return feedback(L('Only visible outside edges are eligible.','بدل الضلع متاح للأضلاع الخارجية الظاهرة فقط.'))
  }
  edges.push({...($('join-guides').checked?{join:true}:{}),...(path[j].k==='L'?{}:{curve:path[j].k}),a:path[j].p,b:path[(j+1)%path.length].p,width})
 }
 change(()=>{
  part.edge_allowances=part.edge_allowances.filter(g=>!edges.some(e=>samePoint(e.a,g.a)&&samePoint(e.b,g.b)))
  if(width)part.edge_allowances.push(...edges)
 })
}
function clearEdgeSeams(){if(canEdit())change(()=>part.edge_allowances=[])}
function uNotch(a,b,point,width,t){
 const ring=part.rings[0]
 const area=ring.reduce((sum,p,i)=>{
  const q=ring[(i+1)%ring.length]
  return sum+p[0]*q[1]-p[1]*q[0]
 },0)
 const side=Math.sign(area),length=dist(a,b)
 const axis=b.map((x,i)=>(x-a[i])/length),inside=[-side*axis[1],side*axis[0]]
 const center=a.map((x,i)=>x+t*length*axis[i])
 const depth=inside.reduce((sum,x,i)=>sum+x*(point[i]-center[i]),0),radius=width/2
 if(!side||depth<radius-.000001){
  return {error:L('Place the deepest point inside the outline at least half a notch-width from the edge.',
                 'ضع قاع الشق داخل الحد على مسافة لا تقل عن نصف عرض فتحة الشق عند الحافة.')}
 }
 const at=(dx,dy)=>center.map((x,i)=>x+dx*axis[i]+dy*inside[i])
 const wall=Math.max(0,depth-radius)
 const left=at(-radius,0),right=at(radius,0)
 const arc={p:at(-radius,wall),k:'A',b:-side,corner:true}
 const end={p:at(radius,wall),k:'L',corner:true}
 const nodes=[{p:a,k:'L',corner:true}]
 if(wall>1e-8)nodes.push({p:left,k:'L',corner:true})
 nodes.push(arc,end)
 if(wall>1e-8)nodes.push({p:right,k:'L',corner:true})
 nodes.push({p:b,k:'L'})
 return {nodes}
}
