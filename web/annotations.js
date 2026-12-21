// References are local to an ordered path. Reject topology changes, never guess a new edge.
function annotationPanel(){
 return `<details id="dim-panel"><summary>${L('Dimensions','الأبعاد')}</summary>
 <label><input type="checkbox" id="dim-on" checked onchange="paint()">${L('Show dimensions','إظهار الأبعاد')}</label>
 <p>${L('Use Move nodes to select one edge. Angle uses the next edge.','اختر ضلعاً بأداة تحريك النقاط. الزاوية مع الضلع التالي.')}</p>
 <select id="dim-kind">${Object.entries(dimNames).map(([k,v])=>`<option value="${k}">${L(...v)}</option>`).join('')}</select>
 <button id="dim-add" onclick="addDimension()">${L('Dimension selected edge','قياس الضلع المحدد')}</button>
 <div id="dim-list"></div></details>`
}
const dimNames={length:['Path length','طول المسار'],distance:['Endpoint distance','المسافة بين الطرفين'],x:['Horizontal','أفقي'],y:['Vertical','رأسي'],angle:['Angle between chords','الزاوية بين الوترين'],radius:['Arc radius','نصف قطر القوس'],diameter:['Arc diameter','قطر دائرة القوس']}
function addDimension(){
 if(!canEdit())return
 if(selection.size!==1)return feedback(L('Select one edge','اختَر ضلعًا واحدًا'))
 const [r,i]=[...selection][0].split('/').map(Number),nodes=part.paths[r],kind=$('dim-kind').value
 if(!nodes?.[i])return feedback(L('Select a boundary','اختر ضلعًا من الحدود'))
 if(['radius','diameter'].includes(kind)&&nodes[i].k!=='A')return feedback(L('Select a circular arc','اختر قوسًا دائريًا'))
 const d={r,i,kind,count:nodes.length,dx:0,dy:-10*svgScale(),unit:documentUnit()==='px'?'px':'mm'}
 change(()=>{(part.dimensions??=[]).push(d)})
}
function dimensionLayer(a){
 const list=$('dim-list')
 if(!list)return ''
 let rows='',draw=''
 for(const [index,d] of (a.dimensions||[]).entries()){
  const nodes=a.paths[d.r],n=nodes?.[d.i],info=a.metrics.segments?.[d.r]?.[d.i]
  let label=L('Reference changed · replace','تغيّر المرجع · أعد القياس')
  if(!d.stale&&n&&nodes.length===d.count&&info&&d.unit===(documentUnit()==='px'?'px':'mm')){
   const p=n.p,q=nodes[(d.i+1)%d.count].p,s=nodes[(d.i+2)%d.count].p
   const dx=q[0]-p[0],dy=q[1]-p[1],u=s[0]-q[0],v=s[1]-q[1]
   const angle=Math.atan2(Math.abs(dx*v-dy*u),-dx*u-dy*v)*180/Math.PI
   const value={length:info.length,distance:dist(p,q),x:Math.abs(dx),y:Math.abs(dy),angle,radius:info.radius,diameter:2*info.radius}[d.kind]
   if(Number.isFinite(value)){
    label=L(...dimNames[d.kind])+' '+(d.kind==='angle'?value.toFixed(2)+'°':displayLength(value,3)+' '+documentUnit())
    const [x,y]=mid(p,q).map((t,j)=>t+(j?d.dy:d.dx))
    const a1=d.kind==='y'?[x,p[1]]:[p[0],y],a2=d.kind==='y'?[x,q[1]]:[q[0],y]
    const h=svgScale()
    const path=['x','y'].includes(d.kind)?`M${p}L${a1}L${a2}L${q}`:`M${p}L${x},${y}L${q}`
    draw+=`<path d="${path}" fill="none" stroke="#d79431" stroke-width="${h}"/><text x="${x}" y="${y-3*h}" text-anchor="middle" fill="#d79431" font-size="${13*h}">${esc(label)}</text>`
   }
  }
  rows+=`<div>${esc(label)} <button onclick="shiftDimension(${index})">${L('Position','الموضع')}</button><button onclick="change(()=>part.dimensions.splice(${index},1))">${L('Remove','حذف')}</button></div>`
 }
 if(list.innerHTML!==rows)list.innerHTML=rows
 return $('dim-on').checked?`<g id="dimensions" pointer-events="none">${draw}</g>`:''
}
function shiftDimension(i){
 const d=part.dimensions[i]
 const pair=prompt(L('Offset from midpoint','الإزاحة من المنتصف')+' X,Y · '+documentUnit(),[displayLength(d.dx),displayLength(d.dy)])
 if(pair===null)return
 const values=pair.replace('،',',').split(',').map(n=>n.trim()?Number(n)*factor():NaN)
 if(values.length!==2||!values.every(Number.isFinite))return feedback(L('Enter X,Y','أدخل X,Y'))
 change(()=>{[d.dx,d.dy]=values})
}
