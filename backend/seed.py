"""Deterministic business records. Dates are relative to the first seed."""
from init_db import initialize,DB
from app.database import FILES,hash_password
from app.catalog import CAT,ROLES
import sqlite3
from datetime import date,timedelta

def day(n):
    return (date.today()+timedelta(days=n)).isoformat()

def seed():
    initialize()
    with sqlite3.connect(DB) as db:
        db.execute('pragma foreign_keys=on')
        if db.execute('select count(*) from users').fetchone()[0]:
            print('Existing users found. Seed skipped.')
            return
        def add(table,*values,**extra):
            keys=list(CAT[table]['fields'])
            assert len(keys)==len(values),(table,keys,values)
            cols=','.join('"'+k+'"' for k in keys+list(extra))
            vals=(*values,*extra.values())
            db.execute(f'insert into {table} ({cols}) values ('+','.join(['?']*len(vals))+')',vals)
        for name in ROLES:
            add('roles',name)
        for i,name in enumerate(['Aster Mobility','Helix Controls']):
            add('customers',name,['Anika','Ravi'][i],f'contact{i}@example.com')
        for i,login in enumerate('admin customer engineering projects production operator quality inspector supply logistics service technician helix'.split()):
            add('users',login.title(),login+'@factoryiq.test',i+1 if i<12 else 2,
                {1:1,12:2}.get(i),'Active',password_hash=hash_password('FactoryIQ!2026'))
        for i,city in enumerate(['Hyderabad','Pune','Chennai','Noida','Bengaluru']):
            add('facilities',city+' Works',city,2400)
            add('production_lines','SMT '+str(i+1),i+1,1200,None,25,None,'Active')
        for i,name in enumerate(['Orion inverter','Atlas controller','Vector sensor','Nova charger','Lumen driver','Pulse gateway','Cobalt module','Prism display','Aero terminal','Terra relay','Ion battery pack','Metro console','Zenith hub','Vega PCB','Axon transducer']):
            j=i+1
            done=i%6==5
            add('projects',name,i%2+1,i%5+1,4,day(-200),day(-3 if done or i%6==3 else 45),day(-5) if done else None,'High' if i%3==0 else 'Normal',100 if done else 42+i*3,'Production','Electronics assembly and validation',['On Track','On Track','At Risk','Delayed','On Track','Completed'][i%6])
            add('project_members',j,4,'Program lead')
            add('milestones',j,'Pilot build','Engineering',day(-170),day(-171),None,'Yes',None,'Completed')
            add('milestones',j,'Release','Quality',day(-3 if done or i%6==3 else 14+i),day(-5) if done else None,2*i+1,'Yes','Material hold' if i%6==3 else None,'Completed' if done else 'Delayed' if i%6==3 else 'In Progress')
            add('stage_gates',j,'Qualification','Electrical acceptance','Rev B','AOI and thermal test','Engineering','Approved')
            add('knowledge_articles',j,'Line clearance','Procedure','Verify lot identity, inspect the fixture and record first-piece approval.')
            add('documents',j,'Assembly specification','Technical Specifications',None,'Engineering','Approved')
            stored=f'sample{j}.txt'
            (FILES/stored).write_text(name+' / Rev 1\nVerify component polarity before final inspection.',encoding='utf8')
            add('document_versions',j,j,1,'assembly.txt',stored,'Engineering')
            add('document_approvals',j,j,1,'Approved','Quality','Pilot release')
            add('comments',j,'Pilot build','@engineering Please confirm first article sign-off.',j,'Projects')
            add('certifications',j,'Quality system','ISO-'+str(j),'ISO','Sample registrar',day(-320),day(12+i*4),None,'Current')
            add('audits',j,'Line readiness','Quality',day(i),'Check records and calibration',None,None,None,None,'Scheduled')
            for k in range(2):
                add('inventory_items',j,['MOSFET','Connector'][k],f'AX-{j}-{k}',30 if i%3==0 and not k else 250+i*5,15,20,600,12+k,'WH-'+str(i%5+1),'B'+str(k),'No',None,None,None,'Active')
            add('forecasts',j,2*i+1,day(30),180,160,None)
            add('spare_parts',j,'Harness','SP-'+str(j),23,name,340)
        for i in range(25):
            j=i%15+1
            add('work_orders',j,f'WO-{1001+i}',i%5+1,6,'Assembly',4200,12,None,'Completed' if (j-1)%6==5 else 'Running')
        for i in range(10):
            add('suppliers',['Meridian','Delta','Nilo','Keystone','Halo','Core','Axis','Lotus','Star','Summit'][i],'sales@example.com',6+i,97-i,'Active')
        for i in range(100):
            wo=i%25+1
            j=(wo-1)%15+1
            dt=day(i-99-(8 if (j-1)%6==5 else 0))
            add('production_records',j,wo,dt,['Morning','Evening','Night'][i%3],1000,900+i*17%149,8+i%32,4+i%5,0 if (j-1)%6==5 else 40)
            if i<50:
                add('inspections',j,wo,dt,'AOI',100,100-i%4,i%4,None)
            if i<20:
                add('defects',j,wo,['Solder bridge','Alignment','Open circuit','Solder bridge','Scratch'][i%5],'SMT','Major','Inspector',dt,'Visual nonconformity','No','Open')
                add('purchase_orders',j,'PO-'+str(400+i),i%10+1,day(7+i),['Ordered','Pending','Approved','Draft'][i%4])
                add('purchase_order_items',j,i+1,j*2-1,50,12,0,None)
                add('shipments',j,'SH-'+str(200+i),'WO-'+str(1001+wo-1),'Demo Express','IN'+str(20001+i),day(-16),day(-5 if i%3!=1 else 5),day(-7 if i%6==0 else -4) if i%3==0 else None,None,'Route hold' if i%3==2 else None,['Delivered','In Transit','Delayed'][i%3])
            if i<10:
                add('ncr_records',j,j,'Lot '+str(j),'Quarantine lot','Inspector',None,'Contained')
                add('rma_requests',j,'Board '+str(j),'Power','Intermittent reset','Technician','RT'+str(j),None,'Approved')
                db.execute('update rma_requests set created_at=? where id=?',(day(-i*14),j))
                add('repair_cases',j,j,'Technician','Replace capacitor',450,'Pending',None,None,None,'Quoted')
                add('warranties',j,'Board '+str(j),'SN'+str(j),day(-170),day(190))
                add('warranty_claims',j,j,'Power fault',day(-i*14),None,'Pending')
            if i<8:
                add('capa_records',j,j,'Fixture wear','Repeated alignment loss',None,'Replace jig','Review tooling','Quality',day(i+1),None,'Open')
        add('notifications',1,'inventory_items',1,'Low stock · MOSFET','Unread')
        assert not db.execute('pragma foreign_key_check').fetchall()
        print('Demo ready',DB)
if __name__=='__main__':
    seed()
