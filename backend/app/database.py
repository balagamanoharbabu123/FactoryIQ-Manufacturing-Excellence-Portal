from pathlib import Path
import sqlite3, os, secrets, hashlib, hmac
from .catalog import CAT

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/os.getenv('DATA_DIR','data')
DB=DATA/'factoryiq.sqlite3'
FILES=DATA/'uploads'

def hash_password(password,salt=None):
    salt=salt or secrets.token_hex(16)
    return salt+':'+hashlib.pbkdf2_hmac('sha256',password.encode(),salt.encode(),600000).hex()

def verify(password,stored):
    return hmac.compare_digest(hash_password(password,stored.split(':')[0]),stored)

def initialize():
    FILES.mkdir(parents=True,exist_ok=True)
    with sqlite3.connect(DB) as db:
        db.execute('PRAGMA foreign_keys=ON')
        version=db.execute('PRAGMA user_version').fetchone()[0]
        if version==1:
            return
        if version:
            raise RuntimeError('Unexpected schema version. Check the database backup.')
        db.execute('BEGIN')
        for name, meta in CAT.items():
            cols=['id INTEGER PRIMARY KEY AUTOINCREMENT','created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP','updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP']
            for key,field in meta['fields'].items():
                t=field['type']
                sql='INTEGER REFERENCES '+t[1:]+'(id)' if t.startswith('@') else {'#':'INTEGER','$':'REAL','%':'REAL'}.get(t,'TEXT')
                if field['required']:
                    sql+=' NOT NULL'
                if t in ('#','$','%'):
                    sql+=f' CHECK ("{key}" >= 0)'
                cols.append('"'+key+'" '+sql)
            if name=='users':
                cols.extend(['password_hash TEXT NOT NULL','epoch INTEGER NOT NULL DEFAULT 0','UNIQUE(email)'])
            if name=='document_versions':
                cols.append('UNIQUE(document,revision)')
            if name=='project_members':
                cols.append('UNIQUE(project,member)')
            db.execute('CREATE TABLE '+name+' ('+', '.join(cols)+')')
            for k,f in meta['fields'].items():
                if f['type'].startswith('@') or k in ('status','date','name'):
                    db.execute(f'CREATE INDEX ix_{name}_{k} ON {name}("{k}")')
        db.execute('PRAGMA user_version=1')
    db.close()
