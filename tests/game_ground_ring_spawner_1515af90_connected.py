"""Connect original RNG, sine, allocation wrappers, memcpy and direct caller."""
import itertools,json,struct
from functools import lru_cache
from dataclasses import replace
from tools.experiments import game_ground_ring_spawner_1515af90_compile as r
from tools.experiments import game_ground_ring_spawner_1515af90_packet as target_packet
from tools.tests import game_ground_ring_spawner_1515af90_guest as g
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
FACTORY,ALLOC,ZERO,WRAPPER=0x15149130,0x15167A68,0x100226F0,0x1515BA1C
ARITY={FACTORY:9,ALLOC:6,ZERO:2,WRAPPER:1,g.ENTRY:1}
@lru_cache(maxsize=None)
def original(entry,n):
 rom=(r.R/'conker/conker.us.bin').read_bytes();off=entry-0x10000000 if entry<0x15000000 else 0x2D4B0+entry-0x15000000
 return struct.unpack_from('>%dI'%n,rom,off)
def helper_code(full):
 pairs=[(g.RNG,18),(g.RF,25),(g.SIN,27),(g.COPY,11)]
 if full:pairs.extend(((g.CREATE,28),(FACTORY,49)))
 return {entry+4*i:w for entry,n in pairs for i,w in enumerate(original(entry,n))}
class Connected(g.Machine):
 def __init__(self,words,c,full=False,wrapper=False):
  code=helper_code(full);self.full=full;self.expected_allocations=0
  if wrapper:code.update({g.ENTRY+4*i:w for i,w in enumerate(words)});body=original(WRAPPER,11);entry=WRAPPER
  else:body=words;entry=g.ENTRY
  g.Machine.__init__(self,body,c,entry=entry,connected=code);self.extra=[]
 def record_call(self,t):
  if t in ARITY:
   a=tuple(map(g.u32,self.arguments(ARITY[t])));self.calls.append((t,a));self.extra.append((t,a))
   if t==ALLOC:assert a==(35,0,64,1,255,1);self.expected_allocations+=1
   elif t==ZERO:assert a==(g.OUTPUT+20,16)
   elif t==FACTORY:
    assert a[1:]==(0xFFFFFFFF,12,0xFFFFFFFF,1,7,24,255,0)
   return
  super().record_call(t)
  if t in self.code:
   self.service.m=dict(self.memory);self.service.invoke(t,self.calls[-1][1]);self.snapshots.append(self.service.obs[-1])
 def hook(self,t):
  if t in(ALLOC,ZERO):
   if t==ZERO:
    for i in range(16):self.memory[g.OUTPUT+20+i]=0
    value=0
   else:value=g.OUTPUT if self.c.allocated else 0
   for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
   for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
   self.f[:20]=[0xA5000000+i for i in range(20)];self.r[2]=value
  else:self.service.m=self.memory;super().hook(t)
def main():
 target_packet.prepare()
 programs=g.streams();seen=set();cases=executions=0;wrappers=0
 valid_seeds=[i for i in range(256)if g.next_seed((0x123456789ABCDEF0^i))&15==0]
 assert valid_seeds
 selected=valid_seeds[:6]+[i for i in range(4)if i not in valid_seeds]
 for seed,hit1,hit2,allocated,full,wrapper in itertools.product(selected,(0,1),(0,1),(0,1),(False,True),(False,True)):
  c=g.Case(slot=(seed&3),seed=seed,real_rng=1,hit1=hit1,hit2=hit2,allocated=allocated)
  initial=g.fixture(c);wanted,service=g.reference(initial,c,home=g.STACK-(24 if wrapper else 0));states=[]
  for label,words in programs:
   m=Connected(words,c,full=full,wrapper=wrapper);m.run();seen.update(m.visits&set(helper_code(full)))
   top=[call for call in m.calls if call[0]not in ARITY]
   assert top==service.calls,(label,seed,top,service.calls)
   assert m.snapshots==service.obs,(label,seed,'snapshots')
   assert g.read(m.memory,g.SEED,8)==g.read(wanted,g.SEED,8)
   assert g.data(m.memory,g.OUTPUT+40,24)==g.data(wanted,g.OUTPUT+40,24)
   filtered=lambda memory:{p:v for p,v in g.public(memory).items()if not g.OUTPUT<=p<g.OUTPUT+40}
   assert filtered(m.memory)==filtered(wanted)
   states.append((g.public(m.memory),m.calls,m.snapshots));executions+=1
  assert states.count(states[0])==len(states)
  cases+=1;wrappers+=wrapper
 # Every byte angle reaches the original sine's exact reflection/sign branches.
 sinwords=original(g.SIN,27);sinseen=set()
 for a in range(256):
  c=g.Case();mem=g.fixture(c);m=g.Machine(sinwords,c,mem,entry=g.SIN,arguments=(0xABCD0000|a,));m.run();assert m.f[0]==g.sine(mem,a);sinseen.update(m.visits)
 assert len(sinseen)==27
 seen.update(sinseen);missing=sorted(set(helper_code(True))-seen)
 assert all(FACTORY<=p<FACTORY+196 for p in missing),missing
 q=dict(function=r.FN,cases=cases,executions=executions,wrapper_cases=wrappers,original_connected_helper_words=len(helper_code(True)),connected_helper_words_visited=len(seen),unvisited_original_helper_addresses=[hex(p)for p in missing],unvisited_scope="Only alternative factory priority path excluded by fixed enabled=1 ABI",original_wrapper_words=11,original_sine_angle_cases=256,original_sine_all27_words=True,independent_RNG_seed_final_payload_and_all_top_level_calls_checked=True,allocation_wrapper_core_ABI_checked=True,allocator_and_bzero_and_collision_services_still_modeled=True,source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-ground-connected.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
