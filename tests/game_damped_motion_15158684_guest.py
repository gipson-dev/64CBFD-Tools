"""Independent per-operation binary32 model; full original damped-motion ISA.

Finite RNE numeric screens do not emulate all FCSR modes, exceptions or NaN
payload behavior. A selected instruction-equivalence proof remains required.
"""
from dataclasses import dataclass
import json,struct
from tools.experiments import game_damped_motion_15158684_compile as r
from tools.experiments import game_damped_motion_15158684_packet as target_packet
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.game_animation_timeline_oracle import bits,floating
ENTRY=0x15158684;OWNER=0x30000;TICK=0x800BE9E4;TIME=0x800BE9A4;INV=0x800BE9A8
data=lambda m,p,n:bytes(m[p+i]for i in range(n))
get=lambda m,p:int.from_bytes(data(m,p,4),'big')
def put(m,p,v):m.update(zip(range(p,p+4),(v&0xFFFFFFFF).to_bytes(4,'big')))
public=lambda m:{p:v for p,v in m.items()if not STACK-2048<=p<STACK+2048}
@dataclass(frozen=True)
class Case:
 seed:int=0
 tick:int=1
 time:int=0x3F000000
 inverse:int=0x40000000
 damping:int=0x3F000000
 phase:int=0
def fixture(c):
 assert OWNER+0x130<STACK-2048
 m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-2048,2048)}
 m.update({OWNER+i:(i*29+c.seed*37+91)&255 for i in range(0x130)})
 for p,v in((TICK,c.tick),(TIME,c.time),(INV,c.inverse),(OWNER+0x124,c.damping)):put(m,p,v)
 for i,off in enumerate((0x48,0x4C,0x50,0xF8,0xFC,0x100,0x108,0x10C,0x110,0x114,0x118,0x11C,0x120)):
  value=bits(((c.seed*(i+3)+17*i)%41-20)*0.125)
  if c.seed%17==0 and i%3==0:value=0x80000000
  if c.seed%19==0 and i%4==0:value=1
  put(m,OWNER+off,value)
 return m
def reference(initial,c):
 m=dict(initial)
 def f(off):return get(m,OWNER+off)
 def store(off,v):put(m,OWNER+off,v)
 def mul(a,b):return bits(floating(a)*floating(b))
 def add(a,b):return bits(floating(a)+floating(b))
 def sub(a,b):return bits(floating(a)-floating(b))
 previous=[f(off)for off in(0x108,0x10C,0x110)]
 for _ in range(get(m,TICK)):
  store(0x108,mul(f(0x108),f(0x124)))
  store(0x110,mul(f(0x110),f(0x124)))
 gravity=f(0x120);store(0x10C,add(f(0x10C),mul(gravity,get(m,TIME))))
 accelX=mul(sub(f(0x108),previous[0]),get(m,INV));accelZ=mul(sub(f(0x110),previous[2]),get(m,INV))
 for pos,old,accel in zip((0x48,0x4C,0x50),previous,(accelX,gravity,accelZ)):
  t=get(m,TIME);delta=mul(add(old,mul(mul(0x3F000000,accel),t)),t)
  store(pos,add(f(pos),delta))
 for pos,rate in((0xF8,0x114),(0xFC,0x118),(0x100,0x11C)):
  store(pos,add(f(pos),mul(f(rate),get(m,TIME))))
 return m,1
class Oracle(FactoryOracle):
 def __init__(self,words,m,c,entry=ENTRY,connected=None):
  super().__init__(words,m,c,entry=entry,s={},connected=connected,arguments=(OWNER,))
 def record_call(self,t):
  assert t==ENTRY,('Unexpected provider',hex(t))
  self.calls.append((t,(self.r[4]&0xFFFFFFFF,)))
 def hook(self,t):raise AssertionError(('Unconnected callback',hex(t)))
def truth():return struct.unpack('>167I',(r.O/'original-func_15158684.bin').read_bytes())
def load(label='selected'):
 p=(r.R/'conker/build/src/game/generated_185560.c.o')if label=='production'else (target_packet.ROOT/target_packet.MANIFEST['object']if label=='production'else r.O/(label+'-owner.o'))
 b,refs=r.payload(p,r.FN);syms={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
 return tuple(r.bound_blob(b,refs,syms))
def corpus():
 times=(0,0x80000000,bits(0.5),bits(1.),bits(2.),bits(-0.25),bits(0.125))
 damp=(0,0x80000000,bits(0.5),bits(1.),bits(-0.75),bits(1.125))
 for seed in range(512):
  yield Case(seed,seed%33,times[seed//3%len(times)],bits((seed%7-3)*0.5),damp[seed//5%len(damp)],(seed&1)*8)
def compare(c,images):
 initial=fixture(c);expected,answer=reference(initial,c);machines=[]
 for label,words in images:
  m=Oracle(words,initial,c).run()
  assert not m.calls,('Calls',label,c)
  assert m.r[2]==answer,('Return',label,c,m.r[2])
  assert public(m.memory)==public(expected),('Public',label,c,[(hex(p),v,expected.get(p))for p,v in public(m.memory).items()if v!=expected.get(p)][:8])
  assert m.f[20:]==m.saved_f,('Saved FPR',label,c)
  machines.append(m)
 return machines
def main(label='selected'):
 target_packet.prepare()
 if label=='selected'and target_packet.installed():label='production'
 images=[('original',truth()),(label,load(label))];cases=list(corpus())
 for c in cases:compare(c,images)
 controls=[]
 for name,i,mask in(('wrong-damping-field',16,4),('wrong-unrolled-velocity',44,8),('wrong-gravity',96,4),('wrong-inverse-time',105,4),('wrong-position',126,4),('wrong-return',149,1)):
  bad=list(truth());bad[i]^=mask
  try:
   for c in corpus():compare(c,[(name,bad)])
  except(AssertionError,KeyError,ValueError):controls.append(name)
  else:raise AssertionError(('Ineffective control',name))
 dispatcher=caller_screen(label,report=False)
 q=dict(function=r.FN,cases=len(cases),executions=len(cases)*2,compared_label=label,original_dispatch_cases=dispatcher['original_dispatch_cases'],original_dispatch_executions=dispatcher['executions'],complete_public_bytes_return_and_saved_FPRs=True,finite_binary32_RNE_screen=True,full_FCSR_emulation=False,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
 (r.O/('replay-semantic-guest-'+label+'.json')).write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q

"""Original update-dispatch ABI with the original and private draft callback."""
import json,struct
from tools.tests import game_damped_motion_15158684_guest as g
from tools.experiments import game_damped_motion_15158684_compile as r
CALLER=0x15158224;DELETE=0x1516972C;TABLE=0x8008AE00
class DispatcherOracle(g.Oracle):
 def record_call(self,t):
  assert t in(g.ENTRY,DELETE),hex(t)
  self.calls.append((t,(self.r[4]&0xFFFFFFFF,)))
 def hook(self,t):
  assert t==DELETE
  # A void removal provider can clobber the complete o32 caller-saved state.
  for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xA5000000+i
  self.f[:20]=[0xA5000000+i for i in range(20)];self.hi=self.lo=0xA5000010
  for i in range(4):self.put(self.r[29]+i*4,0xB5000000+i,4)
def caller_screen(label='selected',report=True):
 body=struct.unpack('>41I',(r.O/'original-func_15158224.bin').read_bytes());images=[('original',g.truth()),(label,g.load(label))];cases=check_dispatch(body,images)
 q=dict(function=r.FN,caller='func_15158224',compared_label=label,original_dispatch_cases=cases,executions=cases*2,explicit_record_argument_verified=True,lifetime_expired_nonexpired_and_disabled_index_paths=True,ordinary_void_removal_provider_clobbers=True,source_installed=target_packet.installed(),matching_credit=0)
 (r.O/('replay-caller-screen-'+label+'.json')).write_text(json.dumps(q,indent=2)+'\n')
 if report:print(json.dumps(q),flush=True)
 return q

def check_dispatch(body,images):
 """Exercise supplied callback streams through the 41-word retail dispatcher."""
 cases=0
 for seed in range(64):
  c=g.Case(seed,seed%9);m=g.fixture(c);m[g.OWNER+0x10]=seed&1;m[g.OWNER+0x12]=255 if seed&2 else 0
  lifetime=(-32768,-1,0,1,7,8,32767,0x1234)[seed//4%8]
  m.update(zip(range(g.OWNER+0x14,g.OWNER+0x16),(lifetime&65535).to_bytes(2,'big')))
  g.put(m,TABLE,g.ENTRY);expected=dict(m);calls=[];remove=False
  if m[g.OWNER+0x10]&1:
   life=((lifetime-c.tick)&65535);expected.update(zip(range(g.OWNER+0x14,g.OWNER+0x16),life.to_bytes(2,'big')));remove=bool(life&32768)
  if not remove and m[g.OWNER+0x12]!=255:
   expected,_=g.reference(expected,c);calls.append((g.ENTRY,(g.OWNER,)))
  if remove:calls.append((DELETE,(g.OWNER,)))
  for label,words in images:
   connected=dict(zip(range(g.ENTRY,g.ENTRY+4*len(words),4),words))
   q=DispatcherOracle(body,m,c,entry=CALLER,connected=connected).run()
   assert q.calls==calls,('ABI',label,seed,q.calls,calls)
   assert g.public(q.memory)==g.public(expected),('Bytes',label,seed)
   assert q.f[20:]==q.saved_f,('Saved FPRs',label,seed)
  cases+=1
 return cases
