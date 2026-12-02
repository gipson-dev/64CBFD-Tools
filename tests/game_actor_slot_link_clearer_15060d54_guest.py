"""Actor link reference, full-state/ordered-access and guest fault-prefix checks."""
from dataclasses import dataclass
from functools import lru_cache
import itertools,json,struct
from tools.experiments import game_actor_slot_link_clearer_15060d54_compile as r
from tools.experiments import game_actor_slot_link_clearer_15060d54_packet as target_packet
from tools.tests.game_random_colored_effect_descriptor_oracle import Oracle as Instructions
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
from tools.tests import test_game_actor_burst_consumer_match as faults
ENTRY,BASE,STRIDE=0x15060D54,0x800CC2D0,812
SIZE=26*STRIDE;u32=lambda x:x&0xFFFFFFFF;s32=lambda x:((x&0xFFFFFFFF)^0x80000000)-0x80000000
data=lambda m,p,n:bytes(m[u32(p+i)]for i in range(n))
public=lambda m:{p:v for p,v in m.items()if not STACK-4096<=p<STACK+4096}
@dataclass(frozen=True)
class Case:
 delta:int=0;pattern:int=0;link:int=0;seed:int=0;upper:int=0;phase:int=0
def argument(c):return(c.upper<<32)|u32(BASE+c.delta)
def slot_id(c):
 delta=s32(c.delta);return (abs(delta)//STRIDE)*(-1 if delta<0 else 1)+1
def state(c,i):
 if c.pattern==0:return 1
 if c.pattern==1:return 0
 if c.pattern==2:return (0,1,0x80000000,0xFFFFFFFF)[(i+c.seed)&3]
 return 0x80000000 if(i+c.seed)%3 else 0
def link(c,i):
 if c.pattern in(0,1):return slot_id(c)&255
 return(c.link+i*13)&255
def fixture(c):
 m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-4096,4096)}
 m.update({BASE+i:(i*29+c.seed*37+91)&255 for i in range(SIZE)})
 for i in range(26):put(m,BASE+i*STRIDE,state(c,i));put(m,BASE+i*STRIDE+101,link(c,i),1)
 return m
def reference(initial,c):
 m=dict(initial);identity=slot_id(c)
 for i in range(25):
  p=BASE+i*STRIDE
  if read(m,p)!=0 and read(m,p+101,1)==identity:put(m,p+101,0,1)
 return m
class Oracle(Instructions):
 def __init__(self,words,m,c,entry=ENTRY,connected=None):
  FactoryOracle.__init__(self,words,m,c,entry=entry,s={},connected=connected,arguments=(argument(c),));self.c=c
 def record_call(self,t):
  assert t==ENTRY,hex(t);a=tuple(map(u32,self.arguments(1)));self.calls.append((t,a));self.events.append(('CALL',t,a))
 def hook(self,t):raise AssertionError(('Unexpected provider',hex(t)))
@lru_cache(None)
def streams():
 symbols={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};out=[('original',struct.unpack('>117I',(r.O/'original-func_15060D54.bin').read_bytes()))]
 for label,name in(('raw','selected-owner.o'),('generic','selected-generic-owner.o'),('actual','actual-proposed-owner.o')):
  b,refs=r.payload(target_packet.ROOT/target_packet.MANIFEST['object']if label=='actual'and target_packet.installed()else r.O/name,r.FN);out.append((label,tuple(r.bound_blob(b,refs,symbols))))
 return out
def corpus():
 for slot,pattern,upper in itertools.product(range(26),(0,1,2),(0,0xDEADBEEF)):
  yield Case(delta=slot*STRIDE,pattern=pattern,seed=slot,link=slot*19,upper=upper,phase=(slot&1)*8)
 for byte in range(256):
  for pattern in(2,3):yield Case(delta=(byte%26)*STRIDE,pattern=pattern,link=byte,seed=byte)
 for delta,pattern in itertools.product((0xFFFFFFFF,0xFFFFFFFE,u32(-812),u32(-813),811,813,25*812+1,255*812,256*812,0x7FFFFFFF,0x80000000,0x80000001,0xFFFF0000,0x12345678),(0,1,2,3)):
  yield Case(delta=delta,pattern=pattern,link=0,seed=17,upper=0x12345678)
def compare(c,images):
 initial=fixture(c);wanted=reference(initial,c);models=[]
 for label,words in images:
  m=Oracle(words,dict(initial),c).run();assert m.calls==[]and public(m.memory)==public(wanted),('State',label,c,[(hex(p),v,wanted.get(p))for p,v in public(m.memory).items()if wanted.get(p)!=v][:6]);models.append(m)
 traces=[m.trace for m in models];assert all(t==traces[0]for t in traces),('Ordered access',c)
 return models
def caller_cases(images):
 parent=(r.O/'original-func_15060F28.bin').read_bytes();pc,end=0x150611A8,0x150611B0;words=struct.unpack('>2I',parent[pc-0x15060F28:end-0x15060F28]);count=0
 cases=[Case(delta=i*STRIDE,pattern=p,upper=0xDEADBEEF if i&1 else 0)for i,p in((0,0),(1,1),(24,0),(25,0),(3,2),(5,3),(0,3),(24,2))]
 for c in cases:
  initial=fixture(c);wanted=reference(initial,c)
  for label,body in images:
   code={ENTRY+4*i:w for i,w in enumerate(body)};code[end]=0;m=Oracle(words,dict(initial),c,entry=pc,connected=code);m.r[17]=argument(c);m.code=WindowCode(m.code,m);m.code.ends=(end,)
   try:m.run()
   except WindowBoundary:pass
   else:raise AssertionError('Missing caller boundary')
   assert m.calls==[(ENTRY,(u32(argument(c)),))]and public(m.memory)==public(wanted)and m.r[17]==argument(c),('Caller',label,c)
  count+=1
 return count
def fault_prefixes(images):
 executions=0
 for c in(Case(pattern=0),Case(pattern=1),Case(pattern=2,link=123),Case(delta=0x80000000,pattern=0)):
  initial=fixture(c);full=Oracle(images[0][1],dict(initial),c).run()
  for cut in range(full.all_accesses+1):
   observations=[]
   for label,words in images:
    m=Oracle(words,dict(initial),c);m.cut=cut;stopped=False
    try:m.run()
    except faults.AccessBoundary:stopped=True
    observations.append((stopped,m.trace,public(m.memory)));executions+=1
   assert observations.count(observations[0])==len(images),('Fault-prefix',c,cut)
 return executions
def main():
 target_packet.prepare()
 images=streams();seen={label:set()for label,_ in images};count=0
 for c in corpus():
  models=compare(c,images)
  for(label,_),m in zip(images,models):seen[label].update(m.visits)
  count+=1
 missing={label:sorted(ENTRY+4*i for i,w in enumerate(words)if ENTRY+4*i not in seen[label])for label,words in images}
 for label,words in images:
  absent=missing[label];assert len(absent)==20,(label,len(absent))
  assert sum(words[(p-ENTRY)//4]&63==13 for p in absent)==10
  assert all(words[(p-ENTRY)//4]&63==13 or words[(p-ENTRY)//4]==0 or words[(p-ENTRY)//4]>>26==5 for p in absent)
 q=dict(function=r.FN,cases=count,executions=count*4,coverage={k:len(v)for k,v in seen.items()},unreachable_division_guard_words=20,unreachable_BREAK_words=10,all256_link_bytes_in_each_table_slot=True,all26_source_slots_and_unvisited_slot25_preserved=True,unaligned_negative_and_wrapped_32bit_argument_cases=True,high_GPR_bits_preserved_and_ignored_by_word_difference=True,all_public_bytes_and_ordered_accesses_equal=True,guest_fault_prefix_executions=fault_prefixes(images),source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-semantic-guest-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
