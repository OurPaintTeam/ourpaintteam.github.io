"""Generate native .ourp demonstration sketches. All lengths are in millimetres."""
import math, struct, sys
from pathlib import Path
from itertools import pairwise
E,C=[],[]
def entity(t,**g):
    i=len(E)+1;E.append({'id':i,'construction':False,'geometry':{'type':t,**g}});return i
def line(a,b):return entity('line',start=a,end=b)
def arc(c,a,b):return entity('arc',center=c,start=a,end=b)
def ref(i,t='whole'):return {'entity':i,'sub':t,'index':0}
def add(t,rs,value=None,**extra):
    k={'id':len(C)+1,'type':t,'refs':rs,**extra}
    if value is not None:k['value']=float(value)
    C.append(k)
def join(a,b):add('coincident',[a,b])
def fix(a,p):add('fix',[a],**{'fixed-position':p})
def hd(a,b,v):add('horizontal-distance',[a,b],v)
def vd(a,b,v):add('vertical-distance',[a,b],v)
def equal(a,b):add('equal',[ref(a),ref(b)])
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
def save(name,filename):
    d={'format':'ourpaint-document','version':1,'name':name,'entities':E,'constraints':C,'last-entity-id':len(E),'last-constraint-id':len(C)}
    (Path(sys.argv[1])/filename).write_bytes(cbor(d))
    print(filename,len(E),'curves;',len(C),'constraints')
    E.clear();C.clear()

# Pololu drawing 0J785: front elevation.
v=[(-20.65,0),(20.65,0),(20.65,47),(16.65,51),(-16.65,51),(-20.65,47),(-20.65,0)]
outline=list(line(a,b) for a,b in pairwise(v))
for i,j in zip(outline,outline[1:]+outline[:1]):join(ref(i,'end'),ref(j,'start'))
base,right,bevel_r,top,bevel_l,left=outline
fix(ref(base,'start'),v[0])
add('horizontal',[ref(base)]);add('horizontal',[ref(top)])
add('perpendicular',[ref(base),ref(right)]);add('parallel',[ref(right),ref(left)])
add('angle',[ref(right),ref(bevel_r)],math.pi/4)
add('angle',[ref(bevel_l),ref(left)],math.pi/4)
add('length',[ref(base)],41.3)
vd(ref(base,'end'),ref(bevel_r,'end'),51)
hd(ref(bevel_r,'end'),ref(right,'end'),4)
base_seam=line((-20.65,3),(20.65,3))
join(ref(base_seam,'start'),ref(left));join(ref(base_seam,'end'),ref(right))
add('horizontal',[ref(base_seam)]);vd(ref(base,'start'),ref(base_seam,'start'),3)

def capsule(x,b,t,r):
    rgt=line((x+r,b),(x+r,t))
    top=arc((x,t),(x+r,t),(x-r,t))
    lft=line((x-r,t),(x-r,t-(t-b)))
    btm=arc((x,b),(x-r,b),(x+r,b))
    for i,j in [(rgt,top),(top,lft),(lft,btm),(btm,rgt)]:join(ref(i,'end'),ref(j,'start'))
    for i,j in [(rgt,top),(lft,top),(lft,btm),(rgt,btm)]:add('tangent',[ref(i),ref(j)],**{'tangency-branch':'positive-side'})
    equal(top,btm)
    add('vertical',[ref(rgt)])
    return top,btm,rgt
center=capsule(0,28.4,30.4,16)
bl=capsule(-15.5,12.9,14.9,1.6);br=capsule(15.5,12.9,14.9,1.6)
tl=capsule(-15.5,43.9,45.9,1.6);tr=capsule(15.5,43.9,45.9,1.6)
add('radius',[ref(center[1])],16)
add('diameter',[ref(tr[0])],3.2)
add('length',[ref(center[2])],2)
for slot in [bl,br,tl,tr]:
    equal(center[2],slot[2])
for slot in [bl,br,tl]:
    equal(slot[0],tr[0])
fix(ref(bl[0],'center'),(-15.5,14.9))
fix(ref(center[1],'center'),(0,28.4))
hd(ref(tl[0],'center'),ref(tr[0],'center'),31)
vd(ref(bl[0],'center'),ref(tl[0],'center'),31)
axis=line((0,0),(0,51))
E[-1]['construction']=True
fix(ref(axis,'start'),(0,0));fix(ref(axis,'end'),(0,51))
add('symmetric',[ref(bl[0],'center'),ref(br[0],'center'),ref(axis)])
add('symmetric',[ref(tl[0],'center'),ref(tr[0],'center'),ref(axis)])
save('Pololu 2266 — NEMA 17 bracket, front view (mm)','pololu-2266-constrained.ourp')

# Three lobe cam; uniform periodic cubic B-spline, C2 at the closing seam.
# Repeat the first 3 poles for a truly periodic basis, not a closed clamped path.
n=24; q=math.tau/n
poles=[]
for i in range(n):
    a=math.pi/2+(i-1)*q
    r=25+7*math.cos(3*(a-math.pi/2))
    poles.append((r*math.cos(a),r*math.sin(a)))
poles+=poles[:3]
entity('nurbs',degree=3,controls=poles,weights=[1.0]*len(poles),knots=[float(i-3)/n for i in range(len(poles)+4)])
entity('circle',center=(0,0),radius=6.5)
for i in range(3):
    a=math.pi/2+i*math.tau/3
    entity('circle',center=(17*math.cos(a),17*math.sin(a)),radius=3.0)
save('Three-lobe cam — periodic cubic spline','smooth-cam.ourp')
