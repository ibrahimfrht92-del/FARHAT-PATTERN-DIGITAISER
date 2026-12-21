const catalogFields={
 make:['Manufacturer','الشركة'],model:['Model','الطراز'],year:['Year','السنة'],
 generation:['Generation','الجيل'],seat:['Seat','المقعد'],component:['Component','المكوّن'],
 code:['Pattern code','كود الباترون'],piece:['Piece number','رقم القطعة'],
 revision:['Workshop revision','مراجعة الورشة'],side:['Side','الجانب'],
 assembly:['Subassembly','المجموعة الفرعية'],requiredQty:['Required quantity','الكمية المطلوبة'],
 grainRule:['Allowed rotations','الدوران المسموح'],mirrorRule:['Mirror permission','السماح بالعكس'],
 material:['Material','الخامة'],notes:['Notes','ملاحظات']
}
const facetKeys=['make','model','year','generation','component','seat','assembly','material','revision']
const catalogFilter={query:'',archived:false,sort:false,facets:{},page:0}
const catalogSelection=new Set()
const pageSize=36
let catalogRows=[],catalogDuplicates
const catalogText=value=>String(value??'').normalize('NFKC').trim().toLowerCase()

function catalogMetadata(a){
 const link=a.dxf?`<a href="/original-dxf/${a.id}" download title="${a.dxf.sha256}">${L('Original DXF','ملف DXF الأصلي')} · ${esc(a.dxf.source_unit)} · ${a.dxf.sha256.slice(0,12)}</a>`:''
 return link+Object.entries(catalogFields).map(([key,names])=>{
  const options={grainRule:[['',L('Fixed','ثابت')],['half','0° / 180°'],['any',L('Any angle','أي زاوية')]],
                 mirrorRule:[['',L('Forbidden','ممنوع')],['allow',L('Allowed','مسموح')]]}[key]
  if(options)return `<label>${L(...names)}<select id="${key}">${options.map(([v,label])=>`<option value="${v}" ${v===a.meta?.[key]?'selected':''}>${label}</option>`).join('')}</select></label>`
  if(key==='requiredQty')return `<label>${L(...names)}<input type="number" id="${key}" min="1" max="9999" step="1" value="${esc(String(a.meta?.[key]||1))}"></label>`
  return `<label>${L(...names)}<input id="${key}" value="${esc(a.meta?.[key])}" maxlength="${key==='notes'?2000:160}"></label>`}).join('')
}
function readCatalogMetadata(a){
 const meta={...a.meta}
 for(const key of Object.keys(catalogFields)){
  const value=$(key).value.trim()
  if(value||key in meta)meta[key]=value
 }
 return meta
}
function catalogKeys(a){
 const m=a.meta||{},vehicle=[m.make,m.model,m.year,m.generation].map(catalogText)
 const set=JSON.stringify([...vehicle,catalogText(m.seat),catalogText(m.component),catalogText(m.side)])
 return [
  catalogText(m.code)&&JSON.stringify([vehicle,catalogText(m.code),catalogText(m.piece)]),
  JSON.stringify([set,catalogText(a.name),a.width.toFixed(1),a.height.toFixed(1)])
 ].filter(Boolean)
}
function duplicateCandidates(rows){
 const groups=new Map(),matched=new Set()
 for(const {item,keys} of rows){
  if(item.archived)continue
  for(const key of keys){
   if(groups.has(key)){matched.add(item.id);matched.add(groups.get(key))}
   else groups.set(key,item.id)
  }
 }
 return matched
}
function library(){
 const valid=new Set(list.map(a=>a.id))
 for(const id of catalogSelection)if(!valid.has(id))catalogSelection.delete(id)
 catalogRows=list.map(item=>({
  item,keys:catalogKeys(item),
  text:catalogText([item.name,item.id,item.source,item.status,...Object.values(item.meta||{})].join(' '))
 }))
 catalogDuplicates=duplicateCandidates(catalogRows)
 const facets=facetKeys.map(key=>{
  const names=new Map()
  for(const {item} of catalogRows){
   const value=String(item.meta?.[key]??'').trim(),normalized=catalogText(value)
   if(normalized&&!names.has(normalized))names.set(normalized,value)
  }
  const options=[...names].sort((a,b)=>a[1].localeCompare(b[1]))
  return `<label>${L(...catalogFields[key])}<select id="filter-${key}"><option value="">${L('All','الكل')}</option>
  ${options.map(([value,label])=>`<option value="${esc(value)}">${esc(label)}</option>`).join('')}</select></label>`
 })
 shell(`<section class="catalog-options">
 <h3>${L('Vehicle and interior','السيارة وأجزاؤها')}</h3>
 <div class="catalog-facets">${facets.slice(0,5).join('')}</div>
 <details id="catalog-more" ${catalogFilter.archived||catalogFilter.sort||facetKeys.slice(5).some(k=>catalogFilter.facets[k])?'open':''}>
 <summary>${L('Seat, subassembly, material, revision and archive','المقعد والمجموعة والخامة والمراجعة والأرشيف')}</summary>
 <div class="catalog-facets">${facets.slice(5).join('')}</div>
 <div class="row"> <label><input type="checkbox" id="archive">${L('Archived','الأرشيف')}</label><label><input type="checkbox" id="sort">A–Z</label></div></details>
 <div class="row"><input id="search" type="search" aria-label="${L('Search name or metadata','ابحث في الاسم أو البيانات')}" placeholder="${L('Search name or metadata','ابحث في الاسم أو البيانات')}">

 <button onclick="showDxfPreview()">${L('DXF preview','معاينة DXF')}</button><button onclick="newManualPattern()">${L('Free drawing · New manual pattern','رسم حر · باترون يدوي جديد')}</button>${btn('export')}
 <button id="sheet-study" onclick="technicalSheet()">${L("Technical sheet","ورقة بيانات القطع")}</button>
 <button id="open-studies" onclick="openStudies()">${L('Saved layouts','مشروعات الترتيب')}</button>
 <button id="layout-study" onclick="layoutStudy()">${L("Layout study","تجربة ترتيب")}</button>
 <button id="pair-edges" onclick="pairEdges()">${L("Match two edges","مطابقة ضلعين")}</button>
 <button id="classify" onclick="classifySelection()">${L("Edit group","تعديل المجموعة")}</button>
 <button id="pick-group">${L("Select all matches","تحديد كل النتائج")}</button><button id="clear-catalog-selection">${L('Clear selection','ألغِ التحديد')}</button></div>
 <div class="row"><span id="catalog-count" role="status"></span><span class="grow"></span>
 <button id="catalog-prev">${L('Previous page','الصفحة السابقة')}</button><button id="catalog-next">${L('Next page','الصفحة التالية')}</button></div></section>
 <details id="piece-tree"><summary>${L('Select vehicle groups within current results','اختيار مجموعات السيارة من النتائج الحالية')}</summary><div style="max-height:35vh;overflow:auto"></div></details>
 <div id="results" class="cards"></div>`)
 $('piece-tree').ontoggle=()=>{if($('piece-tree')?.open)filter()}
 $('search').value=catalogFilter.query
 $('archive').checked=catalogFilter.archived
 $('sort').checked=catalogFilter.sort
 for(const key of facetKeys)$('filter-'+key).value=catalogFilter.facets[key]||''
 const apply=()=>{
  catalogFilter.query=$('search').value
  catalogFilter.archived=$('archive').checked
  catalogFilter.sort=$('sort').checked
  catalogFilter.facets=Object.fromEntries(facetKeys.map(key=>[key,$('filter-'+key).value]))
  catalogFilter.page=0
  filter()
 }
 $('search').oninput=apply
 $('archive').onchange=$('sort').onchange=apply
 for(const key of facetKeys)$('filter-'+key).onchange=apply
 $('catalog-prev').onclick=()=>{catalogFilter.page--;filter()}
 $('catalog-next').onclick=()=>{catalogFilter.page++;filter()}
 $('clear-catalog-selection').onclick=()=>{catalogSelection.clear();filter()}
 $('results').onchange=event=>{
  const input=event.target
  if(!input.matches('.pick'))return
  if(!input.checked)catalogSelection.delete(input.value)
  else if(catalogSelection.size<50)catalogSelection.add(input.value)
  else{
   input.checked=false
   toast(L('Select up to 50 patterns per export.','يمكن تصدير ٥٠ باتروناً في الدفعة.'))
  }
  catalogStatus()
 }
 filter()
}
function pieceTree(results){
 const tree=$('piece-tree')
 if(!tree.open)return
 const levels=['make','model','year','generation','component','seat','assembly']
 const opened=new Set(Array.from(tree.querySelectorAll('details[open]'),d=>d.dataset.branch))
 function build(rows,depth,branch){
  const root=document.createElement('div')
  root.style.paddingInlineStart='1em'
  const groups=new Map()
  const key=levels[depth]
  for(const {item} of rows){
   const name=key?String(item.meta?.[key]??'').trim():item.name
   const token=key?catalogText(name):item.id
   if(!groups.has(token))groups.set(token,{name,items:[]})
   groups.get(token).items.push({item})
  }
  for(const [token,{name,items}] of groups){
   const box=document.createElement(key?'details':'div')
   const label=document.createElement(key?'summary':'label')
   const pick=document.createElement('input')
   pick.type='checkbox'
   pick.groupIds=items.map(({item})=>item.id)
   pick.onchange=()=>{
    const next=new Set(catalogSelection)
    for(const id of pick.groupIds)pick.checked?next.add(id):next.delete(id)
    if(next.size>50){
     toast(L('Select at most 50 patterns','اختر ٥٠ اسطمبة بحد أقصى'))
     catalogStatus()
     return
    }
    catalogSelection.clear()
    for(const id of next)catalogSelection.add(id)
    for(const el of document.querySelectorAll('#results .pick'))el.checked=next.has(el.value)
    catalogStatus()
   }
   label.append(pick,(key?L(...catalogFields[key])+' · ':'')+(name||L('Unclassified','غير مصنف'))+' ('+items.length+')')
   box.append(label)
   if(key){
    box.dataset.branch=JSON.stringify([...branch,token])
    box.open=opened.has(box.dataset.branch)
    box.append(build(items,depth+1,[...branch,token]))
   }
   root.append(box)
  }
  return root
 }
 tree.querySelector('div').replaceChildren(build(results,0,[]))
}
function catalogStatus(){
 for(const input of document.querySelectorAll('#piece-tree input')){
  const count=input.groupIds.filter(id=>catalogSelection.has(id)).length
  input.checked=count===input.groupIds.length
  input.indeterminate=count>0&&!input.checked
 }
 const qty=catalogRows.reduce((sum,{item})=>sum+(catalogSelection.has(item.id)?Number(item.meta?.requiredQty||1):0),0)
 $('catalog-count').textContent=`${catalogFilter.page+1}/${$('catalog-next').dataset.pages} · ${$('catalog-next').dataset.total} ${L('matches','نتيجة')} · ${catalogSelection.size} ${L('selected','محدد')} · ${qty} ${L('pieces required','قطعة مطلوبة')}`
 $('clear-catalog-selection').disabled=!catalogSelection.size
}
function filter(){
 const q=catalogText(catalogFilter.query).split(/\s+/).filter(Boolean)
 const facets=Object.entries(catalogFilter.facets).filter(([,value])=>value)
 const results=catalogRows.filter(({item,text})=>item.archived===catalogFilter.archived&&
  q.every(word=>text.includes(word))&&facets.every(([key,value])=>catalogText(item.meta?.[key])===value))
 pieceTree(results)
 $('pick-group').disabled=!results.length
 $('pick-group').onclick=()=>{
  const ids=new Set([...catalogSelection,...results.map(({item})=>item.id)])
  if(ids.size>50)return toast(L('Narrow the selection to 50 patterns.','قلل التحديد إلى ٥٠ اسطمبة.'))
  for(const id of ids)catalogSelection.add(id)
  filter()
 }
 if(catalogFilter.sort)results.sort((a,b)=>a.item.name.localeCompare(b.item.name))
 const pages=Math.max(1,Math.ceil(results.length/pageSize))
 catalogFilter.page=Math.max(0,Math.min(catalogFilter.page,pages-1))
 const first=catalogFilter.page*pageSize
 $('results').innerHTML=cards(results.slice(first,first+pageSize).map(row=>row.item),true)||L('No matches','لا نتائج')
 $('catalog-prev').disabled=catalogFilter.page===0
 $('catalog-next').disabled=catalogFilter.page>=pages-1
 Object.assign($('catalog-next').dataset,{pages,total:results.length})
 catalogStatus()
}

function showDxfPreview(){
 const dialog=document.createElement('dialog')
 dialog.innerHTML=`<form method="dialog"><button>${L('Close','إغلاق')}</button></form>
 <h2>${L('Review and import DXF','مراجعة واستيراد DXF')}</h2>
 <p>${L('Up to 50 separate pieces and optional holes. Closed 2D polylines or circles. Other layers are reported, not imported. Confirm after preview to save.','حتى ٥٠ قطعة منفصلة وفتحات اختيارية من دوائر أو خطوط متعددة مستوية مغلقة. تُعرض الطبقات الأخرى في التقرير ولا تُستورد. أكّد بعد المعاينة للحفظ.')}</p>
 <label>${L('ASCII DXF file','ملف DXF نصي')}<input type="file" accept=".dxf" id="dxf-source"></label>
 <label>${L('Exterior layer','طبقة المحيط')}<input id="dxf-cut" value="CUT" maxlength="255"></label>
 <label>${L('Hole layer','طبقة الفتحات')}<input id="dxf-hole" value="HOLE" maxlength="255"></label>
 <label>${L('Source units','وحدة الملف الأصلية')}<select id="dxf-unit"><option value="">${L('From file header','من ترويسة الملف')}</option><option value="mm">mm</option><option value="cm">cm</option><option value="in">in</option></select></label>
 <button id="dxf-check">${L('Check and preview','فحص ومعاينة')}</button>
 <div id="dxf-result" role="status" aria-live="polite"></div>`
 document.body.append(dialog)
 dialog.addEventListener('close',()=>dialog.remove(),{once:true})
 const q=id=>dialog.querySelector('#'+id)
 let generation=0
 dialog.addEventListener('input',event=>{
  if(!event.target.closest('#dxf-result')){
   generation++
   q('dxf-result').replaceChildren()
  }
 })
 q('dxf-check').onclick=async()=>{
  const button=q('dxf-check'),target=q('dxf-result'),file=q('dxf-source').files[0]
  target.textContent=''
  if(!file||file.size>4*1024*1024){target.textContent=L('Select a DXF up to 4 MiB.','اختر ملف DXF حتى ٤ ميجابايت.');return}
  button.disabled=true
  try{
   const ticket=++generation
   const payload={multiple:true,text:new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(await file.arrayBuffer()),cut_layer:q('dxf-cut').value,hole_layer:q('dxf-hole').value,unit:q('dxf-unit').value||null}
   const result=await api('dxf-preview',payload)
   if(!dialog.open||ticket!==generation)return
   const [x,y,X,Y]=result.bounds,pad=Math.max(result.width,result.height)*.05
   const path=result.rings.map(ring=>'M'+ring.map(p=>p.join(',')).join('L')+'Z').join('')
   const summary=`${result.width.toFixed(2)} × ${result.height.toFixed(2)} mm · ${L('Holes','الفتحات')}: ${result.hole_count} · ${L('Source unit','وحدة المصدر')}: ${result.source_unit}`
   target.innerHTML=`<p>${esc(summary)}</p><svg width="100%" height="230" viewBox="${x-pad} ${y-pad} ${X-x+2*pad} ${Y-y+2*pad}" aria-label="${L('Outline preview','معاينة الحدود')}"><path d="${path}" fill="#0d948833" fill-rule="evenodd" stroke="#0d9488" stroke-width="1" vector-effect="non-scaling-stroke"/></svg>
   <p>${L('Excluded entities (not imported)','العناصر المستبعدة (غير مستوردة)')}</p><ul>${result.excluded.map(e=>'<li>'+esc(e.layer)+' · '+esc(e.entity_type)+' · '+e.count+'</li>').join('')||'<li>'+L('None','لا يوجد')+'</li>'}</ul><p>${L('Unverified preview. No pattern saved.','معاينة غير معتمدة. لم تُحفظ اسطمبة.')}</p>`
   if(result.pieces.length>1){
    const rows=result.pieces.map((p,i)=>`<li>#${i+1} · ${p.width.toFixed(3)} × ${p.height.toFixed(3)} mm · ${L('Holes','فتحات')} ${p.hole_count}</li>`)
    target.insertAdjacentHTML('beforeend',`<p>${L('Save all as separate pieces','حفظ الكل كقطع مستقلة')} · ${rows.length}</p><ol>${rows.join('')}</ol>`)
   }
   target.insertAdjacentHTML('beforeend',`<label>${L('Pattern name','اسم الاسطمبة')}<input id="dxf-name" maxlength="160"></label>
   <label><input type="checkbox" id="dxf-confirm">${L('I checked layers, exclusions and size. Cutting review remains pending.','راجعت الطبقات والمستبعدات والمقاسات. اعتماد القص ما زال مطلوبًا.')}</label>
   <button disabled id="dxf-save">${L('Save and edit','حفظ وتعديل')}</button><p id="dxf-error"></p>`)
   q('dxf-name').value=file.name.replace(/\.dxf$/i,'').slice(0,160)
   const save=q('dxf-save')
   q('dxf-confirm').onchange=()=>save.disabled=!q('dxf-confirm').checked
   save.onclick=async()=>{
    if(ticket!==generation||!q('dxf-confirm').checked)return
    dialog.querySelectorAll('input,button,select').forEach(el=>el.disabled=true)
    dialog.oncancel=e=>e.preventDefault()
    let saved
    try{
     saved=await api('dxf-import',{...payload,proof:result.proof,confirmed:true,name:q('dxf-name').value})
    }catch(e){
     dialog.oncancel=null
     dialog.querySelectorAll('input,button,select').forEach(el=>el.disabled=false)
     q('dxf-error').textContent=e.message
     return
    }
    dialog.close()
    if(saved.ids){
     catalogSelection.clear()
     saved.ids.forEach(id=>catalogSelection.add(id))
     await go('library')
     toast(L('Imported pieces','قطع مستوردة')+' · '+saved.ids.length)
    }else await loadPart(saved.id)
   }
  }catch(e){target.textContent=e.message}
  finally{button.disabled=false}
 }
 dialog.showModal()
}

async function pairEdges(){
 if(catalogSelection.size!==2)return toast(L('Select two patterns first','حدد اسطمبتين أولاً'))
 const parts=await Promise.all([...catalogSelection].map(id=>api('get',{id})))
 if(parts.some(a=>a.calibration?.units==='px'))return toast(L('Set dimensions first','حدد المقاسات أولاً'))
 const dialog=document.createElement('dialog')
 const paths=parts.map(a=>a.paths?.[0]||linesFor(a.rings[0]))
 const refs=parts.map(({id,version})=>({id,version,edge:0,reverse:false}))
 const fields=[['distance',L('Mark distance','مسافة العلامة'),0],['ease',L('Expected difference (2 − 1)','الفرق المقصود (٢ − ١)'),0],['tolerance',L('Tolerance','الفرق المسموح'),1]]
 dialog.innerHTML=`<form method="dialog"><button>${L('Close','إغلاق')}</button></form>
 <p>${L('Original outside edges only, excluding allowance. Select a coloured span.','الأضلاع الأصلية فقط دون البدل. اختر ضلعًا من الرسم.')}</p>
 <div class="row">${parts.map((a,i)=>`<section>${i+1}. ${esc(a.name)} · v${a.version}
 <div id="map${i}"></div><label>${L('Edge','ضلع')} <input id="edge${i}" type="number" min="1" max="${paths[i].length}" value="1"></label>
 <label>${L('Consecutive edges','عدد الأضلاع المتتابعة')}<input type="number" id="chain${i}" min="1" max="${paths[i].length}" value="1"></label>
 <label><input type="checkbox" id="reverse${i}">${L('From end','من النهاية')}</label></section>`).join('')}</div>
 <label>${L('Mark','العلامة')}<input id="pair-code" value="A1" maxlength="40"></label>
 ${fields.map(([id,label,value])=>`<label>${label} mm<input id="pair-${id}" type="number" step="any" value="${value}"></label>`).join('')}
 <button id="pair-preview">${L('Compare','مقارنة')}</button>
 <button id="pair-save" disabled>${L('Save reference','حفظ الربط')}</button>
 <p id="pair-result" role="status"></p><div id="pair-history"></div>`
 document.body.append(dialog)
 dialog.onclose=()=>dialog.remove()
 dialog.showModal()
 const el=id=>dialog.querySelector('#'+id)
 let generation=0
 function render(points=[]){
  paths.forEach((nodes,i)=>{
   const ring=parts[i].rings[0],x=Math.min(...ring.map(p=>p[0])),y=Math.min(...ring.map(p=>p[1]))
   const {width:w,height:h}=parts[i].metrics,pad=Math.max(w,h)/20
   el('map'+i).innerHTML=`<svg width="260" height="145" viewBox="${x-pad} ${y-pad} ${w+2*pad} ${h+2*pad}">
   ${nodes.map((n,j)=>`<path data-index="${j}" d="M${n.p}${pathD(n,nodes[(j+1)%nodes.length].p)}" fill="none" stroke="${(j-refs[i].edge+nodes.length)%nodes.length<(refs[i].count??1)?'#ef9827':'#238d88'}" stroke-width="5" vector-effect="non-scaling-stroke"/>`).join('')}
   ${points[i]?`<circle cx="${points[i][0]}" cy="${points[i][1]}" r="${pad/2}" fill="#e04768"/>`:''}</svg>`
  })
 }
 function invalidate(){
  generation++
  refs.forEach((r,i)=>{r.edge=+el('edge'+i).value-1;r.count=+el('chain'+i).value;r.reverse=el('reverse'+i).checked})
  el('pair-save').disabled=true
  el('pair-result').textContent=''
  render()
 }
 dialog.oninput=invalidate
 dialog.onclick=e=>{
  const path=e.target.closest('[data-index]')
  if(path){el('edge'+path.closest('div').id.slice(-1)).value=+path.dataset.index+1;invalidate()}
 }
 const summary=r=>`${r.code} · ${r.refs.map(a=>a.length.toFixed(3)).join(' / ')} mm · Δ ${r.delta.toFixed(3)} mm · ${r.mismatch?L('Mismatch, review','اختلاف يحتاج مراجعة'):L('Within tolerance','ضمن الفرق المسموح')}`
 async function history(){
  const {records}=await api('seam-pair',{refs,history:true})
  el('pair-history').replaceChildren(...records.map(record=>{
   const row=document.createElement('button')
   row.disabled=record.stale
   row.textContent=summary(record)+(record.stale?L(' · Revision changed',' · تغيرت النسخة'):'')
   row.onclick=()=>{
    const ordered=refs.map(r=>record.refs.find(a=>a.id===r.id))
    ordered.forEach((a,i)=>{el('edge'+i).value=a.edge+1;el('chain'+i).value=a.count||1;el('reverse'+i).checked=a.reverse})
    el('pair-code').value=record.code
    for(const [k] of fields)el('pair-'+k).value=k==='ease'&&ordered[0]!==record.refs[0]?-record.ease:record[k]
    invalidate()
    render(ordered.map(a=>a.point))
   }
   return row
  }))
 }
 async function compare(save){
  const ticket=++generation
  el('pair-save').disabled=true
  try{
   const payload={refs,code:el('pair-code').value,save}
   for(const [k] of fields){
    const input=el('pair-'+k)
    if(!input.value)throw Error(L('Enter all distances','أدخل كل المسافات'))
    payload[k]=+input.value
   }
   const result=await api('seam-pair',payload)
   if(ticket!==generation)return
   render(result.refs.map(r=>r.point))
   el('pair-result').textContent=summary(result)
   if(save)await history()
   else el('pair-save').disabled=false
  }catch(e){if(ticket===generation)el('pair-result').textContent=e.message}
 }
 el('pair-preview').onclick=()=>compare(false)
 el('pair-save').onclick=()=>compare(true)
 render()
 await history()
}

function classifySelection(){
 const refs=catalogRows.filter(({item})=>catalogSelection.has(item.id)).map(({item:{id,version}})=>({id,version}))
 if(!refs.length)return toast(L('Select pieces first','حدّد القطع أولًا'))
 const dlg=document.createElement('dialog')
 const keys=['make','model','generation','year','seat','component','assembly','material','requiredQty']
 dlg.innerHTML=`<form method="dialog"><button>${L('Cancel','إلغاء')}</button></form>
 <h3>${L('Edit group','تعديل المجموعة')} · ${refs.length}</h3>
 <p>${L('Checked fields replace existing values. New revisions invalidate seam links. Reopen affected tabs.','الحقول المحددة تستبدل القيم القديمة. المراجعة الجديدة تبطل روابط الخياطة. أعد فتح التبويبات المتأثرة.')}</p>
 ${keys.map(k=>`<div class="row"><label><input type="checkbox" id="use-${k}">${L(...catalogFields[k])}</label><input id="group-${k}" maxlength="160"></div>`).join('')}
 <button id="group-save">${L('Apply to selection','تطبيق على المحدد')}</button><p role="status"></p>`
 document.body.append(dlg)
 dlg.onclose=()=>dlg.remove()
 dlg.showModal()
 keys.forEach(k=>$('group-'+k).oninput=()=>$('use-'+k).checked=true)
 $('group-save').onclick=async e=>{
  const button=e.target
  button.disabled=true
  const fields=Object.fromEntries(keys.filter(k=>$('use-'+k).checked).map(k=>[k,$('group-'+k).value.trim()]))
  try{
   const {count}=await api('classify',{refs,fields})
   dlg.close()
   await go('library')
   toast(L('Updated','تم تعديل')+' · '+count)
  }catch(err){dlg.querySelector('[role=status]').textContent=err.message;button.disabled=false}
 }
}
