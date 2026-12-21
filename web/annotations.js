// References are local to an ordered path. Reject topology changes, never guess a new edge.
function annotationPanel(){
 return `<details id="dim-panel"><summary>${L('Dimensions','الأبعاد')}</summary>
 <label><input type="checkbox" id="dim-on" checked onchange="paint()">${L('Show dimensions','إظهار الأبعاد')}</label>
 <p>${L('Use Move nodes to select one edge. Angle uses the next edge.','اختر ضلعاً بأداة تحريك النقاط. الزاوية مع الضلع التالي.')}</p>
 <select id="dim-kind">${Object.entries(dimNames).map(([k,v])=>`<option value="${k}">${L(...v)}</option>`).join('')}</select>
 <button id="dim-add" onclick="addDimension()">${L('Dimension selected edge','قياس الضلع المحدد')}</button>
 <button id="length-rules" onclick="lengthRules()">${L("Length rules · mm","علاقات الطول · مم")}</button><div id="dim-list"></div></details>`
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

async function lengthRules(){
 if(!canEdit()||!part.id)return
 const original=part,version=part.version
 const {entries}=await api('construction-log',{id:part.id})
 const dlg=document.createElement('dialog')
 dlg.innerHTML=`<form method="dialog"><button>${L('Cancel','إلغاء')}</button></form>
 <h3>${L('Outer lengths · explicit update','أطوال المحيط · تطبيق يدوي')}</h3>
 <p>${L('One rule per line. Edge, reference, multiplier, added mm. Use 0,0 for a fixed length. Other edges may move.','كل سطر ضلع، مرجع، معامل، إضافة بالمليمتر. استخدم 0,0 للطول الثابت. راجع الأضلاع المتأثرة.')}</p>
 <p>${part.metrics.segments[0].slice(0,64).map((s,i)=>'#'+(i+1)+' '+s.length.toFixed(2)).join(' · ')} mm</p>
 <textarea dir="ltr" id="length-input" placeholder="1,0,0,200&#10;2,1,0.5,0"></textarea>
 <button id="length-check">${L('Preview','معاينة')}</button><button disabled id="length-apply">${L('Apply','تطبيق')}</button>
 <div id="length-view"></div><details><summary>${L('Revision changes','تغييرات النسخ')}</summary>
 ${entries.map(e=>`<p>v${e.version} · ${esc(e.changes.join(', '))} ${esc(e.rules.map(r=>'#'+(r.edge+1)+' ← '+r.factor+' × #'+(r.source+1)+' + '+r.add).join(' / '))}</p>`).join('')}</details>`
 document.body.append(dlg)
 dlg.onclose=()=>dlg.remove()
 dlg.showModal()
 const input=$('length-input'),apply=$('length-apply'),view=$('length-view')
 input.value=(original.rules||[]).map(r=>[r.edge+1,r.source+1,r.factor,r.add].join(',')).join('\n')
 input.oninput=()=>{apply.disabled=true;view.replaceChildren()}
 $('length-check').onclick=async()=>{
  const text=input.value
  apply.disabled=true
  try{
   const rules=text.trim().split('\n').map(line=>{
    const values=line.replaceAll('،',',').split(',')
    if(values.length!==4||values.some(s=>!s.trim()||!Number.isFinite(+s)))throw Error(L('Use four numbers per line','أدخل أربعة أرقام في السطر'))
    const [edge,source,factor,add]=values.map(Number)
    return {edge:edge-1,source:source-1,factor,add}
   })
   const r=await api('length-preview',{id:original.id,version,rules})
   if(input.value!==text)return
   const points=[...original.rings[0],...r.rings[0]]
   const ext=i=>points.reduce(([a,b],p)=>[Math.min(a,p[i]),Math.max(b,p[i])],[Infinity,-Infinity])
   const [x,X]=ext(0),[y,Y]=ext(1)
   view.innerHTML=`<p>${r.width.toFixed(3)} × ${r.height.toFixed(3)} mm</p><svg width="350" height="210" viewBox="${x-2} ${y-2} ${X-x+4} ${Y-y+4}">${[original.rings,r.rings].map((rings,i)=>rings.map(p=>`<polygon points="${p.join(' ')}" fill="none" stroke="${i?'#00ac99':'#ec9c30'}" vector-effect="non-scaling-stroke" stroke-width="2"/>`).join('')).join('')}</svg>`
   apply.disabled=false
   apply.onclick=()=>{
    dlg.close()
    if(part!==original||part.version!==version)return feedback(L('Reopen preview','أعد المعاينة'))
    change(()=>{part.paths=r.paths;part.rules=rules})
   }
  }catch(e){view.textContent=e.message}
 }
}
