async function openStudies(){
 const {items}=await api('studies')
 const dlg=document.createElement('dialog')
 dlg.innerHTML=`<form method="dialog"><button>${L('Close','إغلاق')}</button></form>
 <h3>${L('Saved layouts','مشروعات الترتيب')} · ${items.length}</h3><p role="status"></p>`
 for(const item of items){
  const button=document.createElement('button')
  button.textContent=item.name+' · '+new Date(item.created*1000).toLocaleString()
  button.onclick=async()=>{
   const study=await api('open-study',{id:item.id})
   if(study.snapshot.refs.some(ref=>!catalogRows.some(({item})=>item.id===ref.id&&item.version===ref.version))){
    dlg.querySelector('p').textContent=L('Piece revision changed. Start a new study.','تغيّرت مراجعة قطعة. أنشئ ترتيبًا جديدًا.')
    return
   }
   catalogSelection.clear()
   study.snapshot.refs.forEach(r=>catalogSelection.add(r.id))
   filter()
   dlg.close()
   layoutStudy(study)
  }
  const format=document.createElement('select')
  for(const f of ['dxf','svg','pdf','a4','a3'])format.add(new Option(f.toUpperCase(),f))
  const download=document.createElement('button')
  download.textContent=L('Recheck and export outlines','فحص وتصدير الحدود')
  download.onclick=async()=>{
   const f=format.value
   const res=await fetch('/api/layout-file',{method:'POST',headers:{'Content-Type':'application/json','X-Farahat':'1'},body:JSON.stringify({id:item.id,format:f})})
   if(!res.ok){dlg.querySelector('p').textContent=await res.text();return}
   const a=document.createElement('a')
   a.href=URL.createObjectURL(await res.blob())
   a.download='layout.'+(['a3','a4'].includes(f)?'pdf':f)
   a.click()
   setTimeout(()=>URL.revokeObjectURL(a.href),30000)
  }
  dlg.append(button,format,download,document.createElement('br'))
 }
 document.body.append(dlg)
 dlg.onclose=()=>dlg.remove()
 dlg.showModal()
}
function layoutStudy(project){
 const pieces=catalogRows.filter(({item})=>catalogSelection.has(item.id)).map(({item})=>item)
 if(!pieces.length)return toast(L('Select reviewed patterns','حدد اسطمبات تمت مراجعتها'))
 const refs=pieces.map(({id,version})=>({id,version}))
 const cache='study:'+JSON.stringify(refs)
 const dlg=document.createElement('dialog')
 const fields=[['width',L('Roll width','عرض الرول'),1500],['machine',L('Working width','عرض التشغيل'),1500],['length',L('Max length','أقصى طول'),3000],['margin',L('Margin','الهامش'),10],['gap',L('Spacing','المسافة'),5]]
 dlg.innerHTML=`<form method="dialog"><button>${L('Close','إغلاق')}</button></form>
 <h3>${L('Roll study only · mm · no production output','تجربة رول فقط · مم · لا تصدير للقص')}</h3>
 <div class="row">${fields.map(([k,label,v])=>`<label>${label}<input type="number" step="any" style="width:7em" data-stock="${k}" value="${v}"></label>`).join('')}</div>
 <label><input type="checkbox" id="use-allowances">${L('Use reviewed closed outer allowances as cuts (includes offset holes)','استخدم البدل الخارجي المغلق المراجع للقص بما فيه إزاحة الفتحات')}</label>
 <details><summary>${L('Hide and defects · optional','حد الجلد والعيوب · اختياري')}</summary>
 <label>${L('Outer polygon first, then one defect per line. x,y pairs in mm from top left. Blank for roll.','المحيط أولاً ثم كل عيب في سطر. اكتب س،ص بالملليمتر من أعلى اليسار. اتركه فارغًا للرول.')}
 <textarea id="stock-rings" placeholder="0,0 500,0 500,800 0,800"></textarea></label></details>
 <button id="auto-place">${L('Arrange unlocked','ترتيب غير المثبت')}</button>
 <button id="check-place">${L('Check positions','فحص المواضع')}</button>
 <button id="undo-place" disabled>${L('Undo placement','تراجع عن الترتيب')}</button>
 <button id="redo-place" disabled>${L('Redo placement','إعادة الترتيب')}</button>
 <label>${L('Project name','اسم المشروع')}<input id="study-name" maxlength="120" value="${esc(project?.name||pieces[0].name.slice(0,120))}"></label>
 <button id="save-place" disabled>${L('Save new snapshot','حفظ نسخة جديدة')}</button>
 <p role="status"></p><div class="row"><div id="study-map"></div><div id="study-rows" style="max-height:40vh;overflow:auto"></div></div>`
 document.body.append(dlg)
 dlg.onclose=()=>dlg.remove()
 dlg.showModal()
 const q=s=>dlg.querySelector(s),msg=q('p'),save=q('#save-place')
 const stock=k=>q('[data-stock="'+k+'"]')
 const snapshots=[]
 let version=0,cursor=-1
 function restore(snapshot,index){
  q('#stock-rings').value=(snapshot.stockRings||[]).map(r=>r.join(' ')).join('\n')
  q('#use-allowances').checked=snapshot.allowances===true
  for(const [k] of fields)stock(k).value=snapshot[k]
  run(false,snapshot.rows,index)
 }
 q('#undo-place').onclick=()=>{if(cursor>0)restore(snapshots[cursor-1],cursor-1)}
 q('#redo-place').onclick=()=>{if(cursor+1<snapshots.length)restore(snapshots[cursor+1],cursor+1)}
 function invalidate(){
  version++
  save.disabled=true
  q('#study-map').replaceChildren()
  msg.textContent=L('Check after editing','افحص بعد التعديل')
 }
 dlg.oninput=e=>{if(e.target.id!=='study-name')invalidate()}
 function drawRows(result){
  q('#study-rows').innerHTML=result.required.map((key,i)=>{
   const [id,no]=key.split('/'),row=result.rows.find(r=>r.key===key)
   return `<div data-key="${key}">${i+1}. ${esc(pieces.find(a=>a.id===id).name)} #${no}
    <label><input type="checkbox" class="placed" ${row?'checked':''}>${L('Place','وضع')}</label>
    ${['x','y','angle'].map(k=>`<label>${k==='angle'?'°':k}<input type="number" step="any" style="width:6em" class="${k}" value="${row?.[k]??0}"></label>`).join('')}
    <label><input type="checkbox" class="mirror" ${row?.mirror?'checked':''}>${L('Mirror','عكس')}</label>
    <label><input type="checkbox" class="locked" ${row?.locked?'checked':''}>${L('Lock','تثبيت')}</label></div>`
  }).join('')
 }
 async function run(auto,initial,index){
  invalidate()
  const ticket=version
  try{
   const rows=initial??Array.from(dlg.querySelectorAll('[data-key]')).filter(el=>el.querySelector('.placed').checked).map(el=>{
    const row={key:el.dataset.key}
    for(const input of el.querySelectorAll('input:not(.placed)')){
     if(input.type==='number'&&!input.value)throw Error(L('Enter coordinates','أدخل الإحداثيات'))
     row[input.className]=input.type==='number'?+input.value:input.checked
    }
    return row
   })
   const text=q('#stock-rings').value.trim()
   const stockRings=text?text.split(/\n/).map(line=>line.trim().split(/\s+/).map(pair=>pair.replace('،',',').split(',').map(n=>n?Number(n):NaN))):[]
   const data={refs,rows,auto,stockRings,allowances:q('#use-allowances').checked}
   for(const [k] of fields)data[k]=stock(k).valueAsNumber
   const r=await api('layout-study',data)
   if(ticket!==version)return
   drawRows(r)
   const invalid=new Set(r.errors.flatMap(e=>e.slice(1)))
   const height=stockRings.length?data.length:Math.max(data.width/3,Math.min(data.length,r.used||data.length))
   q('#study-map').innerHTML=`<svg width="310" height="300" viewBox="0 0 ${data.width} ${height}" style="background:#8882">
   ${stockRings.length?`<path d="${stockRings.map(r=>'M'+r.join('L')+'Z').join('')}" fill-rule="evenodd" fill="#caaa7466" stroke="#ab7823" vector-effect="non-scaling-stroke"/>`:''}
   <rect width="${Math.min(data.machine,data.width)}" height="${height}" fill="none" stroke="#888" vector-effect="non-scaling-stroke"/>
   ${Object.entries(r.contours).map(([key,rings])=>`<path fill="${invalid.has(key)?'#c54b46':'#13867d'}" fill-rule="evenodd" d="${rings.map(ring=>'M'+ring.join('L')+'Z').join('')}"/>`).join('')}</svg>`
   const ids=keys=>keys.map(k=>r.required.indexOf(k)+1).join(', ')
   msg.textContent=r.valid?`${L('Study fits','الترتيب صالح للتجربة')} · ${r.used.toFixed(2)} mm · ${r.area.toFixed(2)} mm² · ${L('Unused','المتبقي')} ${r.unused.toFixed(2)} mm² · ${r.utilization.toFixed(2)}%`:
    L('Overlap, spacing or bounds','تداخل أو مسافة أو تجاوز')+' #'+ids([...invalid])+' · '+L('Unplaced','غير موضوع')+' #'+ids(r.missing)
   const snapshot={...data,rows:r.rows,auto:false}
   if(index!==undefined)cursor=index
   else if(JSON.stringify(snapshot)!==JSON.stringify(snapshots[cursor])){
    snapshots.splice(cursor+1)
    snapshots.push(snapshot)
    if(snapshots.length>40)snapshots.shift()
    cursor=snapshots.length-1
   }
   q('#undo-place').disabled=cursor<=0
   q('#redo-place').disabled=cursor===snapshots.length-1
   save.disabled=false
   save.onclick=async()=>{
    save.disabled=true
    try{
     await api('save-study',{...snapshot,name:q('#study-name').value})
    }catch(err){msg.textContent=err.message;save.disabled=false;return}
    try{localStorage.setItem(cache,JSON.stringify(snapshot))}catch{}
    if(ticket!==version)return
    msg.textContent+=' · '+L('Saved for this selection and revision','حُفظ لنفس التحديد والمراجعة')
   }
  }catch(e){if(ticket===version)msg.textContent=e.message}
 }
 q('#auto-place').onclick=()=>run(true)
 q('#check-place').onclick=()=>run(false)
 const previous=project?.snapshot??JSON.parse(localStorage.getItem(cache)||'null')
 if(previous)restore(previous)
 else run(false,[])

}

async function technicalSheet(){
 if(!catalogSelection.size)return toast(L('Select patterns first','حدد الاسطمبات أولاً'))
 const sheets=[]
 for(const id of catalogSelection){
  const a=await api('get',{id}),m=a.meta||{},metric=a.metrics
  const sized=a.calibration?.units!=='px'
  const fields=Object.entries(catalogFields).filter(([key])=>m[key]&&!['requiredQty','mirrorRule','grainRule'].includes(key))
  const shape=a.rings.map(r=>'M'+r.join('L')+'Z').join('')
  const [x,y]=[0,1].map(i=>a.rings[0].reduce((u,p)=>Math.min(u,p[i]),Infinity))
  sheets.push(`<article><h2>${esc(a.name)} · v${a.version}</h2>
  <p>${L('Illustration only · not a cutting template','رسم توضيحي فقط · لا يُستخدم للقص')} · ${esc(metric.status)}</p>
  <svg width="100%" height="200" viewBox="${x-1} ${y-1} ${metric.width+2} ${metric.height+2}"><path d="${shape}" fill-rule="evenodd" fill="#198d8526" stroke="#148980" stroke-width="1.5" vector-effect="non-scaling-stroke"/></svg>
  <p>${sized?metric.width.toFixed(2)+' × '+metric.height.toFixed(2)+' mm':L('Size unknown','المقاسات غير محددة')} · ${L('Quantity','الكمية')} ${esc(m.requiredQty||1)}</p>
  <p>${L('Allowance','البدل')} · ${sized?esc(a.offset||0)+' mm':'—'} · ${L('Edge guides','بدلات الأضلاع')} ${(a.edge_allowances||[]).map(g=>esc(g.width)+' mm').join(', ')||'—'}</p>
  <p>${L('Rotation','الدوران')} · ${m.grainRule==='any'?L('Any','حر'):m.grainRule==='half'?'0° / 180°':'0°'} · ${L('Mirror','عكس')} · ${m.mirrorRule==='allow'?L('Allowed','مسموح'):L('Forbidden','ممنوع')}</p>
  ${(a.assembly_marks||[]).map(mark=>`<p>${esc(mark.code)} · ${L('Edge','ضلع')} ${mark.edge+1} × ${mark.count} · ${mark.distance} mm ${mark.reverse?L('from end','من النهاية'):L('from start','من البداية')} ${mark.mismatch?L('Review mismatch','راجع الاختلاف'):''}</p>`).join('')}
  ${fields.map(([key,names])=>`<p><b>${L(...names)}</b> · ${esc(m[key])}</p>`).join('')}
  <small>${esc(a.id)}</small></article>`)
 }
 const dlg=document.createElement('dialog')
 dlg.id='technical-sheet'
 dlg.innerHTML=`<form method="dialog"><button>${L('Close','إغلاق')}</button>
 <button type="button" onclick="window.print()">${L('Print / Save PDF','طباعة / حفظ PDF')}</button></form>`+sheets.join('')
 document.body.append(dlg)
 dlg.onclose=()=>dlg.remove()
 dlg.showModal()
}
