"""Reconstruct the front projection from Pololu 2266 drawing 0J785 (mm)."""
import struct,sys
from pathlib import Path
from itertools import pairwise
E,C=[],[]
def entity(t,**g):
    i=len(E)+1;E.append({'id':i,'construction':False,'geometry':{'type':t,**g}});return i
def line(a,b):return entity('line',start=a,end=b)
def arc(c,a,b):return entity('arc',center=c,start=a,end=b)
def ref(i,t='whole'):return {'entity':i,'sub':t,'index':0}
def add(t,rs,value=None):
    k={'id':len(C)+1,'type':t,'refs':rs}
    if value is not None:k['value']=float(value)
    C.append(k)
def join(a,b):add('coincident',[a,b])
v=[(-20.65,0),(20.65,0),(20.65,47),(16.65,51),(-16.65,51),(-20.65,47),(-20.65,0)]
outline=list(line(a,b) for a,b in pairwise(v))
for i,j in zip(outline,outline[1:]+outline[:1]):join(ref(i,'end'),ref(j,'start'))
line((-20.65,3),(20.65,3))
# Vertical capsule: arc directions are counter-clockwise.
def capsule(x,b,t,r):
    rgt=line((x+r,b),(x+r,t))
    top=arc((x,t),(x+r,t),(x-r,t))
    lft=line((x-r,t),(x-r,b))
    btm=arc((x,b),(x-r,b),(x+r,b))
    for i,j in [(rgt,top),(top,lft),(lft,btm),(btm,rgt)]:join(ref(i,'end'),ref(j,'start'))
    return top,btm
center=capsule(0,28.4,30.4,16)
bl=capsule(-15.5,12.9,14.9,1.6);br=capsule(15.5,12.9,14.9,1.6)
tl=capsule(-15.5,43.9,45.9,1.6);tr=capsule(15.5,43.9,45.9,1.6)
add('length',[ref(outline[0])],41.3)
add('vertical-distance',[ref(outline[0],'end'),ref(outline[2],'end')],51)
add('radius',[ref(center[1])],16)
add('horizontal-distance',[ref(tl[0],'center'),ref(tr[0],'center')],31)
add('vertical-distance',[ref(bl[0],'center'),ref(tl[0],'center')],31)
def head(i,n):
    if n<24:return bytes([i+n])
    if n<=255:return bytes([i+24,n])
    return bytes([i+25])+struct.pack('>H',n)
def cbor(a):
    if isinstance(a,bool):return bytes([245 if a else 244])
    if isinstance(a,int) and a>=0:return head(0,a)
    if isinstance(a,(int,float)):return b'\xfb'+struct.pack('>d',a)
    if isinstance(a,str):
        s=a.encode();return head(96,len(s))+s
    if isinstance(a,(tuple,list)):return head(128,len(a))+b''.join(map(cbor,a))
    if isinstance(a,dict):return head(160,len(a))+b''.join(cbor(k)+cbor(v) for k,v in sorted(a.items()))
    raise TypeError(type(a))
d={'format':'ourpaint-document','version':1,'name':'Pololu 2266 — NEMA 17 bracket, front view (mm)','entities':E,'constraints':C,'last-entity-id':len(E),'last-constraint-id':len(C)}
Path(sys.argv[1]).write_bytes(cbor(d))
print(f'{len(E)} editable curves, {len(C)} constraints')
