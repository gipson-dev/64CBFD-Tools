"""Independent binary32 reference against all four physical guest streams."""
from dataclasses import dataclass
import itertools,json,struct
from functools import lru_cache
from tools.experiments import game_ten_effect_burst_1515b674_compile as r
from tools.experiments import game_ten_effect_burst_1515b674_packet as target_packet
from tools.experiments import game_ten_effect_burst_1515b674_semantics as proof
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_random_colored_effect_descriptor_oracle import Oracle as Instructions
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_random_selector_outputs_match import next_seed
ENTRY=0x1515B674;RNG,RF,SELECT,FACTORY,COPY=proof.RNG,proof.RF,proof.SELECT,proof.FACTORY,proof.COPY
TABLE,SEED,SCALE,OUTPUT=proof.TABLE,0x800885B0,0x8009F740,0x70000
CALLBACKS=(0x151D97A8,0x151D9878,0x151D98D0,0x151D9820,0x151D9918,0x151D9960,0x151D99C8,0x151D9A20,0x151D9A20,0x151D9A68,0x151D9AC0,0x151D9ADC,0x151D9B34)
ARITY={RNG:0,RF:0,SELECT:0,FACTORY:7,COPY:3,ENTRY:1,**{x:0 for x in CALLBACKS}}
DI=set(range(0x11))|set(range(0x12,0x42))|{0x44};PI=set(range(2))|set(range(4,20))
u32=lambda n:n&0xFFFFFFFF
s16=lambda n:((n&65535)^32768)-32768
data=lambda m,p,n:bytes(m[u32(p+i)]for i in range(n))
public=lambda m:{p:v for p,v in m.items()if not STACK-4096<=p<STACK+4096}
fp=lambda a,b,op:bits({'add':lambda:floating(a)+floating(b),'mul':lambda:floating(a)*floating(b)}[op]())
@dataclass(frozen=True)
class Case:
 slot:int=0;seed:int=0;selector:int=0;pattern:int=0;allocated:int=1023;mutation:int=0;phase:int=0;real_rng:int=0
def fixture(c):
 m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-4096,4096)}
 m.update({OUTPUT+i:(i*29+c.seed*37+91)&255 for i in range(256)})
 for p,v in proof.CONSTANTS.items():put(m,p,v)
 for i,v in enumerate(CALLBACKS):put(m,TABLE+4*i,v)
 put(m,SEED,(0x123456789ABCDEF0^c.seed)&((1<<64)-1),8);put(m,SCALE,0x37800080)
 return m
class Service:
 def __init__(self,m,c,home=None):
  self.m=m;self.c=c;self.home=STACK+c.phase if home is None else home;self.desc=self.home-92;self.payload=self.home-120
  self.calls=[];self.obs=[];self.masks=[];self.random=self.reals=self.factories=0;self.escapedD=self.escapedP=self.fullD=self.fullP=False
 def invoke(self,t,args=()):
  m,c=self.m,self.c;a=tuple(map(u32,args))
  if t==FACTORY:assert a==(self.desc,2,0,0,24,255,1);self.escapedD=True
  if t==COPY:assert a==(OUTPUT+0x70,self.payload,24);self.escapedP=True
  self.calls.append((t,a));self.obs.append((data(m,self.desc,88)if self.escapedD else b'',data(m,self.payload,24)if self.escapedP else b''))
  self.masks.append((set(range(88))if self.fullD else DI if self.escapedD else set(),set(range(24))if self.fullP else PI if self.escapedP else set()))
  n=len(self.calls)
  if c.mutation&1 and self.escapedD:
   for i in range(88):m[self.desc+i]=(c.seed+n*11+i*3)&255
   for i in range(4):put(m,self.desc+4*i,bits((c.seed+n+i)*.125))
   self.fullD=True
  if c.mutation&2 and self.escapedP:
   for i in range(24):m[self.payload+i]=(c.seed+n*7+i*5)&255
   self.fullP=True
  if t==RNG:
   if c.real_rng:
    v=next_seed(read(m,SEED,8));put(m,SEED,v,8);v&=0xFFFFFFFF
   else:v=(0,1,50,51,100,101,0x7FFFFFFF,0x80000000,0xFFFFFFFF)[(self.random+c.pattern)%9]
   self.random+=1;return v
  if t==RF:
   if c.real_rng:
    v=next_seed(read(m,SEED,8));put(m,SEED,v,8);v=fp(bits(float(v&65535)),read(m,SCALE),'mul')
   else:v=(0,0x80000000,bits(.125),bits(.5),bits(.99999994),bits(1.),bits(-.25),1)[(self.reals+c.pattern)%8]
   self.reals+=1;return v
  if t==SELECT:return(c.selector+self.factories)%13
  if t in CALLBACKS:return(c.seed+n*19)&255
  if t==FACTORY:
   result=OUTPUT if c.allocated>>self.factories&1 else 0;self.factories+=1;return result
  assert t==COPY
  for i,v in enumerate(data(m,a[1],24)):m[a[0]+i]=v
  return a[0]
def reference(initial,c,home=None):
 m=dict(initial);s=Service(m,c,home);d,p=s.desc,s.payload;s.invoke(RNG)
 for off,v,n in((0x14,25,2),(0x1A,1,1),(0x16,20,2),(0x18,12,2),*((i,255,1)for i in(0x1B,0x1C,0x1D,0x1F,0x20,0x21,0x22,0x23)),(0x44,c.slot,1),(0x24,0,4),(0x28,0,4),(0x2C,0,4),(0x40,0,1),(0x41,9,1),(0x30,7,4),(0x34,60,4),(0x38,128,4),(0x3C,32,4)):put(m,d+off,v,n)
 put(m,p,c.slot,2)
 for _ in range(10):
  put(m,p+4,fp(fp(fp(s.invoke(RF),bits(105.),'mul'),bits(105.),'add'),bits(.001),'mul'))
  put(m,p+8,fp(fp(s.invoke(RF),bits(3008.),'mul'),bits(.001),'mul'))
  v=fp(fp(fp(s.invoke(RF),bits(1579.),'mul'),bits(489.),'add'),bits(.01),'mul');put(m,p+12,v);put(m,d+8,v);put(m,d+12,v)
  put(m,p+16,fp(fp(fp(s.invoke(RF),bits(301.),'mul'),bits(94.),'add'),bits(.01),'mul'))
  put(m,d,fp(fp(s.invoke(RF),bits(200.),'mul'),bits(-100.),'add'));put(m,d+4,fp(fp(s.invoke(RF),bits(148.),'mul'),bits(-100.),'add'))
  index=s.invoke(SELECT);put(m,d+0x10,s.invoke(read(m,TABLE+4*index)),1)
  put(m,d+0x12,s.invoke(RNG)%51+50,2);put(m,d+0x1E,s.invoke(RNG)%101+100,1)
  if s.invoke(RNG)&1:put(m,d+0x14,read(m,d+0x14,2)|2,2)
  if s.invoke(RNG)&1:put(m,d+0x14,read(m,d+0x14,2)|4,2)
  created=s.invoke(FACTORY,(d,2,0,0,24,255,1))
  if created:s.invoke(COPY,(created+0x70,p,24))
 return m,s
class Machine(Instructions):
 def __init__(self,words,c,memory=None,entry=ENTRY,connected=None,arguments=None,home=None):
  self.c=c;self.service=Service(dict(fixture(c)if memory is None else memory),c,home)
  FactoryOracle.__init__(self,words,self.service.m,c,entry=entry,s={},connected=connected,arguments=(c.slot,)if arguments is None else arguments)
  self.service.m=self.memory;self.snapshots=[]
 def record_call(self,t):
  assert t in ARITY,hex(t);a=tuple(map(u32,self.arguments(ARITY[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
 def hook(self,t):
  value=self.service.invoke(t,self.calls[-1][1]);self.snapshots.append(self.service.obs[-1])
  for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
  for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xA5000000+j
  self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=u32(value)
  if t==RF:self.f[0]=value
def streams():
 syms={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};syms['.rodata']=0x800A6458
 out=[('original',tuple(struct.unpack('>200I',(r.O/'original-func_1515B674.bin').read_bytes())))]
 for label,path in(('raw','selected-owner.o'),('generic','burst-selected-generic-owner.o'),('generated','burst-selected-generated-owner.o')):
  blob,refs=r.payload(target_packet.ROOT/target_packet.MANIFEST['object']if label=='generated'and target_packet.installed()else r.O/path,r.FN);out.append((label,tuple(r.bound_blob(blob,refs,syms))))
 return out
def corpus():
 for seed,allocated,mutation,phase in itertools.product((0,1,127,255),(0,1023,0x155,0x2AA),(0,1,2,3),(0,8)):
  yield Case(slot=(0,0x7FFF,0x8000,0xFFFF)[seed%4],seed=seed,selector=seed%13,pattern=seed%9,allocated=allocated,mutation=mutation,phase=phase)
 for selector in range(13):yield Case(slot=0xABCD8001,selector=selector,seed=selector,pattern=selector%9,mutation=3)
def compare(c,programs=None):
 initial=fixture(c);want,s=reference(initial,c);models=[]
 for label,words in streams()if programs is None else programs:
  m=Machine(words,c,dict(initial));m.run()
  assert public(m.memory)==public(want),('Public memory',label,c)
  assert m.calls==s.calls,('Calls',label,c)
  assert m.snapshots==s.obs,('All escaped physical bytes',label,c,next((i for i,(a,b)in enumerate(zip(m.snapshots,s.obs))if a!=b),None))
  models.append(m)
 return models
def main():
 target_packet.prepare()
 programs=streams();seen={label:set()for label,_ in programs};n=0
 for c in corpus():
  ms=compare(c,programs)
  for(label,_),m in zip(programs,ms):seen[label].update(m.visits)
  n+=1
 missing={ENTRY+4*i for i in range(200)}-seen['original'];assert missing=={0x1515B8A0,0x1515B8C4},[hex(p)for p in sorted(missing)]
 assert all(programs[0][1][(p-ENTRY)//4]==0x0007000D for p in missing)
 report=dict(function=r.FN,cases=n,executions=n*4,streams=[x[0]for x in programs],words_visited={k:len(v)for k,v in seen.items()},original_words=200,all198_reachable_original_words_visited=True,unreachable_original_words=[hex(p)for p in sorted(missing)],unreachable_scope='Two BREAK 7 words guarded by immutable nonzero divisors 51 and 101',descriptor88_payload24_all_physical_bytes_observed=True,ten_emissions_sticky_flags_helpers_homes_and_all_saved_registers_checked=True,source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-burst-semantic-guest.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
