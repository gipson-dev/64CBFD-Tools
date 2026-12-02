"""Independent sparse packet model and guest ABI/access-order checks."""
from dataclasses import dataclass,replace
import itertools,json,math,struct
from tools.experiments import game_actor_effect_sound_15138120_compile as r
from tools.tests.game_random_colored_effect_descriptor_oracle import Oracle as Instructions
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests import test_game_actor_burst_consumer_match as faults
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
ENTRY,SOUND,SUBMIT,CALLBACK=0x15138120,0x1000fa64,0x15134dac,0x1000ebc4
DESC,ACTOR,MARK=0x800a3fd8,0x30000,0x70000
u32=lambda n:n&0xffffffff
s16=lambda n:((n&65535)^32768)-32768
data=lambda m,p,n:bytes(m[u32(p+i)]for i in range(n))
public=lambda m:{p:v for p,v in m.items()if not STACK-4096<=p<STACK+4096}
GAPS=(1,2,3,9,10,11,0x25,0x31,0x32,0x33,0x3a,0x3b)
@dataclass(frozen=True)
class Case:
 type:int=8;category:int=0;attached:int=1;flags:int=0;tag:int=0x87
 coordinates:tuple=(0x3fc00000,0xc0200000,0x40f80000)
 outcome:int=0x12348001;mutation:int=0;phase:int=0;seed:int=0;actor:int=ACTOR;lazy:int=0
def fixture(c):
 home=STACK+c.phase;m={home+i:(i*17+c.seed*13+165)&255 for i in range(-4096,4096)}
 m.update({c.actor+i:(i*29+c.seed*11+90)&255 for i in range(0x200)})
 for i in range(24*16):m[DESC+i]=(i*19+c.seed*13+77)&255
 for i,v in enumerate(c.coordinates):put(m,c.actor+0x14+4*i,v)
 put(m,c.actor+0x94,c.flags);put(m,c.actor+0x3b,c.tag,1);put(m,DESC+16*c.type+14,c.category,1)
 for i in range(16):m[MARK+i]=0
 if c.lazy:
  if c.category==2:
   for i in range(0x200):m.pop(c.actor+i,None)
  elif c.type not in (8,9):
   for i in range(4):m.pop(c.actor+0x94+i,None)
 return m
def effect(m,c,n,home):
 put(m,MARK,n);put(m,MARK+4,u32(read(m,MARK+4)*33+n))
 if c.mutation&1:
  put(m,c.actor+0x3b,read(m,c.actor+0x3b,1)^0x55,1);put(m,c.actor+0x94,read(m,c.actor+0x94)^0xe)
  for i in range(3):put(m,c.actor+0x14+4*i,bits(float(i+10+n)))
  put(m,DESC+c.type*16+14,2,1)
 if c.mutation&2:
  for i in range(3):put(m,home+4*i,0xabcdef00+i)
def reference(initial,c,home=None):
 home=STACK+c.phase if home is None else home;m=dict(initial);p=home-60;calls=[];packets=[]
 category=read(m,DESC+c.type*16+14,1)
 if category==2:return m,calls,packets
 lifetime=(120 if read(m,c.actor+0x94)&14 else 240)if c.type in(8,9)else 600
 for off,value,n in ((0,read(m,c.actor+0x3b,1),1),(4,c.actor,4),(8,12 if c.attached&255 else 1,1),(0x24,2,1),(0x26,40,2),(0x28,16,2),(0x2a,lifetime,2)):
  put(m,p+off,value,n)
 for i in range(6):put(m,p+12+4*i,bits(20.)if i==4 else 0)
 for off,v in ((0x2e,5),(0x2f,5 if category==0 else 6),(0x30,255),(0x38,0),(0x39,255)):put(m,p+off,v,1)
 put(m,p+0x34,bits(1.))
 xyz=tuple(u32(s16(math.trunc(floating(read(m,c.actor+0x14+4*i)))))for i in range(3))
 calls.append((SOUND,(0x4fe,*xyz,24000,600,300,CALLBACK,120,0,0,0)));effect(m,c,1,home)
 put(m,p+0x2c,c.outcome,2);calls.append((SUBMIT,(p,0)));packets.append(data(m,p,60));effect(m,c,2,home)
 return m,calls,packets
class Oracle(Instructions):
 def __init__(self,words,m,c,entry=ENTRY,connected=None):
  FactoryOracle.__init__(self,words,m,c,entry=entry,s={},connected=connected,arguments=(c.actor,c.type,c.attached))
  self.c=c;self.packets=[];self.visits=set();self.provider_count=0
 def execute(self,w):self.visits.add(self.current_pc);super().execute(w)
 def get(self,p,n):
  if getattr(self,'recording',False)and self.own_instruction:assert all(u32(p+i)in self.memory for i in range(n)),('Unmapped read',hex(p),n)
  return super().get(p,n)
 def record_call(self,t):
  counts={ENTRY:3,SOUND:12,SUBMIT:2};assert t in counts,hex(t)
  a=tuple(map(u32,self.arguments(counts[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
  if t!=ENTRY:self.provider_count+=1
  if t==SUBMIT:self.packets.append(data(self.memory,a[0],60))
 def hook(self,t):
  assert t in(SOUND,SUBMIT);effect(self.memory,self.c,self.provider_count,self.target_home)
  for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011
  self.r[2]=u32(self.c.outcome if t==SOUND else 0x98765432)
def streams():
 syms={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
 out=[('original',struct.unpack('>112I',(r.O/'original-func_15138120.bin').read_bytes()))]
 for label,name in(('raw','selected-owner.o'),('padded','selected-generic-owner.o')):
  b,refs=r.payload(r.O/name,r.FN);out.append((label,tuple(r.bound_blob(b,refs,syms))))
 return out
def corpus():
 for t,cat,mode,mutation,phase in itertools.product((0,1,8,9,19),(0,1,2,3,255),(0,1,255,256,0x80000000,0x876500ff),range(4),(0,8)):
  yield Case(type=t,category=cat,attached=mode,flags=mode,mutation=mutation,phase=phase,seed=(t+cat+mode)&255)
 for value in range(256):
  yield Case(category=value,tag=value,attached=value,flags=value,seed=value)
  yield Case(type=9,category=1,flags=value,seed=value)
 for pos,result,t in itertools.product((-65535.5,-32768.75,-1.9,-0.,0.,1.9,32767.75,65535.5,2147483520.),(0,1,0x7fff,0x8000,0xffff,0x80000000,0xffffffff),(0,8,9)):
  yield Case(type=t,coordinates=(bits(pos),bits(-pos),bits(pos/2)),outcome=result,mutation=result%4,seed=result&255)
 for t,cat in itertools.product((0,8,9,19),(0,1,2)):yield Case(type=t,category=cat,lazy=1)
 # Guest-only overlapping public backing; no C effective-type claim for these.
 for actor,t,cat in itertools.product((DESC,DESC-0x14,DESC+0x80),(0,8,9),(0,1,2)):
  yield Case(actor=actor,type=t,category=cat,mutation=3,seed=19)
def state(m):return(m.memory,m.r,m.f,m.trace,m.calls,m.packets,m.hi,m.lo,m.current_pc,m.delay_of,m.all_accesses)
def caller_windows(ss):
 from tools.experiments.game_actor_effect_sound_15138120_abi import words as original_words
 executions=0
 for name,fn,start,stop in [('conker/asm/nonmatchings/game_161520/func_15138BC0.s','func_15138BC0',0x15138c04,0x15138c14),('conker/asm/nonmatchings/game_161520/func_15138C80.s','func_15138C80',0x15138ccc,0x15138cdc),('conker/asm/1C1150.s','func_15194B1C',0x15194b3c,0x15194b48)]:
  window=[w for _,p,w in original_words((r.B/name).read_text(),fn)if start<=p<stop]
  for cat,t,mutation in itertools.product((0,1,2),(0,8,9),(0,3)):
   c=Case(category=cat,type=t,mutation=mutation,attached=0 if fn=='func_15194B1C'else 1)
   initial=fixture(c);home=STACK+c.phase;put(initial,home+0x28,c.actor);put(initial,home+0x6c,c.type)
   expected,calls,packets=reference(initial,c);models=[]
   for _,body in ss:
    connected=dict(zip(range(ENTRY,ENTRY+448,4),body));connected[stop]=0;m=Oracle(window,initial,c,entry=start,connected=connected)
    m.r[16]=c.actor;m.r[17]=c.type;m.r[5]=c.type
    m.code=WindowCode(m.code,m);m.code.ends=(stop,)
    try:m.run()
    except WindowBoundary:pass
    else:raise AssertionError('Caller continuation not reached')
    assert m.calls==[(ENTRY,(c.actor,c.type,c.attached))]+calls and m.packets==packets
    assert public(m.memory)==public(expected)and m.r[29]==home
    models.append(m);executions+=1
   assert state(models[0])==state(models[1])==state(models[2])
 return executions
def main():
 ss=streams();coverage=[set()for _ in ss];rows=0;executions=0
 for c in corpus():
  initial=fixture(c);expected,calls,packets=reference(initial,c);models=[]
  for j,(label,words)in enumerate(ss):
   m=Oracle(words,initial,c);before=m.r[:];bf=m.f[:];m.run();assert public(m.memory)==public(expected),(rows,label,'public')
   assert m.calls==calls and m.packets==packets,(rows,label,'ABI/packet',m.calls,calls)
   assert all(m.r[i]==before[i]for i in(*range(16,24),28,29,30,31))and m.f[20:]==bf[20:]
   assert all(data(m.memory,STACK+c.phase-60+i,1)==data(expected,STACK+c.phase-60+i,1)for i in range(60))if calls else True
   coverage[j]|={p for p in m.visits if ENTRY<=p<ENTRY+448};models.append(m);executions+=1
  assert state(models[0])==state(models[1])==state(models[2]),(rows,'complete emitted state')
  rows+=1
 faults_count=0
 for c in(Case(),Case(type=0,category=1,mutation=3),Case(category=2)):
  initial=fixture(c);normal=Oracle(ss[0][1],initial,c);normal.run()
  for cut in range(normal.all_accesses):
   models=[]
   for _,words in ss:
    m=Oracle(words,initial,c);m.cut=cut
    try:m.run()
    except faults.AccessBoundary:pass
    else:raise AssertionError(('Unfired fault boundary',cut))
    models.append(m);faults_count+=1
   assert state(models[0])==state(models[1])==state(models[2]),('fault prefix',cut)
 assert [len(x)for x in coverage]==[112]*3
 connected=caller_windows(ss)
 q=dict(function=r.FN,cases=rows,executions=executions,coverage_words=[len(x)for x in coverage],packet_bytes=60,initialized_bytes=48,padding_bytes_preserved=12,all_public_bytes_and_complete_emitted_state_equal=True,effectful_sound_and_submit_providers=True,guest_only_overlapping_public_backing=True,fired_fault_prefix_executions=faults_count,original_caller_window_executions=connected,scope='Finite 32-bit float truncation; opaque sound and submission providers, ordinary saved-register ABI. Fault prefixes qualify emitted instructions only. Guest alias cases do not assert portable C effective types.',source_installed=False,matching_credit=0)
 (r.O/'semantic-guest-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
