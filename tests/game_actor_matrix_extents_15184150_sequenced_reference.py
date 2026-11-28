"""Finite typed fixtures and an independent binary32 reference for matrix extents."""
from dataclasses import dataclass,replace
import itertools,struct
U=lambda n:n&0xffffffff
def bits(x):return struct.unpack('>I',struct.pack('>f',x))[0]
def floating(n):return struct.unpack('>f',struct.pack('>I',U(n)))[0]
def signed(n):return(U(n)^0x80000000)-0x80000000
ACTOR_CELLS=5;TOTAL=56
ALIASES=((53,54,55),(53,53,53),(53,53,54),(0,1,2),(3,4,55),(4,54,3),(5,6,7),(29,30,31),(3,3,4),(8,9,10),(53,4,55),(1,53,54))
POSITIONS=((0.,0.,0.),(1.25,-2.5,3.75),(-17.,32.,-64.),(-0.,0.,-0.),(1.e10,-1.e10,2.e10),(.125,-.25,.5),(32.,-64.,128.))
DELTAS=((0.,0.,0.),(.25,-1.5,2.75),(-3.,0.,5.),(-0.,0.,-0.),(-2.e9,3.e9,-4.e9),(1.e-38,-1.e-38,1.e-38),(-17.25,31.5,-8.125))
SCALES=(0.,-0.,.5,-2.,1.e10,1.e-38,3.25)
DIMENSIONS=((-32768,32767,-32768),(32767,-32768,32767),(-1,0,1),(0,1,-1),(1,-1,0),(100,-100,100),(7,-9,13))
MUTATION=tuple(map(bits,(-8.,16.,-32.,-.5,1.5)))
@dataclass(frozen=True)
class Case:
 actor:int=1
 model:int=59
 has:int=1
 gate:int=0
 count:int=2
 alias:int=0
 mutation:int=0
 pattern:int=1
 phase:int=0
 realm:int=0

def dimensions(c):return tuple(v for j in range(3)for v in DIMENSIONS[(c.pattern+j)%7])
def initial(c):
 actor=POSITIONS[c.pattern];out=list(map(bits,(*actor,SCALES[c.pattern],SCALES[(c.pattern+2)%7])))
 for bank,row,axis in itertools.product(range(2),range(8),range(3)):out.append(bits(actor[axis]+DELTAS[c.pattern][axis]*(row+1)*(bank+1)))
 out.extend(map(bits,(11.25,-17.5,23.75)));assert len(out)==TOTAL;return out

def expected(c):
 cells=initial(c);ps=ALIASES[c.alias];model=c.model;gate=c.gate;bank=0 if c.has else-1;calls=0
 # Initial stores happen in right-to-left assignment order, before the gate.
 for p in reversed(ps):cells[p]=bits(0.)
 if c.has and not c.gate:
  calls=1
  if c.mutation:cells[:5]=MUTATION;model=(model+1)%187;gate=7;bank=1
  for row in range(max(c.count,0)):
   assert row<8
   delta=[bits(floating(cells[5+bank*24+row*3+i])-floating(cells[i]))for i in range(3)]
   for p,value in zip(ps,delta):
    if floating(value)<0.:value^=0x80000000
    if floating(cells[p])<floating(value):cells[p]=value
  if any(floating(cells[p])==0. for p in ps):
   desc=2 if c.mutation else model%2;d=dimensions(c);width=d[desc*3];height=d[desc*3+1]+d[desc*3+2]
   value=bits(floating(cells[3])*float(width));cells[ps[2]]=value;cells[ps[0]]=value
   cells[ps[1]]=bits(floating(cells[4])*float(height))
 return dict(cells=cells,model=model,gate=gate,bank=bank,calls=calls)

def corpus():
 rows=[]
 for i,(count,pattern,alias,mutation,gate_has)in enumerate(itertools.product((-4,0,1,2,8),range(7),range(12),(0,1),((0,1),(0,0),(1,1),(255,1)))):
  gate,has=gate_has;rows.append(Case((0,1,25)[i%3],(0,59,117,186)[i%4],has,gate,count,alias,mutation,pattern))
 for model,count,mutation,gate in itertools.product(range(187),(0,1,3,8),(0,1),(0,1)):rows.append(Case((0,1,25)[model%3],model,1,gate,count,model%12,mutation,model%7))
 return rows