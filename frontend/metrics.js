export const title=k=>k.replaceAll('_',' ').replace(/\b\w/g,c=>c.toUpperCase()).replace(/\b(Rma|Capa|Ncr|Sku|Wip)\b/g,w=>w.toUpperCase())
export const sum=(a,k)=>a.reduce((s,x)=>s+x[k],0)
const pct=(x,y)=>y?(x*100/y).toFixed(1)+'%':'—'
export const today=()=>new Date().toISOString().slice(0,10)
export function enrich(k,o,db){
 const extra={}
 if(k==='inventory_items'){
  extra.available=o.stock-o.allocated
  extra.signal=extra.available<=o.minimum?'Low stock':'Available'
  extra.value=+(o.stock*o.unit_cost).toFixed(2)
 }
 if(k==='production_records'){
  extra.good=o.actual-o.defective
  extra.yield=pct(extra.good,o.actual)
  extra.achievement=pct(o.actual,o.planned)
  extra.defect_rate=pct(o.defective,o.actual)
  const w=db.work_orders.find(x=>x.id===o.work_order)
  extra.line=w?.line
  const capacity=db.production_lines?.find(x=>x.id===w?.line)?.capacity
  if(capacity)extra.utilization=pct(o.actual,capacity)
 }
 if(k==='forecasts'){
  const item=db.inventory_items.find(x=>x.id===o.item)
  extra.shortage=Math.max(0,o.demand-item.stock+item.allocated)
  extra.accuracy=o.actual==null?'—':pct(Math.max(0,o.actual-Math.abs(o.actual-o.demand)),o.actual)
 }
 if(k==='purchase_order_items')extra.total=+(o.quantity*o.unit_price).toFixed(2)
 if(k==='warranties')extra.coverage=o.start<=today()&&today()<=o.end?'Active':'Outside term'
 if(k==='milestones')extra.schedule=o.status!=='Completed'&&o.planned<today()?'Overdue':o.planned
 if(k==='certifications')extra.days_left=Math.ceil((Date.parse(o.expiry)-Date.now())/86400000)
 return {...o,...extra}
}
export function metrics(db){
 const {projects:p=[],production_records:a=[],inventory_items:i=[],shipments:s=[],rma_requests:r=[],inspections:q=[],milestones:m=[],repair_cases:c=[],warranty_claims:w=[],purchase_orders:b=[]}=db
 const n=sum(a,'actual'),f=sum(a,'defective'),del=s.filter(x=>x.status==='Delivered')
 const count=(arr,state)=>arr.filter(x=>x.status===state).length
 const stats={
 Projects:{Projects:p.length,Active:p.length-count(p,'Completed'),Completed:count(p,'Completed'),Delayed:count(p,'Delayed'),'At risk':count(p,'At Risk'),Overdue:m.filter(x=>x.schedule==='Overdue').length},
 Production:{Output:n,Target:sum(a,'planned'),Achievement:pct(n,sum(a,'planned')),Yield:pct(n-f,n),Defects:pct(f,n),Good:n-f,Defective:f,Rework:sum(a,'rework'),WIP:sum(a,'wip')},
 Quality:{Inspections:q.length,Passed:q.filter(x=>!x.failed).length,Failed:q.filter(x=>x.failed).length,'Failure rate':pct(sum(q,'failed'),sum(q,'inspected')),'Open NCRs':(db.ncr_records||[]).filter(x=>x.status!=='Closed').length,'Open CAPAs':(db.capa_records||[]).filter(x=>x.status!=='Verified').length,'Expiry ≤30d':(db.certifications||[]).filter(x=>x.days_left<=30).length,'Open audits':(db.audits||[]).filter(x=>x.status!=='Closed').length},
 Inventory:{'Stock units':sum(i,'stock'),Available:sum(i,'available'),'Low stock':i.filter(x=>x.signal==='Low stock').length,'Value (₹)':sum(i,'value')},
 Logistics:{Shipments:s.length,Delivered:del.length,Delayed:count(s,'Delayed'),'On time':pct(del.filter(x=>x.delivered&&x.delivered<=x.expected).length,del.length)},
 'After-sales':{Returns:r.length,Pending:count(r,'Pending'),'Open returns':r.filter(x=>!['Closed','Rejected'].includes(x.status)).length,'Open repairs':c.length-count(c,'Completed'),'Repairs done':count(c,'Completed'),'Pending claims':count(w,'Pending'),'Approved claims':count(w,'Approved'),'Spare units':sum(db.spare_parts||[],'stock')},
 'Supply chain':{Suppliers:db.suppliers?.length||0,'Active POs':b.filter(x=>!['Cancelled','Completed'].includes(x.status)).length,'Pending POs':count(b,'Pending'),'Shortage units':sum(db.forecasts||[],'shortage')}
 }
 return stats
}
export function group(rows,key,field){
 const result=new Map()
 for(const r of rows){
  const label=key(r)
  result.set(label,(result.get(label)||0)+(field?r[field]:1))
 }
 return Array.from(result,([name,value])=>({name,value})).sort((a,b)=>String(a.name).localeCompare(String(b.name)))
}
export function period(d,by){
 if(by==='Month')return d.slice(0,7)
 if(by==='Week'){
  const t=new Date(d)
  t.setUTCDate(t.getUTCDate()-(t.getUTCDay()+6)%7)
  return t.toISOString().slice(0,10)
 }
 return d
}
