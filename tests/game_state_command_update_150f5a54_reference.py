"""Original/semantic public effects and a bounded nontrapping guest FP model."""
from pathlib import Path
from tools.experiments import game_state_command_update_150f5a54_packet as target_packet
from dataclasses import dataclass,replace
from fractions import Fraction
import hashlib,json,math,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests import game_paired_actor_initializer_151951e0_guest as fp
from tools.tests.game_interpolated_particle_emitter_150d1204_guest import arithmetic
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.experiments.game_paired_ground_constructor_match import payload
ENTRY,NODE,ACTOR,SOURCE,CONTAINER,COMMANDS=0x150f5a54,0x30000,0x50000,0x70000,0x72000,0x80000
U=lambda n:n&0xffffffff
@dataclass(frozen=True)
class Case:
 state:int=0;kind:int=5;value:int=bits(75.);present:bool=True;first:int=3;alias:int=0;phase:int=0;seed:int=0;fcsr:int=0
def addresses(c):
 node=ACTOR if c.alias==1 else NODE
 source=node if c.alias==2 else ACTOR if c.alias==3 else node+0x30 if c.alias==4 else SOURCE
 commands=node+0x38 if c.alias==5 else source if c.alias==6 else COMMANDS
 container=node if c.alias==7 else CONTAINER
 return node,ACTOR,source,container,commands
def fixture(c):
 m={STACK+c.phase+i:(i*17+c.seed*13+165)&255 for i in range(-1024,2048)}
 node,actor,source,container,commands=addresses(c)
 for p,n in ((NODE,1024),(ACTOR,1024),(SOURCE,1024),(CONTAINER,16),(COMMANDS,320)):
  m.update({p+i:(i*29+c.seed*11+90)&255 for i in range(n)})
 put(m,node+0x24,container);put(m,container,commands);put(m,actor+0x2d0,source if c.present else 0)
 put(m,actor+0x84,c.kind,2);put(m,source+8,c.value);put(m,node+0x38,c.state)
 for i in range(32):
  put(m,commands+8*i,((0,0x7f,0x80,0xf1,0xf3,0xff)[i%6]<<24)|0x00123400|i);put(m,commands+8*i+4,0xabcd0000|i)
 for i in(c.first,30):put(m,commands+8*i,0xf2123400|i)
 # A defined finite incoming private value lets guest-only invalid states be
 # compared without claiming that native C defines an uninitialized factor.
 put(m,STACK+c.phase-20,bits(.25))
 return m
def public(m):return{p:v for p,v in m.items()if not STACK-1024<=p<STACK+2048}
def divide(a,b,rm):
 x,y=floating(a),floating(b);assert y==15.
 if not math.isfinite(x):return bits(x/y),0
 if x==0:return(a^b)&0x80000000,0
 exact=Fraction(x)/Fraction(y);z=bits(float(exact));v=Fraction(floating(z))
 if v!=exact:
  if rm==1:z=fp.next_down(z)if exact>0 and v>exact else fp.next_up(z)if exact<0 and v<exact else z
  elif rm==2 and v<exact:z=fp.next_up(z)
  elif rm==3 and v>exact:z=fp.next_down(z)
 return z,0x1004 if Fraction(floating(z))!=exact else 0
def calc(a,b,fn,rm):return divide(a,b,rm)if fn==3 else arithmetic(a,b,fn,rm)
def convert(v):
 x=floating(v);valid=math.isfinite(x)and -2147483648<=math.trunc(x)<2147483648
 return(U(math.trunc(x)),0x1004 if math.trunc(x)!=x else 0)if valid else(0x80000000,0x10040)
def less(a,b):
 x,y=floating(a),floating(b);return x<y,0x10040 if math.isnan(x)or math.isnan(y)else 0
def reference(initial,c):
 m=dict(initial);node,actor,_,_,_=addresses(c);trace=[];fcsr=c.fcsr
 def get(p,n=4):
  v=read(m,p,n);trace.append(('R',p,n,v));return v
 def store(p,v,n=4):
  put(m,p,v,n);trace.append(('W',p,n,v&((1<<(8*n))-1)))
 def operation(a,b,fn):
  nonlocal fcsr
  v,flags=calc(a,b,fn,fcsr&3);fcsr=(fcsr&~0x3f000)|flags;return v
 def compare(a,b):
  nonlocal fcsr
  pred,flags=less(a,b);fcsr=(fcsr&~(0x3f000|0x800000))|flags|(0x800000 if pred else 0);return pred
 source=get(actor+0x2d0)
 if not source:return public(m),[],fcsr,trace
 state=get(node+0x38);commands=get(get(node+0x24));fixed=False;factor=read(m,STACK+c.phase-20)
 kind=None
 if state==0:
  kind=get(actor+0x84,2)
  if kind==5:store(node+0x38,1);factor=bits(1.);kind=None
  else:fixed=True
 elif state==1:factor=bits(1.)
 elif state==2:factor=0
 if kind is None:kind=get(actor+0x84,2)
 if kind==5:
  value=get(source+8)
  if compare(value,bits(69.)):factor=bits(1.)
  elif compare(bits(84.),value):factor=0;store(node+0x38,2)
  else:factor=operation(bits(1.),operation(operation(value,bits(69.),1),bits(15.),3),1)
 index=0
 while get(commands+index*8,1)!=0xf2:index+=1
 if fixed:coordinate=2
 else:
  coordinate,flags=convert(operation(operation(bits(58.),factor,2),bits(44.),0));fcsr=(fcsr&~0x3f000)|flags
 store(commands+index*8,0xf2002000|(coordinate&0xfff))
 return public(m),[],fcsr,trace
class Oracle(FactoryOracle):
 def __init__(self,ws,c,memory=None,entry=ENTRY,connected=None,args=None):
  self.c=c;node,actor,_,_,_=addresses(c)
  super().__init__(ws,fixture(c)if memory is None else memory,c,entry=entry,arguments=(node,actor)if args is None else args,connected=connected)
  self.initial=dict(self.memory);self.before_f=self.f[:];self.fcsr=c.fcsr;self.condition=bool(c.fcsr&0x800000)
 def execute(self,w):
  op,fmt,rt,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
  if op==17 and fmt==16 and fn in(0,1,2,3):
   self.f[fd],flags=calc(self.f[fs],self.f[rt],fn,self.fcsr&3);self.fcsr=(self.fcsr&~0x3f000)|flags
  elif op==17 and fmt==16 and fn==60:
   self.condition,flags=less(self.f[fs],self.f[rt]);self.fcsr=(self.fcsr&~(0x3f000|0x800000))|flags|(0x800000 if self.condition else 0)
  elif op==17 and fmt==16 and fn==13:
   self.f[fd],flags=convert(self.f[fs]);self.fcsr=(self.fcsr&~0x3f000)|flags
  else:return super().execute(w)
  self.r[0]=0
 def record_call(self,t):raise AssertionError(('Unexpected leaf call',hex(t)))
def cases():
 rows=[];values=[bits(v)for v in(-100.,0.,68.,69.,69.25,75.,83.75,84.,85.,100.)]
 values += [bits(v)+delta for v in(69.,84.)for delta in(-1,1)]
 # Nearby representable inputs around each interior integer-output threshold.
 values += [bits(69.+(102-coordinate)*15./58.)+delta for coordinate in range(45,102,7)for delta in(-1,0,1)]
 for i,value in enumerate(values):
  for state in(0,1,2):
   for rm in range(4):rows.append(Case(state=state,value=value,first=(i*7)%24,phase=8*(i%2),seed=i,fcsr=rm|0x24))
 rows += [Case(state=s,kind=k,first=k%17,phase=phase)for s in(0,1,2)for k in(0,4,6,0x7fff,0x8000,0xffff)for phase in(0,8)]
 rows += [Case(state=s,kind=k,alias=a,seed=a,first=0)for a in range(1,8)for s in(0,1,2)for k in(0,5)]
 rows += [Case(state=s,value=v,kind=5,fcsr=rm)for s in(0,1,2,3,0xffffffff)for v in(0x7f800000,0xff800000,0x7fc12345,0xffc12345)for rm in range(4)]
 rows += [Case(state=s,kind=k)for s in(3,0x7fffffff,0x80000000,0xffffffff)for k in(0,5)]
 rows += [Case(present=False,alias=a)for a in range(5)]
 return rows
