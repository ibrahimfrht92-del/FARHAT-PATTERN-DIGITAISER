function layoutStudy(){
 const pieces=catalogRows.filter(({item})=>catalogSelection.has(item.id)).map(({item})=>item)
 if(!pieces.length)return toast(L('Select reviewed patterns','حدد اسطمبات تمت مراجعتها'))
 const refs=pieces.map(({id,version})=>({id,version}))
 const cache='study:'+JSON.stringify(refs)
 const dlg=document.createElement('dialog')
 const fields=[['width',L('Roll width','عرض الرول'),1500],['machine',L('Working width','عرض التشغيل'),1500],['length',L('Max length','أقصى طول'),3000],['margin',L('Margin','الهامش'),10],['gap',L('Spacing','المسافة'),5]]
 dlg.innerHTML=`<form method="dialog"><button>${L('Close','إغلاق')}</button></form>
 <h3>${L('Roll study only · mm · no production output','تجربة رول فقط · مم · لا تصدير للقص')}</h3>
 <div class="row">${fields.map(([k,label,v])=>`<label>${label}<input type="number" step="any" style="width:7em" data-stock="${k}" value="${v}"></label>`).join('')}</div>
 <button id="auto-place">${L('Arrange unlocked','ترتيب غير المثبت')}</button>
 <button id="check-place">${L('Check positions','فحص المواضع')}</button>
 <button id="save-place" disabled>${L('Save study locally','حفظ التجربة محليًا')}</button>
 <p role="status"></p><div class="row"><div id="study-map"></div><div id="study-rows" style="max-height:40vh;overflow:auto"></div></div>`
 document.body.append(dlg)
 dlg.onclose=()=>dlg.remove()
 dlg.showModal()
 const q=s=>dlg.querySelector(s),msg=q('p'),save=q('#save-place')
 const stock=k=>q('[data-stock="'+k+'"]')
 let version=0
 function invalidate(){
  version++
  save.disabled=true
  q('#study-map').replaceChildren()
  msg.textContent=L('Check after editing','افحص بعد التعديل')
 }
 dlg.oninput=invalidate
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
 async function run(auto,initial){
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
   const data={refs,rows,auto}
   for(const [k] of fields)data[k]=stock(k).valueAsNumber
   const r=await api('layout-study',data)
   if(ticket!==version)return
   drawRows(r)
   const invalid=new Set(r.errors.flatMap(e=>e.slice(1)))
   const height=Math.max(data.width/3,Math.min(data.length,r.used||data.length))
   q('#study-map').innerHTML=`<svg width="310" height="300" viewBox="0 0 ${data.width} ${height}" style="background:#8882">
   <rect width="${Math.min(data.machine,data.width)}" height="${height}" fill="none" stroke="#888" vector-effect="non-scaling-stroke"/>
   ${Object.entries(r.contours).map(([key,rings])=>`<path fill="${invalid.has(key)?'#c54b46':'#13867d'}" fill-rule="evenodd" d="${rings.map(ring=>'M'+ring.join('L')+'Z').join('')}"/>`).join('')}</svg>`
   const ids=keys=>keys.map(k=>r.required.indexOf(k)+1).join(', ')
   msg.textContent=r.valid?`${L('Study fits','الترتيب صالح للتجربة')} · ${r.used.toFixed(2)} mm · ${r.area.toFixed(2)} mm² · ${r.utilization.toFixed(2)}%`:
    L('Overlap, spacing or bounds','تداخل أو مسافة أو تجاوز')+' #'+ids([...invalid])+' · '+L('Unplaced','غير موضوع')+' #'+ids(r.missing)
   save.disabled=false
   save.onclick=()=>{
    localStorage.setItem(cache,JSON.stringify({...data,rows:r.rows,auto:false}))
    msg.textContent+=' · '+L('Saved for this selection and revision','حُفظ لنفس التحديد والمراجعة')
   }
  }catch(e){if(ticket===version)msg.textContent=e.message}
 }
 q('#auto-place').onclick=()=>run(true)
 q('#check-place').onclick=()=>run(false)
 const previous=JSON.parse(localStorage.getItem(cache)||'null')
 if(previous)for(const [k] of fields)stock(k).value=previous[k]
 run(false,previous?.rows||[])
}
