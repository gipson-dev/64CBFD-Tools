"""Binary32 behavioral reference and four complete physical instruction streams.

Ordinary valid disjoint storage, immutable retail literals and nontrapping FP.
No claim of termination for positive infinity or a stagnant large accumulator.
"""
from dataclasses import dataclass
from functools import lru_cache
import itertools,json,struct
from tools.experiments import game_accumulator_burst_1515b21c_compile as r
from tools.experiments import game_accumulator_burst_1515b21c_packet as target_packet
from tools.experiments import game_accumulator_burst_1515b21c_semantics as proof
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_random_colored_effect_descriptor_oracle import Oracle as Instructions
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_random_selector_outputs_match import next_seed
ENTRY=0x1515B21C;RNG,RF,FACTORY,COPY=proof.RNG,proof.RF,proof.FACTORY,proof.COPY
OWNER,OUTPUT,SEED,SCALE,TIME=0x30000,0x70000,0x800885B0,0x8009F740,0x800BE9A4
ARITY={RNG:0,RF:0,FACTORY:3,COPY:3,ENTRY:1}
DI=set(range(0x5C))|set(range(0x60,0x64));PI=set(range(40))
u32=lambda n:n&0xFFFFFFFF
data=lambda m,p,n:bytes(m[u32(p+i)]for i in range(n))
public=lambda m:{p:v for p,v in m.items()if not STACK-4096<=p<STACK+4096}
fp=lambda a,b,op:bits({'add':lambda:floating(a)+floating(b),'mul':lambda:floating(a)*floating(b),'sub':lambda:floating(a)-floating(b)}[op]())
@dataclass(frozen=True)
class Case:
 seed:int=0;pattern:int=0;allocated:int=15;mutation:int=0;phase:int=0
 accumulator:int=0;rate:int=0x3F800000;time:int=0x3F800000;real_rng:int=0
def fixture(c):
 m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-4096,4096)}
 for base,n in((OWNER,128),(OUTPUT,256)):m.update({base+i:(i*29+c.seed*37+91)&255 for i in range(n)})
 for p,v in proof.CONSTANTS.items():put(m,p,v)
 for off,v in((0x28,bits(-2.5)),(0x2C,0x80000000),(0x30,bits(100.)),(0x34,c.rate),(0x38,c.accumulator),(0x3C,bits(33.25))):put(m,OWNER+off,v)
 put(m,TIME,c.time);put(m,SEED,(0x123456789ABCDEF0^c.seed)&((1<<64)-1),8);put(m,SCALE,0x37800080)
 return m
class Service:
 def __init__(self,m,c,home=None):
  self.m=m;self.c=c;self.home=STACK+c.phase if home is None else home;self.desc=self.home-116;self.payload=self.home-156
  self.calls=[];self.obs=[];self.masks=[];self.random=self.reals=self.factories=0;self.escapedD=self.fullD=False
 def invoke(self,t,args=()):
  m,c=self.m,self.c;a=tuple(map(u32,args))
  if t==FACTORY:assert a==(self.desc,2,40);self.escapedD=True
  if t==COPY:assert a==(OUTPUT+0xA8,self.payload,40)
  self.calls.append((t,a));self.obs.append((data(m,self.desc,112)if self.escapedD else b'',data(m,self.payload,40)if t==COPY else b''))
  self.masks.append((set(range(112))if self.fullD else DI if self.escapedD else set(),PI if t==COPY else set()))
  n=len(self.calls)
  if c.mutation&1 and self.escapedD:
   for i in range(112):m[self.desc+i]=(c.seed+n*11+i*3)&255
   self.fullD=True
  if c.mutation&2:
   for i in range(3):put(m,OWNER+0x28+4*i,bits((c.seed+n+i)*.125))
   put(m,OWNER+0x34,bits(-7.));put(m,OWNER+0x3C,bits(-99.));put(m,TIME,bits(17.))
  if t==FACTORY and c.mutation&4:put(m,OWNER+0x38,bits(2.25 if self.factories==0 else .5))
  if t==RNG:
   if c.real_rng:v=next_seed(read(m,SEED,8));put(m,SEED,v,8);v&=0xFFFFFFFF
   else:v=(0,1,150,151,152,0x7FFFFFFF,0x80000000,0xFFFFFFFF)[(self.random+c.pattern)%8]
   self.random+=1;return v
  if t==RF:
   if c.real_rng:v=next_seed(read(m,SEED,8));put(m,SEED,v,8);v=fp(bits(float(v&65535)),read(m,SCALE),'mul')
   else:v=(0,0x80000000,bits(.125),bits(.5),bits(.99999994),bits(1.),bits(-.25),1)[(self.reals+c.pattern)%8]
   self.reals+=1;return v
  if t==FACTORY:result=OUTPUT if c.allocated>>self.factories&1 else 0;self.factories+=1;return result
  assert t==COPY
  for i,v in enumerate(data(m,a[1],40)):m[a[0]+i]=v
  return a[0]
def reference(initial,c,home=None):
 m=dict(initial);s=Service(m,c,home);d,p=s.desc,s.payload
 put(m,OWNER+0x38,fp(read(m,OWNER+0x38),fp(read(m,OWNER+0x34),read(m,TIME),'mul'),'add'))
 if not 1.<floating(read(m,OWNER+0x38)):return m,s
 for off,v,n in((0,0x200005,4),(4,0,4),(8,0xC01,2),(0xC,0,4),(0x10,0,4),*((i,0,1)for i in range(0x14,0x1B)),(0x1C,255,1),(0x1D,47,1),(0x1E,50,2),(0x20,5,2),(0x22,0,2),(0x24,0,4),(0x58,0x3207,4),(0x60,5,1),(0x61,5,1),(0x62,4,1),(0x63,255,1),*((i,0,4)for i in(0x3C,0x40,0x44,0x48,0x50))):put(m,d+off,v,n)
 for i in range(3):put(m,d+0x30+4*i,read(m,OWNER+0x28+4*i))
 for i in(4,5,0x18,0x19):put(m,p+i,0,1)
 put(m,p+0x10,0x3F99999A);put(m,p+0x14,0x3F555555);put(m,p+0x24,read(m,OWNER+0x3C))
 if s.invoke(RNG)&1:put(m,d+0x58,read(m,d+0x58)|0x40)
 if s.invoke(RNG)&1:put(m,d+0x58,read(m,d+0x58)|0x80)
 for iteration in range(12):
  put(m,d+0x4C,fp(fp(s.invoke(RF),bits(12.),'mul'),0x3DCCCCCD,'mul'))
  put(m,d+0xA,s.invoke(RNG)%152+150,2);put(m,d+0x1B,s.invoke(RNG)%151+55,1)
  v=fp(fp(s.invoke(RF),bits(200.),'mul'),bits(100.),'add');put(m,p,v);put(m,d+0x28,v);put(m,d+0x2C,v)
  put(m,p+6,s.invoke(RNG)%5+4,1);put(m,p+7,s.invoke(RNG)%5+4,1)
  for off in(8,12):put(m,p+off,fp(fp(fp(s.invoke(RF),bits(.25),'mul'),0x3E19999A,'add'),read(m,p),'mul'))
  put(m,p+0x1A,(s.invoke(RNG)&3)+2,1);put(m,p+0x1B,(s.invoke(RNG)&3)+2,1)
  for off in(0x1C,0x20):put(m,p+off,fp(fp(fp(s.invoke(RF),0x3D8F5C29,'mul'),0x3D75C28F,'add'),read(m,p),'mul'))
  put(m,d+0x54,fp(fp(fp(s.invoke(RF),bits(1005.),'mul'),bits(600.),'add'),0x3A83126F,'mul'))
  created=s.invoke(FACTORY,(d,2,40))
  if created:s.invoke(COPY,(created+0xA8,p,40))
  put(m,OWNER+0x38,fp(read(m,OWNER+0x38),bits(1.),'sub'))
  if not 1.<floating(read(m,OWNER+0x38)):return m,s
 raise AssertionError('Fixture unexpectedly nonterminating')
class Machine(Instructions):
 def __init__(self,words,c,memory=None,entry=ENTRY,connected=None,arguments=None,home=None):
  self.c=c;self.service=Service(dict(fixture(c)if memory is None else memory),c,home)
  FactoryOracle.__init__(self,words,self.service.m,c,entry=entry,s={},connected=connected,arguments=(OWNER,)if arguments is None else arguments)
  self.service.m=self.memory;self.snapshots=[]
 def record_call(self,t):
  assert t in ARITY,hex(t);a=tuple(map(u32,self.arguments(ARITY[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
 def hook(self,t):
  value=self.service.invoke(t,self.calls[-1][1]);self.snapshots.append(self.service.obs[-1])
  for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
  for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xA5000000+j
  self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=u32(value)
  if t==RF:self.f[0]=value
@lru_cache(maxsize=1)
def streams():
 syms={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};syms['.rodata']=0x800A6438
 out=[('original',tuple(struct.unpack('>246I',(r.O/'original-func_1515B21C.bin').read_bytes())))]
 for label,path in(('raw','selected-owner.o'),('generic','burst-selected-generic-owner.o'),('generated','burst-selected-generated-owner.o')):
  blob,refs=r.payload(target_packet.ROOT/target_packet.MANIFEST['object']if label=='generated'and target_packet.installed()else r.O/path,r.FN);out.append((label,tuple(r.bound_blob(blob,refs,syms))))
 return out
def corpus():
 for acc,pattern,allocated,mutation,phase in itertools.product((0,bits(1.),0x3F800001,bits(2.),bits(3.75)),range(4),(0,15,5),(0,1,2,4,7),(0,8)):
  yield Case(seed=pattern*37,pattern=pattern,allocated=allocated,mutation=mutation,phase=phase,accumulator=acc,rate=0)
 for a,rate,time in((0,bits(.5),bits(3.)),(bits(-4.),bits(2.),bits(3.)),(0x7FC12345,0,bits(1.)),(0,0xFF800000,bits(1.)),(0x80000000,0x80000000,bits(1.)),(bits(1.),0,0)):
  yield Case(accumulator=a,rate=rate,time=time)
def compare(c,programs):
 initial=fixture(c);want,s=reference(initial,c);models=[]
 for label,words in programs:
  m=Machine(words,c,dict(initial));m.run()
  assert public(m.memory)==public(want),('Public memory',label,c)
  assert m.calls==s.calls,('Calls',label,c)
  assert m.snapshots==s.obs,('Physical descriptor/payload observations',label,c,next((i for i,(a,b)in enumerate(zip(m.snapshots,s.obs))if a!=b),None))
  models.append(m)
 return models
def main():
 target_packet.prepare()
 programs=streams();seen={label:set()for label,_ in programs};n=0
 for c in corpus():
  ms=compare(c,programs)
  for(label,_),m in zip(programs,ms):seen[label].update(m.visits)
  n+=1
 missing={ENTRY+4*i for i in range(246)}-seen['original']
 assert all(programs[0][1][(p-ENTRY)//4]==0x0007000D for p in missing),[hex(p)for p in sorted(missing)]
 q=dict(function=r.FN,cases=n,executions=n*4,streams=[x[0]for x in programs],words_visited={k:len(v)for k,v in seen.items()},original_words=246,unreachable_original_words=[hex(p)for p in sorted(missing)],unreachable_scope='BREAK 7 words behind immutable nonzero divisors 152,151,5,5',descriptor112_payload40_all_physical_bytes_observed=True,public_owner_mutations_and_accumulator_reload_after_helpers_checked=True,source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-burst-semantic-guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
