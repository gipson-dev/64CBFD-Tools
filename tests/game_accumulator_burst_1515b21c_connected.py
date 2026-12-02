"""Execute original dispatcher, RNG, factory wrappers/core and memcpy.

Only the allocator and terminal expired-record deletion remain bounded services.
The fixed NULL matrix skips the factory's optional transform copy.
"""
import itertools,json,struct
from functools import lru_cache
from tools.experiments import game_accumulator_burst_1515b21c_compile as r
from tools.experiments import game_accumulator_burst_1515b21c_packet as target_packet
from tools.tests import game_accumulator_burst_1515b21c_guest as g
ALLOC,DISPATCH,DELETE=0x15167A68,0x15149264,0x1516972C
WRAP,CORE,TABLE,TICKS=0x15130374,0x15130280,0x8008A4E8,0x800BE9E4
ARITY={**g.ARITY,ALLOC:6,WRAP:5,CORE:6,DELETE:1}
@lru_cache(maxsize=1)
def helpers():
 out={}
 for name,entry,n in(('func_150ADA20',g.RNG,18),('func_150ADA68',g.RF,25),('func_151303BC',g.FACTORY,12),('func_15130374',WRAP,18),('func_15130280',CORE,61),('memcpy',g.COPY,11)):
  b=(r.O/('original-'+name+'.bin')).read_bytes();assert len(b)==4*n;out.update({entry+4*i:w for i,w in enumerate(struct.unpack('>%dI'%n,b))})
 return out
class Connected(g.Machine):
 def __init__(self,words,c,dispatch,lifetime,flags):
  self.allocations=0;self.descriptors=[];self.copies=[];self.deleted=0;self.home=g.STACK+c.phase-(24 if dispatch else 0)
  initial=g.fixture(c);g.put(initial,g.OWNER+0xD,flags,1);g.put(initial,g.OWNER+0xE,lifetime,2);g.put(initial,g.OWNER+0x10,255,1);g.put(initial,g.OWNER+0x11,12,1);g.put(initial,TICKS,3);g.put(initial,TABLE+48,g.ENTRY)
  code=dict(helpers())
  if dispatch:
   code.update({g.ENTRY+4*i:w for i,w in enumerate(words)});entry=DISPATCH;body=struct.unpack('>45I',(r.O/'original-func_15149264.bin').read_bytes())
  else:entry=g.ENTRY;body=words
  super().__init__(body,c,initial,entry=entry,connected=code,home=self.home)
  self.initial=dict(initial)
 def record_call(self,t):
  assert t in ARITY,hex(t);a=tuple(map(g.u32,self.arguments(ARITY[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
  if t==g.ENTRY:assert a==(g.OWNER,)
  if t==g.FACTORY:assert a==(self.home-116,2,40);self.descriptors.append(g.data(self.memory,a[0],112))
  if t==WRAP:assert a==(self.home-116,2,40,255,0)
  if t==CORE:assert a==(self.home-116,2,0,40,255,0)
  if t==ALLOC:assert a==(0x47,0,208,1,255,1)
  if t==g.COPY:
   assert a[2]in(40,112)
   assert a==(g.OUTPUT+0x10,self.home-116,112)if a[2]==112 else a==(g.OUTPUT+0xA8,self.home-156,40)
   self.copies.append((a,g.data(self.memory,a[1],a[2])))
  if t==DELETE:assert a==(g.OWNER,)
 def hook(self,t):
  assert t in(ALLOC,DELETE),hex(t)
  if t==ALLOC:value=g.OUTPUT if self.c.allocated>>self.allocations&1 else 0;self.allocations+=1
  else:self.deleted+=1;value=0
  for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
  for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xA5000000+j
  self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=value
def main():
 target_packet.prepare()
 programs=g.streams();seen=set();cases=executions=0
 for acc,pattern,allocated,dispatch,life_flags,phase in itertools.product((g.bits(1.),0x3F800001,g.bits(2.),g.bits(3.75)),(0,127),(0,15,5),(False,True),((10,0),(10,1),(-1,1)),(0,8)):
  lifetime,flags=life_flags;c=g.Case(seed=pattern,allocated=allocated,accumulator=acc,rate=0,phase=phase,real_rng=1);states=[]
  for label,words in programs:
   m=Connected(words,c,dispatch,lifetime,flags);m.run();seen.update(m.visits&set(helpers()))
   initial=dict(m.initial)
   if dispatch and flags&1:g.put(initial,g.OWNER+0xE,lifetime-3,2)
   wanted,s=g.reference(initial,c,m.home)
   expectedD=[x[0]for(t,a),x in zip(s.calls,s.obs)if t==g.FACTORY];expectedP=[x[1]for(t,a),x in zip(s.calls,s.obs)if t==g.COPY]
   assert m.descriptors==expectedD,(label,'descriptors',acc)
   assert [b for a,b in m.copies if a[2]==40]==expectedP,(label,'payloads',acc)
   last=next((i for i in reversed(range(s.factories))if allocated>>i&1),None)
   if last is not None:
    for i,v in enumerate(expectedD[last]):wanted[g.OUTPUT+0x10+i]=v
    g.put(wanted,g.OUTPUT+0x9C,0,1)
   assert g.public(m.memory)==g.public(wanted),(label,'public state',acc)
   assert m.allocations==s.factories and m.deleted==int(dispatch and lifetime-(3 if flags&1 else 0)<0)
   calls=[t for t,a in m.calls];assert calls.count(g.FACTORY)==calls.count(WRAP)==calls.count(CORE)==s.factories
   seed=0x123456789ABCDEF0^c.seed
   steps=2+13*s.factories if s.factories else 0
   for i in range(steps):seed=g.next_seed(seed)
   assert g.read(m.memory,g.SEED,8)==seed==g.read(wanted,g.SEED,8)
   states.append((g.public(m.memory),m.calls,m.descriptors,m.copies));executions+=1
  assert states.count(states[0])==4,('Connected streams differ',acc,allocated,dispatch,life_flags)
  cases+=1
 missing=set(helpers())-seen
 expected_missing=set(range(0x151302BC,0x151302D4,4))|set(range(0x15130328,0x15130360,4))
 assert missing==expected_missing,[hex(p)for p in sorted(missing)]
 q=dict(function=r.FN,cases=cases,executions=executions,original_helper_words=len(helpers()),helper_words_visited=len(seen),unvisited_helper_addresses=[hex(p)for p in sorted(missing)],unvisited_scope='Six unused mode0/mode1/default allocation setup words and fourteen optional non-NULL matrix-copy words',original_dispatcher_words=45,callback_index12_same_struct260_pointer_and_ignored_return_checked=True,expiry_decrement_and_terminal_delete_checked=True,original_memcpy_read_only_source_no_retention_and_full112_descriptor_copy_checked=True,payload40_destination_A8_and_factory208_byte_allocation_checked=True,independent_real_RNG_seed_formula_2_plus_13_per_emission_checked=True,all_four_streams_equal=True,source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-burst-connected.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
