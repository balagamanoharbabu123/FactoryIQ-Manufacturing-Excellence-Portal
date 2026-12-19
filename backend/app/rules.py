from datetime import date,timedelta

def require(ok,msg):
    if not ok:
        raise ValueError(msg)

def validate(kind,d):
    if kind=='projects':
        require(d['expected']>=d['start'],'Expected end precedes start')
        require(not d.get('actual') or d['actual']>=d['start'],'Actual end precedes start')
    if kind=='production_records':
        require(d['planned']>0 and max(d['defective'],d['rework'])<=d['actual'],'Check planned and actual quantities')
    if kind=='inspections':
        require(d['inspected']>0 and d['passed']+d['failed']==d['inspected'],'Passed + failed must equal inspected')
    if kind=='inventory_items':
        require(d['allocated']<=d['stock'] and d['minimum']<=d['maximum'],'Check allocations and stock limits')
    if kind=='purchase_order_items':
        require(0<=d['received']<=d['quantity'] and d['quantity']>0,'Invalid received quantity')
    if kind=='capa_records' and d['status']=='Verified':
        require(d['verification'],'Enter effectiveness verification')
    if kind=='repair_cases' and d['status']=='Completed':
        require(d['final_test'] and d['approval']=='Approved','Approval and final test are required')
    if kind=='shipments':
        require(d['expected']>=d['dispatch'],'ETA precedes dispatch')
        require(d['status']!='Delivered' or d['delivered'],'Enter delivery date')
        require(not d['delivered'] or d['delivered']>=d['dispatch'],'Delivery precedes dispatch')
    if kind=='warranties':
        require(d['start']<=d['end'],'Invalid warranty dates')
    if kind=='certifications':
        require(d['issued']<=d['expiry'],'Invalid certificate dates')

def move(stock,allocated,action,quantity):
    require(quantity>0 or action=='Adjust','Enter a positive quantity')
    if action=='Allocate':
        allocated+=quantity
    elif action=='Consume':
        allocated-=quantity
        stock-=quantity
    elif action=='Adjust':
        stock=quantity
    elif action=='In':
        stock+=quantity
    else:
        stock-=quantity
    require(0<=allocated<=stock,'Insufficient available or allocated stock')
    return stock,allocated

def alert(k,d):
    today=date.today()
    now=today.isoformat()
    status=d.get('status')
    if k=='inventory_items' and d['stock']-d['allocated']<=d['minimum']:
        return 'Low stock · '+d['name']
    if k=='certifications' and d['expiry']<=(today+timedelta(days=30)).isoformat():
        return 'Review certificate expiry · '+d['name']
    if k=='capa_records' and status!='Verified' and d['due']<=(today+timedelta(days=7)).isoformat():
        return 'CAPA due · '+d['due']
    if k=='milestones' and status!='Completed' and (d['planned']<now or status=='Delayed'):
        return 'Delayed milestone · '+d['name']
    if k=='shipments' and status not in ('Delivered','Returned') and (status=='Delayed' or d['expected']<now):
        return 'Shipment delay · '+d['name']
    if k=='production_records' and d['planned']>d['actual']:
        return 'Below production target'
    if k=='inspections' and d['failed']:
        return 'Inspection failures'
    if k=='work_orders' and status=='Completed':
        return 'Work order completed'
    if k in ('purchase_orders','purchase_order_items','rma_requests','warranty_claims','ncr_records','documents','comments','engineering_changes','repair_cases'):
        return k.replace('_',' ').title()+' · '+(status or 'Updated')
