import io,zipfile,secrets,re
from pathlib import Path
from .database import FILES
from .services import M,get,visible,check,track,require,row

def accept(filename,content):
    require(0<len(content)<=8*1024*1024,'File must be 1 byte to 8 MB')
    ext=Path(filename).suffix.lower()
    signatures={'.pdf':b'%PDF-', '.png':b'\x89PNG\r\n\x1a\n','.jpg':b'\xff\xd8\xff','.jpeg':b'\xff\xd8\xff'}
    if ext in ('.csv','.txt'):
        require(b'\x00' not in content,'Invalid text file')
        content.decode('utf8')
    else:
        require(ext in signatures and content.startswith(signatures[ext]),'Choose a PDF, PNG, JPEG, UTF-8 CSV or TXT')
    return re.sub('[^a-zA-Z0-9_-]','_',Path(filename).stem)[:90]+ext

def versions(db,doc):
    return db.query(M['document_versions']).filter_by(document=doc.id).order_by(M['document_versions'].revision.desc())

def upload(db,u,i,name,content):
    check('documents',u,'edit')
    doc=get(db,u,'documents',i)
    clean=accept(name,content)
    stored=secrets.token_hex(24)+Path(clean).suffix
    v=M['document_versions'](project=doc.project,document=i,revision=versions(db,doc).count()+1,
         filename=clean,stored=stored,author=u.email)
    db.add(v)
    doc.status='Draft'
    doc.owner=u.email
    track(db,u,'documents',doc,'Uploaded revision '+str(v.revision))
    (FILES/stored).write_bytes(content)
    return row(doc)

def review(db,u,i,data):
    check('documents',u,'edit')
    doc=get(db,u,'documents',i)
    v=versions(db,doc).first()
    require(v,'Upload the file first')
    if data.decision=='Submitted':
        require(doc.status in ('Draft','Rejected'),'Already submitted')
    else:
        require(u.role in (1,3,4,7),'Manager approval required')
        require(doc.status=='Submitted','Submit for approval first')
    doc.status=data.decision
    db.add(M['document_approvals'](project=doc.project,document=i,revision=v.revision,
        decision=data.decision,reviewer=u.email,comment=data.comment))
    track(db,u,'documents',doc,data.decision)
    return row(doc)

def bundle(db,u,project):
    get(db,u,'projects',project)
    out=io.BytesIO()
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
        for doc in visible(db,u,'documents').filter_by(project=project,status='Approved'):
            v=versions(db,doc).first()
            if v:
                z.write(FILES/v.stored,f'{doc.id}-v{v.revision}-{v.filename}')
        require(z.namelist(),'No approved files')
    return out.getvalue()
