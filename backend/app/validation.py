from datetime import date
from typing import Literal
from pydantic import Field,create_model,ConfigDict,BaseModel
from .catalog import CAT

def schema(name,meta):
    fields={}
    for k,f in meta['fields'].items():
        t=f['type']
        opts={}
        if t.startswith('@'):
            typ=int
            opts=dict(ge=1)
        elif t in ('#','$','%'):
            typ=int if t=='#' else float
            opts=dict(ge=0,le=100 if t=='%' else 10**10)
        elif '|' in t:
            typ=Literal[tuple(t.split('|'))]
        elif t=='~':
            typ=date
        else:
            typ=str
            opts=dict(min_length=1,max_length=8000 if t=='memo' else 250)
        fields[k]=(typ if f['required'] else typ|None,Field(... if f['required'] else None,**opts))
    return create_model(name.title().replace('_',''),__config__=ConfigDict(extra='forbid',str_strip_whitespace=True,allow_inf_nan=False),**fields)

SCHEMAS={k:schema(k,v) for k,v in CAT.items()}

class Login(BaseModel):
    email:str=Field(max_length=250)
    password:str=Field(max_length=200)
class Password(BaseModel):
    current:str=Field(max_length=200)
    new:str=Field(min_length=10,max_length=200)
class Review(BaseModel):
    decision:Literal['Submitted','Approved','Rejected']
    comment:str=Field(min_length=1,max_length=1000)
class Quote(BaseModel):
    approval:Literal['Approved','Rejected']
