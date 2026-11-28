"""Independent finite binary32 semantic fixtures; callbacks are bounded providers."""
from dataclasses import dataclass
import itertools,math,struct
U=lambda n:n&0xffffffff
def floating(v):return struct.unpack('>f',struct.pack('>I',v))[0]
def bits(v):
 try:return struct.unpack('>I',struct.pack('>f',v))[0]
 except OverflowError:return 0xff800000 if v<0 else 0x7f800000
ALIASES=((6,7,8),(6,6,6),(6,6,7),(9,7,8),(10,11,8),(0,1,2),(3,4,5),(6,9,10),(11,11,10),(3,3,9))
COORDS=tuple(tuple(map(bits,row))for row in((1.75,-2.5,3.25,.5,-.25,1.5),(-1.75,2.5,-3.25,-.5,.25,-1.5),(0.,-0.,1.,-0.,0.,-1.),(4095.75,-8191.5,16383.25,.25,-.5,.75),(1048575.75,-1048575.75,32.5,16.25,-32.5,.25),(3.5,-3.5,7.5,3.,-3.,7.),(1.25,-1.25,.5,-.75,.75,-.25)))
OUTPUTS=tuple(tuple(map(bits,row))for row in((1.25,-2.5,3.75),(0.,2.,3.),(-0.,3.,4.),(1.,0.,2.),(1.,2.,0.),(.125,-.25,.5),(65535.5,-32.25,.125),(.1,.2,.3)))
SCALES=(0x3fa66666,0,0x80000000,0x3f800000,0xbf000000,0x00800000,0x40000000)
DISTANCES=(0x80000000,0xffffffff,0,1,1999,2000,2001,0x7fffffff)
@dataclass(frozen=True)
class Case:
 actor:int=0;record:int=0;coord:int=0;distance:int=1;alias:int=0;scale:int=0;vector:int=0;mutation:int=0;phase:int=0;realm:int=0
def signed(n):return(n^0x80000000)-0x80000000
def initial(c):return list(COORDS[c.coord])+list(map(bits,(7.25,-8.5,9.75)))+[SCALES[c.scale],bits(17.25),bits(-19.5)]
def first_effect(cells,c):
 if c.mutation:
  cells[0:6]=list(map(bits,(32.,-64.,128.,-8.,16.,-32.)));cells[9:12]=list(map(bits,(1.5,3.25,-17.)))
def second_effect(cells,c):
 if c.mutation:cells[9:12]=list(map(bits,(-.5,11.25,-9.5)))
 for at,value in zip(ALIASES[c.alias],OUTPUTS[c.vector]):cells[at]=value
def expected(c):
 cells=initial(c);args=tuple(U(int(floating(bits(floating(cells[i])-floating(cells[i+3])))))for i in range(3));first_effect(cells,c)
 if signed(c.distance)>=2001:cells[10]=cells[11]=0;return cells,args,0,1
 second_effect(cells,c);scale=floating(cells[9])
 for at in ALIASES[c.alias]:cells[at]=bits(floating(cells[at])*scale)
 accepted=all(floating(cells[at])!=0. for at in ALIASES[c.alias])
 if not accepted:cells[10]=cells[11]=0
 return cells,args,U(c.distance)if accepted else 0,2
def corpus():
 rows=[]
 for d,v,s,a,m in itertools.product(DISTANCES,range(len(OUTPUTS)),range(len(SCALES)),range(len(ALIASES)),(0,1)):
  i=len(rows);rows.append(Case((0,1,25)[i%3],(i//3)%3,(i//9)%len(COORDS),d,a,s,v,m))
 for actor,record,coord,mutation in itertools.product((0,1,25),range(3),range(len(COORDS)),(0,1)):rows.append(Case(actor,record,coord,2000,coord%10,0,coord%8,mutation))
 return rows
