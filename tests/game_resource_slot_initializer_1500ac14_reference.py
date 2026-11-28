"""Independent typed fixtures and mathematical resource-slot reference."""
from dataclasses import dataclass
import copy,itertools
def U(v):return v&0xffffffff
def H(v):return v&65535
@dataclass(frozen=True)
class Case:
 seed:int=0
 pattern:int=0
 mutation:int=0
 zero_divisor:bool=False
 phase:int=0
 realm:int=0

def descriptor(c,index):
 span=0 if U(index+c.seed)%5==0 else H((index*23+c.seed*3)^0xa55a)
 return span,1+U(index*7+c.seed)%255
def preset(c,i):
 if c.pattern==0:return 255
 if c.pattern==1:return 59
 if c.pattern==2:return i
 if c.pattern==3:return(255,65535,32768,0,1,59,254,256)[i%8]
 if c.pattern==4:return H(c.seed*131+i*7727+0x8001)
 if c.pattern==5:return 65535
 if c.pattern==6:return(0,59,255,17,32768)[i%5]
 return 1+i
def enable(c,i):
 if c.pattern in(0,1,5,7):return 0 if c.pattern!=5 else 0x8000
 return(0,1,0x8000,65535)[U(i+c.seed)%4]
def fixture(c):
 slots=[]
 for i in range(15):
  slots.append([U(0xc1000000^c.seed^i*0x202),U(0xd2000000^c.seed^i*0x505),0x11000000|U(c.seed+i*4)&0x00fffffc,(c.seed+(i*16+12)*13+0x5a)&255,[(c.seed+(i*16+j)*13+0x5a)&255 for j in(13,14,15)]])
 return dict(slots=slots,presets=[[preset(c,i),H(c.seed+i*0x4444+0x1379)]for i in range(15)],enables=[enable(c,i)for i in range(15)],output=[[H(c.seed^0x5511^i*0x1234),H(c.seed^0x66aa^i*0x2233)]for i in range(15)],descriptors={})
def sizes(c,n):return(0,1,15,16,17,0x0fffffff,0xfffffff0,0xfffffff1,0xffffffff)[U(c.seed+n)%9]
def returned(c,n):return U(0x12340000^U(c.seed*65537)^n*0x10101)
def effect(state,c,index,identity,n):
 if c.mutation&1:
  span=0 if U(c.seed+n)%4==0 else H(0x8000+c.seed+n*771)
  divisor=1+U(c.seed^(n*31337))%255
  state['descriptors'][identity]=(span,divisor)
 if c.zero_divisor and n==0:
  span=state['descriptors'].get(identity,descriptor(c,identity))[0]
  state['descriptors'][identity]=(span,0)
 if c.mutation&2:
  nxt=(index+1)%15
  state['presets'][index][0]^=0x8000
  state['presets'][nxt][0]=(255,59,0,65535,32768)[U(c.seed+n)%5]
  state['enables'][nxt]=(0,1,0x8000,65535)[U(c.seed+n+1)%4]
 if c.mutation&4:
  nxt=(index+1)%15;slot=state['slots'][index];future=state['slots'][nxt]
  slot[2]=0x34000000|U(c.seed+n*64)&0x00fffffc
  slot[3]=(c.seed+n+0xe0)&255;slot[4][n%3]^=0x5a
  future[0]=U(0x56780000^c.seed^n);future[2]=0x45000000|U(c.seed+n*128)&0x00fffffc
  future[3]=(c.seed+n+0xb0)&255;future[4][(n+1)%3]^=0xa5
  state['output'][nxt][0]^=0x3300;state['output'][nxt][1]=H(c.seed+n*31)
 return sizes(c,n),returned(c,n)
def reference(c,zero_quotient=None):
 state=fixture(c);calls=[];trapped=False
 for i in range(15):
  identity=state['presets'][i][0]
  state['slots'][i][:4]=[0,0,0,0]
  if identity==255 or not(state['enables'][i]or identity==59):continue
  n=len(calls);amount,address=effect(state,c,i,identity,n)
  span,divisor=state['descriptors'].get(identity,descriptor(c,identity))
  calls.append(dict(index=i,identity=identity,size=amount,address=address,span=span,divisor=divisor))
  state['slots'][i][0]=address;state['slots'][i][1]=U(amount+15)&~15
  numerator=span
  if not amount or not span:numerator=0;state['slots'][i][0]=0
  if divisor:quotient=numerator//divisor
  else:
   assert zero_quotient is not None,'Zero-divisor machine choice must be explicit'
   quotient=U(zero_quotient)
  state['output'][i]=[H((divisor<<5)-1),H(U(quotient<<6)//5-1)]
  if not divisor:trapped=True;break
 return state,calls,trapped
def corpus():
 return[Case(seed,pattern,mutation)for seed,pattern,mutation in itertools.product((0,1,17,0x8000,0xffff,0x7fff0001),range(8),range(8))]
