"""Shared relational schema, validation and form metadata.
? optional, # count, $ nonnegative decimal, % percentage, @ reference, ~ date.
"""
ROLES = ['Super Admin','Customer','Engineering Manager','Project Manager',
         'Production Manager','Production Operator','Quality Manager','Quality Engineer',
         'Supply Chain Manager','Logistics Manager','Service Manager','Service Engineer']
CAT = {}
def table(name, section, roles, spec, states='', customer=False):
    fields = {}
    for token in spec.split():
        key, _, kind = token.partition(':')
        fields[key.strip('?')] = dict(type=kind.replace('_',' ') if '|' in kind else kind or 'text', required=not key.endswith('?'))
    if states:
        fields['status'] = dict(type='|'.join(states.split('/')), required=True)
    CAT[name] = dict(section=section, fields=fields, writers=[0,*roles], customer=customer)

A='Administration'
P='Projects'
M='Production'
Q='Quality'
S='Supply chain'
I='Inventory'
L='Logistics'
R='After-sales'
D='Documents'
p='project:@projects '
w=p+'work_order:@work_orders '
q=[6,7]
r=[10,11]
table('roles',A,[],'name')
table('customers',A,[],'name contact email')
table('facilities',A,[],'name city capacity:#')
table('users',A,[],'name email role:@roles customer?:@customers','Active/Disabled')
table('projects',P,[3],'name customer:@customers facility:@facilities manager:@users start:~ expected:~ actual?:~ priority:Normal|High|Critical progress:% stage:R&D|NPI|Production description?:memo','On Track/At Risk/Delayed/Completed',True)
table('project_members',P,[3],p+'member:@users responsibility')
table('milestones',P,[3,2],p+'name owner planned:~ actual?:~ dependency?:@milestones critical:Yes|No delay_reason?:memo','Planned/In Progress/Delayed/Completed',True)
table('stage_gates',P,[2,3],p+'name requirements:memo prototype checklist:memo reviewer','Pending/Approved/Rejected')
table('engineering_changes',P,[2],p+'name revision impact:memo owner','Draft/Review/Approved/Released')
table('production_lines',M,[4],'name facility:@facilities capacity:# constraint_note? changeover_minutes?:# transfer?','Active/Stopped')
table('work_orders',M,[4,3],p+'name line:@production_lines operator:@users stage target:# cycle_seconds:$ bottleneck?','Queued/Running/Blocked/Completed',True)
table('production_records',M,[4,5],w+'date:~ shift:Morning|Evening|Night planned:# actual:# defective:# rework:# wip:#',customer=True)
table('inspections',Q,q,w+'date:~ method:AOI|X-ray|Visual|Functional inspected:# passed:# failed:# evidence?:@documents')
table('defects',Q,q,w+'category station severity:Minor|Major|Critical engineer date:~ description:memo escaped:Yes|No','Open/Resolved')
table('ncr_records',Q,q,p+'defect:@defects affected containment:memo owner evidence?:@documents','Open/Contained/Closed')
table('capa_records',Q,q,p+'ncr:@ncr_records root_cause:memo five_why?:memo fishbone?:memo corrective:memo preventive:memo owner due:~ verification?:memo','Open/In Progress/Verified')
table('certifications',Q,q,p+'name number category:ISO|IATF|AS|EN|IRIS|NADCAP|FDA issuer issued:~ expiry:~ certificate?:@documents','Current/Renewal/Expired')
table('audits',Q,q,p+'name auditor date:~ checklist:memo findings?:memo actions?:memo calibration? gage_rr?','Scheduled/Open/Closed')
table('suppliers',S,[8],'name contact lead_days:# performance:%','Active/Inactive')
table('purchase_orders',S,[8],p+'name supplier:@suppliers expected:~','Draft/Pending/Approved/Ordered/Partially Received/Completed/Cancelled')
table('purchase_order_items',S,[8],p+'purchase_order:@purchase_orders item:@inventory_items quantity:# unit_price:$ received:# inspection?')
table('inventory_items',I,[8],p+'name sku stock:# allocated:# minimum:# maximum:# unit_cost:$ location bin consignment:Yes|No alternate? last_buy?:~ redesign?','Active/NRND/EOL')
table('inventory_transactions',I,[8],p+'item:@inventory_items action:In|Out|Transfer|Adjust|Allocate|Consume quantity:# destination?:@inventory_items work_order?:@work_orders note?')
table('forecasts',S,[8],p+'item:@inventory_items date:~ demand:# committed:# actual?:#')
table('shipments',L,[9],p+'name order_ref carrier tracking dispatch:~ expected:~ delivered?:~ customs? exception?','Created/Ready for Dispatch/Dispatched/In Transit/Out for Delivery/Delivered/Delayed/Returned',True)
table('rma_requests',R,r,p+'product reason description:memo engineer? return_tracking? evidence?:@documents','Pending/Approved/Rejected/Returned/Closed',True)
table('repair_cases',R,r,p+'rma:@rma_requests technician diagnosis:memo cost:$ approval:Pending|Approved|Rejected activities?:memo final_test? outbound?','Open/Quoted/Repairing/Completed',True)
table('warranties',R,r,p+'product serial start:~ end:~',customer=True)
table('warranty_claims',R,r,p+'warranty:@warranties issue:memo date:~ decision_note?','Pending/Approved/Rejected/Closed',True)
table('spare_parts',R,r,p+'name sku stock:# cross_reference price:$',customer=True)
table('spare_part_orders',R,r,p+'part:@spare_parts quantity:# tracking?','Pending/Dispatched/Delivered/Cancelled',True)
table('documents',D,[2,3,4,6,7,8,9,10,11],p+'name category:BOM|Engineering_Drawings|Technical_Specifications|Quality_Reports|Inspection_Reports|Certificates|Audit_Documents|Test_Results|Production_Reports|Customer_Documents work_order?:@work_orders owner?','Draft/Submitted/Approved/Rejected',True)
table('document_versions',D,[],p+'document:@documents revision:# filename stored author')
table('document_approvals',D,[],p+'document:@documents revision:# decision reviewer comment:memo')
table('comments',D,list(range(1,12)),p+'topic message:memo attachment?:@documents author?',customer=True)
table('knowledge_articles',D,[2,3,4,6,8,10],p+'name category:FAQ|Training|Procedure|Contacts|Test body:memo',customer=True)
table('notifications',A,[],'recipient:@users resource record:# message','Unread/Read')
table('audit_logs',A,[],'actor resource record:# action snapshot:memo')
LOCKED={'roles','notifications','audit_logs','document_versions','document_approvals'}
def allowed(kind, role, action='read'):
    if kind not in CAT:
        return False
    if action=='read':
        if kind=='notifications':
            return True
        if role==1:
            return CAT[kind]['customer']
        return role==0 or kind!='audit_logs'
    if kind in LOCKED:
        return False
    if role==1:
        return action=='create' and kind in ('rma_requests','comments','warranty_claims','spare_part_orders')
    if action=='delete' and kind in ('inventory_transactions','users','purchase_order_items'):
        return False
    if action=='edit' and kind=='inventory_transactions':
        return False
    return role in CAT[kind]['writers']
