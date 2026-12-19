import os,secrets,logging,time
from dotenv import load_dotenv
load_dotenv()
import jwt
from fastapi import FastAPI,Depends,HTTPException,UploadFile,Query,Response
from fastapi.responses import JSONResponse,FileResponse
from fastapi.security import HTTPBearer
from sqlalchemy.exc import IntegrityError,SQLAlchemyError
from pydantic import ValidationError
from .models import Session,M
from .rules import alert
from .catalog import CAT,ROLES,allowed
from .validation import Login,Password,Quote,Review
from .database import FILES,verify,hash_password
from .services import get,visible,check,save,track,row,require,now
from .files import upload,review,versions,bundle

logging.basicConfig(level=logging.INFO)
log=logging.getLogger('factoryiq')
app=FastAPI(title='Nexgile · FactoryIQ',version='1.0')
secret=os.getenv('JWT_SECRET') or secrets.token_hex(48)
bearer=HTTPBearer(auto_error=False)

def session():
    with Session() as db:
        yield db

def auth(token=Depends(bearer),db=Depends(session)):
    try:
        if token:
            claims=jwt.decode(token.credentials,secret,algorithms=['HS256'])
            u=db.get(M['users'],int(claims['sub']))
            if u and u.status=='Active' and u.epoch==claims['epoch']:
                return u
    except jwt.InvalidTokenError:
        pass
    raise HTTPException(401,'Sign in again')

@app.exception_handler(ValueError)
async def invalid(request,exc):
    msg=exc.errors()[0] if isinstance(exc,ValidationError) else None
    return JSONResponse({'detail':str(msg['loc'][0])+': '+msg['msg'] if msg else str(exc)},422)
@app.exception_handler(PermissionError)
async def denied(request,exc):
    return JSONResponse({'detail':str(exc)},403)
@app.exception_handler(LookupError)
async def missing(request,exc):
    return JSONResponse({'detail':str(exc)},404)
@app.exception_handler(SQLAlchemyError)
async def conflict(request,exc):
    log.warning('Database error %s',type(exc).__name__)
    return JSONResponse({'detail':'Duplicate or linked record' if isinstance(exc,IntegrityError) else 'Database unavailable'},409 if isinstance(exc,IntegrityError) else 503)

@app.post('/api/auth/login')
def login(data:Login,db=Depends(session)):
    u=db.query(M['users']).filter_by(email=data.email.lower().strip(),status='Active').first()
    if not u or not verify(data.password,u.password_hash):
        raise HTTPException(401,'Invalid email or password')
    # Refresh date-sensitive reminders once per login, without duplicating alerts.
    for kind in ('certifications','milestones','capa_records','shipments','inventory_items','production_records','inspections','work_orders'):
        if allowed(kind,u.role-1):
            known={(x.record,x.message) for x in db.query(M['notifications']).filter_by(recipient=u.id,resource=kind)}
            for obj in visible(db,u,kind):
                msg=alert(kind,row(obj))
                if msg and (obj.id,msg) not in known:
                    db.add(M['notifications'](recipient=u.id,resource=kind,record=obj.id,message=msg,status='Unread'))
    db.commit()
    log.info('Signed in user %s',u.id)
    return {'token':jwt.encode(dict(sub=str(u.id),epoch=u.epoch,exp=int(time.time())+60*int(os.getenv('TOKEN_MINUTES','120'))),secret,algorithm='HS256')}

@app.get('/api/auth/me')
def me(u=Depends(auth)):
    role=u.role-1
    return dict(user=row(u),role=ROLES[role],catalog={k:dict(**v,rights=[a for a in ['create','edit','delete'] if allowed(k,role,a)]) for k,v in CAT.items() if allowed(k,role)})

@app.post('/api/auth/logout')
def logout(u=Depends(auth),db=Depends(session)):
    u.epoch+=1
    db.commit()
    return {'ok':True}

@app.put('/api/auth/password')
def password(data:Password,u=Depends(auth),db=Depends(session)):
    require(verify(data.current,u.password_hash),'Current password is incorrect')
    u.password_hash=hash_password(data.new)
    u.updated_at=now()
    u.epoch+=1
    db.commit()
    return {'ok':True}

@app.get('/api/analytics/executive')
def summary(u=Depends(auth),db=Depends(session)):
    return {k:[row(o) for o in visible(db,u,k).order_by(M[k].id.desc())] for k in CAT if allowed(k,u.role-1) and k not in ('audit_logs','document_versions','document_approvals')}

@app.get('/api/history/{kind}/{i}')
def history(kind:str,i:int,u=Depends(auth),db=Depends(session)):
    get(db,u,kind,i)
    if u.role==2:
        raise PermissionError('Internal history')
    return [row(x) for x in db.query(M['audit_logs']).filter_by(resource=kind,record=i).order_by(M['audit_logs'].id.desc())]

@app.post('/api/documents/{i}/upload')
def put_file(i:int,file:UploadFile,u=Depends(auth),db=Depends(session)):
    result=upload(db,u,i,file.filename or '',file.file.read(8388609))
    db.commit()
    return result

@app.post('/api/documents/{i}/review')
def approve(i:int,data:Review,u=Depends(auth),db=Depends(session)):
    result=review(db,u,i,data)
    db.commit()
    return result

@app.get('/api/documents/{i}/download')
def download(i:int,revision:int|None=None,u=Depends(auth),db=Depends(session)):
    doc=get(db,u,'documents',i)
    query=versions(db,doc)
    if revision is not None and u.role!=2:
        query=query.filter_by(revision=revision)
    v=query.first()
    if not v or not (FILES/v.stored).is_file():
        raise HTTPException(404,'No file available')
    return FileResponse(FILES/v.stored,filename=v.filename,headers={'X-Content-Type-Options':'nosniff'})

@app.get('/api/bundle/{project}')
def pack(project:int,u=Depends(auth),db=Depends(session)):
    return Response(bundle(db,u,project),media_type='application/zip')

@app.put('/api/repairs/{i}/quote')
def quote(i:int,data:Quote,u=Depends(auth),db=Depends(session)):
    obj=get(db,u,'repair_cases',i)
    require(u.role==2 and obj.status=='Quoted' and obj.approval=='Pending','No quote awaiting your approval')
    obj.approval=data.approval
    track(db,u,'repair_cases',obj,'Customer decision')
    db.commit()
    return row(obj)

@app.put('/api/notifications/{i}/read')
def read(i:int,u=Depends(auth),db=Depends(session)):
    obj=get(db,u,'notifications',i)
    obj.status='Read'
    obj.updated_at=now()
    db.commit()
    return row(obj)

@app.post('/api/rma/{i}/evidence')
def evidence(i:int,file:UploadFile,u=Depends(auth),db=Depends(session)):
    from .files import accept
    obj=get(db,u,'rma_requests',i)
    require(u.role in (1,2,11,12),'Service or customer access required')
    content=file.file.read(8388609)
    name=accept(file.filename or '',content)
    from pathlib import Path
    path=FILES/('rma-'+str(i)+'-'+secrets.token_hex(16)+Path(name).suffix)
    path.write_bytes(content)
    obj.description+=' [Evidence: '+path.name+']'
    require(len(obj.description)<=8000,'Description too long')
    track(db,u,'rma_requests',obj,'Evidence added')
    db.commit()
    return row(obj)

@app.get('/api/rma/{i}/evidence/{name}')
def evidence_file(i:int,name:str,u=Depends(auth),db=Depends(session)):
    import re
    obj=get(db,u,'rma_requests',i)
    require(re.fullmatch('rma-'+str(i)+'-[0-9a-f]{32}[.](png|jpg|jpeg|pdf|txt|csv)',name) and '[Evidence: '+name+']' in obj.description,'Invalid evidence name')
    if not (FILES/name).is_file():
        raise HTTPException(404,'Evidence missing')
    return FileResponse(FILES/name,filename=name)

@app.post('/api/import/forecasts')
def import_forecasts(file:UploadFile,u=Depends(auth),db=Depends(session)):
    import csv,io
    check('forecasts',u,'create')
    content=file.file.read(1048577)
    require(len(content)<=1048576,'CSV exceeds 1 MB')
    rows=list(csv.DictReader(io.StringIO(content.decode('utf-8-sig'))))
    require(0<len(rows)<=500,'Use 1 to 500 forecast rows')
    for item in rows:
        save(db,u,'forecasts',{k:v or None for k,v in item.items()})
    db.commit()
    return {'created':len(rows)}

@app.get('/api/{kind}')
def listing(kind:str,q:str='',project:int|None=None,status:str='',sort:str='id',desc:bool=True,
            page:int=Query(1,ge=1),limit:int=Query(25,ge=1,le=500),u=Depends(auth),db=Depends(session)):
    query=visible(db,u,kind)
    require(sort in ['id','created_at','updated_at',*CAT[kind]['fields']],'Unknown sort field')
    if project and 'project' in CAT[kind]['fields']:
        query=query.filter_by(project=project)
    if status and 'status' in CAT[kind]['fields']:
        query=query.filter_by(status=status)
    col=getattr(M[kind],sort)
    items=[row(o) for o in query.order_by(col.desc() if desc else col)]
    if q:
        items=[x for x in items if q.lower() in str(list(x.values())).lower()]
    return dict(total=len(items),items=items[(page-1)*limit:page*limit])

@app.get('/api/{kind}/{i}')
def detail(kind:str,i:int,u=Depends(auth),db=Depends(session)):
    return row(get(db,u,kind,i))

@app.post('/api/{kind}',status_code=201)
def create(kind:str,data:dict,u=Depends(auth),db=Depends(session)):
    result=save(db,u,kind,data)
    db.commit()
    return result

@app.put('/api/{kind}/{i}')
def update(kind:str,i:int,data:dict,u=Depends(auth),db=Depends(session)):
    result=save(db,u,kind,data,i)
    db.commit()
    return result

@app.delete('/api/{kind}/{i}')
def delete(kind:str,i:int,u=Depends(auth),db=Depends(session)):
    check(kind,u,'delete')
    obj=get(db,u,kind,i)
    if kind=='spare_part_orders':
        require(obj.status in ('Pending','Cancelled'),'Cannot remove dispatched orders')
    if kind=='capa_records':
        require(obj.ncr_ref.status!='Closed','Reopen NCR first')
    track(db,u,kind,obj,'Deleted')
    db.query(M['notifications']).filter_by(resource=kind,record=i).delete()
    db.delete(obj)
    db.commit()
    return {'deleted':i}

# Serve React assets only. Database, source code and uploaded files stay private.
from .web import attach_frontend
attach_frontend(app)
