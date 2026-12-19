const catalogFields={
 make:['Manufacturer','الشركة'],model:['Model','الطراز'],year:['Year','السنة'],
 generation:['Generation','الجيل'],seat:['Seat','المقعد'],component:['Component','المكوّن'],
 code:['Pattern code','كود الباترون'],piece:['Piece number','رقم القطعة'],
 revision:['Workshop revision','مراجعة الورشة'],side:['Side','الجانب'],
 material:['Material','الخامة'],notes:['Notes','ملاحظات']
}
const facetKeys=['make','model','year','seat','component','revision']
const catalogFilter={query:'',archived:false,sort:false,facets:{},page:0}
const catalogSelection=new Set()
const pageSize=36
let catalogRows=[],catalogDuplicates
const catalogText=value=>String(value??'').normalize('NFKC').trim().toLowerCase()

function catalogMetadata(a){
 return Object.entries(catalogFields).map(([key,names])=>
  `<label>${L(...names)}<input id="${key}" value="${esc(a.meta?.[key])}" maxlength="${key==='notes'?2000:160}"></label>`).join('')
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
 shell(`<section class="catalog-options"><div class="row"><input id="search" type="search" aria-label="${L('Search name or metadata','ابحث في الاسم أو البيانات')}" placeholder="${L('Search name or metadata','ابحث في الاسم أو البيانات')}">
 <label><input type="checkbox" id="archive">${L('Archived','الأرشيف')}</label><label><input type="checkbox" id="sort">A–Z</label>
 <button onclick="newManualPattern()">${L('Free drawing · New manual pattern','رسم حر · باترون يدوي جديد')}</button>${btn('export')}
 <button id="clear-catalog-selection">${L('Clear selection','ألغِ التحديد')}</button></div><div class="catalog-facets">${facets.join('')}</div>
 <div class="row"><span id="catalog-count" role="status"></span><span class="grow"></span>
 <button id="catalog-prev">${L('Previous page','الصفحة السابقة')}</button><button id="catalog-next">${L('Next page','الصفحة التالية')}</button></div></section>
 <div id="results" class="cards"></div>`)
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
function catalogStatus(){
 $('catalog-count').textContent=`${catalogFilter.page+1}/${$('catalog-next').dataset.pages} · ${$('catalog-next').dataset.total} ${L('matches','نتيجة')} · ${catalogSelection.size} ${L('selected','محدد')}`
 $('clear-catalog-selection').disabled=!catalogSelection.size
}
function filter(){
 const q=catalogText(catalogFilter.query).split(/\s+/).filter(Boolean)
 const facets=Object.entries(catalogFilter.facets).filter(([,value])=>value)
 const results=catalogRows.filter(({item,text})=>item.archived===catalogFilter.archived&&
  q.every(word=>text.includes(word))&&facets.every(([key,value])=>catalogText(item.meta?.[key])===value))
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
