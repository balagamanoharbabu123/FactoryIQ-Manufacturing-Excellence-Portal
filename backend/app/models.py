"""Map one ORM class per table and expose each foreign key as <field>_ref."""
from sqlalchemy import create_engine,event,MetaData
from sqlalchemy.orm import registry,relationship,sessionmaker
from .database import initialize,DB
from .catalog import CAT
initialize()
engine=create_engine('sqlite:///'+DB.as_posix(),connect_args={'check_same_thread':False,'timeout':15})

@event.listens_for(engine,'connect')
def configure(conn,_):
    conn.execute('pragma foreign_keys=on')
    conn.isolation_level=None

@event.listens_for(engine,'begin')
def begin(conn):
    conn.exec_driver_sql('BEGIN IMMEDIATE')

metadata=MetaData()
metadata.reflect(bind=engine)
mapper=registry()
M={k:type(k.title().replace('_',''),(),{}) for k in CAT}
for key,cls in M.items():
    table=metadata.tables[key]
    # SQLite reflection can report INTEGER PRIMARY KEY as nullable.
    # Generated row IDs are non-null, including in ORM batch inserts.
    table.c.id.nullable = False
    props={}
    for fk in table.foreign_keys:
        opts=dict(foreign_keys=[fk.parent])
        if fk.column.table is table:
            opts['remote_side']=[table.c.id]
        props[fk.parent.name+'_ref']=relationship(M[fk.column.table.name],**opts)
    mapper.map_imperatively(cls,table,properties=props)
Session=sessionmaker(engine,expire_on_commit=False)
