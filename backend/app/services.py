import json,re
from datetime import datetime,timezone
from .catalog import CAT,allowed
from .models import M
from .database import hash_password
from .validation import SCHEMAS
from .rules import require,validate,move,alert

def now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')

def row(obj):
    return {k:getattr(obj,k) for k in ['id','created_at','updated_at',*CAT[obj.__table__.name]['fields']]}

def check(kind,user,action='read'):
    if not allowed(kind,user.role-1,action):
        raise PermissionError('Action unavailable for your role')

def visible(db,user,k):
    check(k,user)
    model=M[k]
    query=db.query(model)
    if k=='notifications':
        return query.filter_by(recipient=user.id)
    if user.role==2:
        if k=='projects':
            return query.filter_by(customer=user.customer)
        query=query.filter(model.project.in_(db.query(M['projects'].id).filter_by(customer=user.customer)))
        if k=='documents':
            query=query.filter_by(status='Approved')
    if user.role==6 and k=='work_orders':
        query=query.filter_by(operator=user.id)
    if user.role==6 and k=='production_records':
        query=query.filter(model.work_order.in_(db.query(M['work_orders'].id).filter_by(operator=user.id)))
    return query

def get(db,user,k,i):
    obj=visible(db,user,k).filter_by(id=i).first()
    if not obj:
        raise LookupError('Record unavailable')
    return obj

def track(db,user,k,obj,action):
    obj.updated_at=now()
    db.flush()
    d=row(obj)
    db.add(M['audit_logs'](actor=user.email,resource=k,record=obj.id,action=action,snapshot=json.dumps(d)))
    msg=alert(k,d) if action!='Deleted' else None
    if msg:
        for u in db.query(M['users']).filter_by(status='Active'):
            if allowed(k,u.role-1) and visible(db,u,k).filter_by(id=obj.id).first():
                if u.role==1 or u.role in (2,4) or u.role-1 in CAT[k]['writers']:
                    db.add(M['notifications'](recipient=u.id,resource=k,record=obj.id,message=msg,status='Unread'))
    db.flush()

def save(db,user,k,payload,i=None):
    check(k,user,'edit' if i else 'create')
    obj=get(db,user,k,i) if i else M[k]()
    data=dict(payload)
    password=data.pop('password',None) if k=='users' else None
    if user.role==2:
        if k!='comments':
            data['status']='Pending'
        for field in ('engineer','return_tracking','evidence','decision_note','tracking'):
            data.pop(field,None)
    if k=='documents':
        data.update(owner=user.email,status='Draft')
    if k=='comments':
        data['author']=user.email
    d=SCHEMAS[k].model_validate(data).model_dump(mode='json')
    validate(k,d)
    if i and 'project' in d:
        require(d['project']==obj.project,'Project cannot be changed')
    refs={}
    for field,spec in CAT[k]['fields'].items():
        t=spec['type']
        if t.startswith('@') and d[field]:
            ref=get(db,user,t[1:],d[field])
            refs[field]=ref
            if 'project' in d and hasattr(ref,'project'):
                require(ref.project==d['project'],'Choose a record from the same project')
    if k=='users':
        require(not i or user.id!=i,'Use Settings for your own account')
        require((d['role']==2)==bool(d['customer']),'Only customers need an organization')
        d['email']=d['email'].lower()
        require(re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+',d['email']),'Invalid email')
        if not i or password:
            require(isinstance(password,str) and 10<=len(password)<=200,'Use 10–200 password characters')
            obj.password_hash=hash_password(password)
        obj.epoch=(obj.epoch or 0)+1
    if k=='projects' and i:
        require(d['customer']==obj.customer and d['facility']==obj.facility,'Organization and site are fixed after creation')
    if k=='milestones' and i:
        dep=refs.get('dependency')
        while dep:
            require(dep.id!=i,'Circular milestone dependency')
            dep=dep.dependency_ref
    if k=='work_orders':
        require(refs['line'].facility==refs['project'].facility,'Line belongs to another facility')
    if k=='ncr_records' and d['status']=='Closed':
        actions=db.query(M['capa_records']).filter_by(ncr=i).all() if i else []
        require(actions and all(a.status=='Verified' for a in actions),'Verify all linked CAPAs before closing')
    if k=='capa_records':
        require(refs['ncr'].status!='Closed','Reopen the NCR first')
        require(not i or obj.ncr==d['ncr'],'NCR link is fixed')
    if k=='repair_cases':
        require(refs['rma'].status in ('Approved','Returned'),'Approve the RMA first')
        if not i or obj.cost!=d['cost']:
            require(d['approval']=='Pending','New quotations require approval')
        elif user.role!=1:
            require(d['approval']==obj.approval,'Customer must decide on the quote')
    if k=='warranty_claims':
        warranty=refs['warranty']
        require(warranty.start<=d['date']<=warranty.end,'Outside warranty period')
    if k=='inventory_items' and i:
        require((d['stock'],d['allocated'])==(obj.stock,obj.allocated),'Use an inventory transaction to change stock')
    if k=='inventory_transactions':
        item=refs['item']
        action=d['action']
        if action=='Transfer':
            other=refs.get('destination')
            require(other and other!=item and other.sku==item.sku,'Choose another bin with the same SKU')
            other.stock+=d['quantity']
            track(db,user,'inventory_items',other,'Transfer in')
        if action in ('Allocate','Consume'):
            require(d['work_order'],'Select the work order')
            if action=='Consume':
                movements=db.query(M[k]).filter_by(item=item.id,work_order=d['work_order']).all()
                balance=sum(x.quantity*(1 if x.action=='Allocate' else -1) for x in movements if x.action in ('Allocate','Consume'))
                require(d['quantity']<=balance,'Allocate to this work order first')
        item.stock,item.allocated=move(item.stock,item.allocated,action,d['quantity'])
        track(db,user,'inventory_items',item,action)
    if k=='purchase_orders':
        require(d['status'] not in ('Completed','Partially Received') or (i and obj.status==d['status']),'Use receipt quantities to advance this order')
        if i and obj.status in ('Completed','Partially Received'):
            require(d['status']==obj.status,'Receipts control order status')
    if k=='purchase_order_items':
        po=refs['purchase_order']
        require(po.status not in ('Cancelled','Completed'),'Order is closed')
        require(not i or (obj.item,obj.purchase_order)==(d['item'],po.id),'Item and PO are fixed')
        delta=d['received']-(obj.received if i else 0)
        require(delta>=0,'Receipt totals cannot decrease')
        if delta:
            require(po.status in ('Approved','Ordered','Partially Received'),'Approve the order before receipt')
            save(db,user,'inventory_transactions',dict(project=d['project'],item=d['item'],quantity=delta,action='In',note=po.name))
    if k=='spare_part_orders':
        require(d['quantity']>0,'Enter quantity')
        if i:
            require((obj.part,obj.quantity)==(d['part'],d['quantity']),'Order lines are fixed')
        sent=('Dispatched','Delivered')
        if i and obj.status in sent:
            require(d['status'] in sent,'Already dispatched')
        elif d['status'] in sent:
            part=refs['part']
            require(part.stock>=d['quantity'],'Insufficient spare parts')
            part.stock-=d['quantity']
            track(db,user,'spare_parts',part,'Dispatch')
    for key,value in d.items():
        setattr(obj,key,value)
    db.add(obj)
    track(db,user,k,obj,'Updated' if i else 'Created')
    if k=='purchase_order_items' and delta:
        lines=db.query(M[k]).filter_by(purchase_order=po.id).all()
        po.status='Completed' if all(x.received==x.quantity for x in lines) else 'Partially Received'
        track(db,user,'purchase_orders',po,'Received')
    return row(obj)
