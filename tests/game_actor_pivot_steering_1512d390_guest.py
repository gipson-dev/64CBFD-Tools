"""Binary32 reference, whole public memory, original caller and fault prefixes."""
from dataclasses import dataclass
from functools import lru_cache
import itertools,json,struct
from tools.experiments import game_actor_pivot_steering_1512d390_compile as r
from tools.experiments import game_actor_pivot_steering_1512d390_packet as target_packet
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.game_random_colored_effect_descriptor_oracle import Oracle as Instructions
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
from tools.tests import test_game_actor_burst_consumer_match as faults
ENTRY,HELPER,ACTOR,CONTROL,STEP,DAMP=0x1512D390,0x1508EF80,0x30000,0x50000,0x800BE9A4,0x800A36E0
SIZE=0x800
u32=lambda x:x&0xffffffff
data=lambda m,p,n:bytes(m[u32(p+i)]for i in range(n))
public=lambda m:{p:v for p,v in m.items()if not STACK-4096<=p<STACK+4096}
fp=lambda a,b,op:bits(floating(a)+floating(b)if op=='add'else floating(a)-floating(b)if op=='sub'else floating(a)*floating(b)if op=='mul'else floating(a)/floating(b))
@dataclass(frozen=True)
class Case:
 buttons:int=1;flags:int=0;busy:int=0;lock:int=0;angle:int=0;step:int=0x3f800000;ticks:int=0;mutation:int=0;alias:int=0;phase:int=0;seed:int=0
@lru_cache(None)
def damp_bits():
 for base,blob in sections(r.B/'conker/build/conker.us.elf').values():
  if base<=DAMP<base+len(blob):return struct.unpack_from('>I',blob,DAMP-base)[0]
 raise AssertionError('Missing baseline damping constant')
def controls(c):return CONTROL if not c.alias else ACTOR+(0x6b0 if c.alias==1 else 0x6c4)
def fixture(c):
 m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-4096,4096)}
 m.update({ACTOR+i:(i*29+c.seed*11+90)&255 for i in range(SIZE)})
 m.update({CONTROL+i:(i*13+23)&255 for i in range(32)})
 for p,v in ((ACTOR+0x36c,controls(c)),(ACTOR+0x84,c.flags),(ACTOR+0x698,c.busy),(ACTOR+0x2c,c.lock),(ACTOR+0x6b0,0x12345678),(ACTOR+0x6c0,c.ticks),(ACTOR+0x6c4,c.angle),(STEP,c.step),(DAMP,damp_bits())):put(m,p,v)
 for off,v in ((0x2a4,5.),(0x2a8,-7.),(0x2ac,11.),(0x2f8,-13.),(0x2fc,17.),(0x300,19.)):put(m,ACTOR+off,bits(v))
 put(m,controls(c),c.buttons,2);return m
def effect(m,c):
 if c.mutation&1:
  put(m,ACTOR+0x2f8,bits(23.));put(m,ACTOR+0x300,bits(-29.));put(m,STEP,bits(3.))
 if c.mutation&2:
  put(m,ACTOR+0x6c4,bits(31.));put(m,ACTOR+0x6c0,0xfedcba98);m[ACTOR+0x2f]=0x66;put(m,DAMP,bits(.25))
def reference(initial,c):
 m=dict(initial);calls=[];buttons=read(m,read(m,ACTOR+0x36c),2);angle=ACTOR+0x6c4
 def rotate():
  degrees=fp(fp(read(m,angle),read(m,STEP),'mul'),bits(2.5),'div')
  calls.append((HELPER,(ACTOR+0x2f8,ACTOR+0x2a4,degrees,ACTOR+0x2f8)));effect(m,c)
 if buttons&3 and not(read(m,ACTOR+0x84)&0x200000):
  if read(m,ACTOR+0x698)==0:
   put(m,ACTOR+0x6b0,1 if buttons&1 else 0xffffffff)
   put(m,ACTOR+0x6c0,read(m,ACTOR+0x6c0)+1)
   direction=1. if read(m,ACTOR+0x6b0)==1 else -1.
   value=fp(read(m,angle),fp(fp(bits(direction),bits(.5),'mul'),read(m,STEP),'mul'),'add');put(m,angle,value)
   if floating(value)<-10.:value=bits(-10.)
   elif floating(value)>10.:value=bits(10.)
   put(m,angle,value)
   if read(m,ACTOR+0x2c)&0x400:put(m,ACTOR+0x6c0,20)
   else:rotate()
 elif floating(read(m,angle))!=0.:
  value=fp(read(m,angle),fp(fp(read(m,angle),read(m,DAMP),'mul'),read(m,STEP),'mul'),'sub');put(m,angle,value);rotate()
 return m,calls
class Oracle(Instructions):
 def __init__(self,words,m,c,entry=ENTRY,connected=None):
  FactoryOracle.__init__(self,words,m,c,entry=entry,s={},connected=connected,arguments=(ACTOR,));self.c=c
 def record_call(self,t):
  assert t in(ENTRY,HELPER),hex(t);a=tuple(map(u32,self.arguments(1 if t==ENTRY else 4)));self.calls.append((t,a));self.events.append(('CALL',t,a))
 def hook(self,t):
  assert t==HELPER;effect(self.memory,self.c)
  for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for i in (1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011
@lru_cache(None)
def streams():
 syms={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
 out=[('original',struct.unpack('>115I',(r.O/'original-func_1512D390.bin').read_bytes()))]
 for label,name in (('raw','selected-owner.o'),('generic','selected-generic-owner.o'),('generated','selected-generated-owner.o')):
  b,refs=r.payload(target_packet.ROOT/target_packet.MANIFEST['object']if label=='generated'and target_packet.installed()else r.O/name,r.FN);out.append((label,tuple(r.bound_blob(b,refs,syms))))
 assert all(w==out[0][1]for _,w in out);return out
def corpus():
 for buttons,phase in itertools.product(range(256),(0,8)):
  yield Case(buttons=buttons|((buttons%3)*0x100),angle=bits((buttons%49)-24.),ticks=(0,0x7fffffff,0xffffffff)[buttons%3],mutation=buttons%4,phase=phase,seed=buttons)
 for buttons,angle,step,flags,busy,lock in itertools.product((0,1,2,3),(0.,-0.,-10.5,-10.,-9.5,9.5,10.,10.5),(-2.,0.,.5,2.),(0,0x200000),(0,1),(0,0x400)):
  yield Case(buttons=buttons,angle=bits(angle),step=bits(step),flags=flags,busy=busy,lock=lock,ticks=0xffffffff,mutation=buttons,phase=(buttons&1)*8)
 for bit in range(32):
  yield Case(buttons=2,flags=1<<bit,angle=bits(.25),lock=1<<((bit+3)%32),busy=0,step=bits(.75),mutation=bit%4)
 for alias in (1,2):
  for buttons in (0,1,2,3,0xffff):yield Case(buttons=buttons,alias=alias,angle=bits(.25),mutation=3)
def compare(c,images):
 initial=fixture(c);want,calls=reference(initial,c);models=[]
 for label,words in images:
  model=Oracle(words,dict(initial),c).run()
  assert (public(model.memory),model.calls)==(public(want),calls),('State',label,c,model.calls,calls,[(hex(p),v,want.get(p))for p,v in public(model.memory).items()if want.get(p)!=v][:6]);models.append(model)
 traces=[[e for e in m.trace if not STACK-4096<=e[1]<STACK+4096]for m in models];assert traces.count(traces[0])==len(traces)
 return models
def callers(images):
 parent=(r.O/'original-func_15122C5C.bin').read_bytes();start,end=0x15122fb4,0x15122fbc;body=struct.unpack_from('>2I',parent,start-0x15122c5c);count=0
 for c in (Case(angle=bits(1.)),Case(buttons=0,angle=bits(-1.)),Case(lock=0x400,angle=bits(10.)),Case(busy=1)):
  initial=fixture(c);want,calls=reference(initial,c)
  for label,words in images:
   code={ENTRY+4*i:w for i,w in enumerate(words)};code[end]=0;m=Oracle(body,dict(initial),c,entry=start,connected=code);m.r[16]=ACTOR;m.before=m.r[:];m.code=WindowCode(m.code,m);m.code.ends=(end,)
   try:m.run()
   except WindowBoundary:pass
   else:raise AssertionError('Missing caller boundary')
   assert (public(m.memory),m.calls)==(public(want),[(ENTRY,(ACTOR,))]+calls),(label,c);count+=1
 return count
def fault_prefixes(images):
 count=0
 for c in (Case(angle=bits(9.75)),Case(buttons=0,angle=bits(-2.)),Case(lock=0x400),Case(busy=1)):
  initial=fixture(c);full=Oracle(images[0][1],dict(initial),c).run()
  for cut in range(full.all_accesses+1):
   obs=[]
   for label,words in images:
    m=Oracle(words,dict(initial),c);m.cut=cut;stopped=False
    try:m.run()
    except faults.AccessBoundary:stopped=True
    obs.append((stopped,m.trace,public(m.memory),m.calls));count+=1
   assert obs.count(obs[0])==len(obs),('Fault prefix',c,cut)
 return count
def main():
 target_packet.prepare()
 images=streams();seen={n:set()for n,_ in images};count=0
 for c in corpus():
  models=compare(c,images)
  for(n,_),m in zip(images,models):seen[n].update(m.visits)
  count+=1
 missing={label:sorted(ENTRY+4*i for i in range(len(words))if ENTRY+4*i not in seen[label])for label,words in images}
 assert all(v==[0x1512d480,0x1512d4a0,0x1512d4d8]for v in missing.values()),missing
 q=dict(function=r.FN,cases=count,executions=count*len(images),coverage={k:115-len(v)for k,v in missing.items()},unreachable_branch_likely_duplicate_instructions=missing,all_public_bytes_calls_and_ordered_accesses_equal=True,original_caller_window_executions=callers(images),guest_fault_prefix_executions=fault_prefixes(images),global_damping_constant_bits=hex(damp_bits()),source_installed=target_packet.installed(),matching_credit=0,scope='Ordinary finite binary32 steering values and word-valued o32 ABI; aliasing control halfwords is guest-only; emitted-instruction fault prefixes are not portable C fault behavior')
 (r.O/'replay-semantic-guest-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
