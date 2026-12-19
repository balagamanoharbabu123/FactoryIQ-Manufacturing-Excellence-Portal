"""Run against the demo database. All business writes are rolled back."""
import unittest
from app.services import *
from app.models import Session
from app.files import accept,review
from app.validation import Review
from app.database import verify

class Domain(unittest.TestCase):
    def setUp(self):
        self.db=Session()
        self.addCleanup(self.db.close)
        self.admin=self.db.get(M['users'],1)
        self.customer=self.db.get(M['users'],2)

    def edit(self,k,i,**changes):
        obj=get(self.db,self.admin,k,i)
        d={key:getattr(obj,key) for key in CAT[k]['fields']}
        return save(self.db,self.admin,k,{**d,**changes},i)

    def test_seed(self):
        for k in CAT:
            for obj in self.db.query(M[k]):
                d={f:getattr(obj,f) for f in CAT[k]['fields']}
                SCHEMAS[k].model_validate(d)
                validate(k,d)
        self.assertTrue(verify('FactoryIQ!2026',self.admin.password_hash))
        self.assertEqual(self.db.get(M['production_records'],1).work_order_ref.project,1)

    def test_access(self):
        self.assertEqual(visible(self.db,self.customer,'projects').count(),8)
        with self.assertRaises(LookupError):
            get(self.db,self.customer,'documents',2)
        with self.assertRaises(PermissionError):
            save(self.db,self.customer,'projects',{})
        with self.assertRaises(LookupError):
            save(self.db,self.customer,'rma_requests',dict(project=2,product='X',reason='Fault',description='Test'))

    def test_rma(self):
        d=save(self.db,self.customer,'rma_requests',dict(project=1,product='Board',reason='Fault',description='Test',status='Approved'))
        self.assertEqual(d['status'],'Pending')
        self.edit('rma_requests',d['id'],status='Approved')
        self.assertTrue(visible(self.db,self.admin,'notifications').filter_by(resource='rma_requests',record=d['id']).count())

    def test_receipts(self):
        self.edit('purchase_order_items',1,received=10)
        self.edit('purchase_order_items',1,received=10)
        self.assertEqual(self.db.get(M['inventory_items'],1).stock,40)
        self.edit('purchase_order_items',1,received=50)
        self.assertEqual(self.db.get(M['purchase_orders'],1).status,'Completed')
        for action in ['Allocate','Consume']:
            save(self.db,self.admin,'inventory_transactions',dict(project=1,work_order=1,item=1,action=action,quantity=5))
        self.assertEqual(self.db.get(M['inventory_items'],1).stock,75)
        with self.assertRaises(ValueError):
            move(10,9,'Out',5)

    def test_quality(self):
        with self.assertRaises(ValueError):
            self.edit('inspections',1,passed=200)
        with self.assertRaises(ValueError):
            self.edit('ncr_records',1,status='Closed')
        self.edit('capa_records',1,status='Verified',verification='Passed')
        self.edit('ncr_records',1,status='Closed')

    def test_files(self):
        self.assertEqual(accept('../a.txt',b'text'),'a.txt')
        with self.assertRaises(ValueError):
            accept('fake.pdf',b'fake')
        self.edit('documents',1,name='Test')
        with self.assertRaises(LookupError):
            get(self.db,self.customer,'documents',1)
        for decision in ['Submitted','Approved']:
            review(self.db,self.admin,1,Review(decision=decision,comment='OK'))
        self.assertEqual(get(self.db,self.customer,'documents',1).name,'Test')

    def test_project_to_dispatch(self):
        project=save(self.db,self.admin,'projects',dict(name='Trial',customer=1,facility=1,manager=4,start='2026-11-01',expected='2027-01-01',priority='Normal',progress=40,stage='Production',status='On Track'))['id']
        wo=save(self.db,self.admin,'work_orders',dict(project=project,name='Trial build',line=1,operator=6,stage='Assembly',target=100,cycle_seconds=15,status='Running'))['id']
        operator=self.db.get(M['users'],6)
        save(self.db,operator,'production_records',dict(project=project,work_order=wo,date='2026-12-01',shift='Night',planned=100,actual=96,defective=1,rework=0,wip=4))
        save(self.db,self.admin,'inspections',dict(project=project,work_order=wo,date='2026-12-01',method='Visual',inspected=96,passed=95,failed=1))
        shipment=save(self.db,self.admin,'shipments',dict(project=project,name='Trial shipment',order_ref=str(wo),carrier='Courier',tracking='A102',dispatch='2026-12-02',expected='2026-12-07',status='In Transit'))
        self.assertEqual(get(self.db,self.customer,'shipments',shipment['id']).project,project)

    def test_upload_and_bundle(self):
        import tempfile
        from pathlib import Path
        from unittest.mock import patch
        from app.files import upload,bundle
        with tempfile.TemporaryDirectory() as tmp,patch('app.files.FILES',Path(tmp)):
            upload(self.db,self.admin,1,'revision.txt',b'Sample')
            for state in ('Submitted','Approved'):
                review(self.db,self.admin,1,Review(decision=state,comment='OK'))
            self.assertTrue(bundle(self.db,self.customer,1).startswith(b'PK'))

    def test_service(self):
        self.edit('repair_cases',1,approval='Approved',status='Repairing')
        self.edit('repair_cases',1,activities='Replaced capacitor',final_test='Pass',outbound='OUT99',status='Completed')
        self.assertEqual(get(self.db,self.customer,'repair_cases',1).outbound,'OUT99')
        with self.assertRaises(ValueError):
            self.edit('warranty_claims',1,date='2001-01-01')

if __name__=='__main__':
    unittest.main()
