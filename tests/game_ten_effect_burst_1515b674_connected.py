"""Connect retail RNG, selector, all callbacks, descriptor factory, copy and wrapper.

Allocator and selector query remain bounded services; this is ordinary valid
storage execution with immutable literals and callback data, not runtime play.
"""
import csv,itertools,json,struct
from functools import lru_cache
from tools.tests import game_ten_effect_burst_1515b674_guest as g
from tools.experiments import game_ten_effect_burst_1515b674_compile as r
from tools.experiments import game_ten_effect_burst_1515b674_packet as target_packet
from tools.experiments.game_actor_classifier_candidates import sections
ALLOC,QUERY,WRAPPER=0x15167A68,0x150A29C8,0x1515BA54
GATE,INDEX=0x800BE9F0,0x800E0A10
ARITY=dict(g.ARITY);ARITY.update({ALLOC:6,QUERY:2,WRAPPER:1})
@lru_cache(maxsize=None)
def original(entry,n):
 rom=(r.R/'conker/conker.us.bin').read_bytes();off=entry-0x10000000 if entry<0x15000000 else 0x2D4B0+entry-0x15000000
 return struct.unpack_from('>%dI'%n,rom,off)
@lru_cache(maxsize=1)
def helpers():
 layout=list(csv.DictReader((r.B/'conker/retail_layout.us.txt').read_text().splitlines()));code={}
 for entry in(g.RNG,g.RF,g.SELECT,g.FACTORY,g.COPY,*set(g.CALLBACKS)):
  known={g.RNG:18,g.RF:25,g.SELECT:19,g.FACTORY:54,g.COPY:11}
  if entry in known:n=known[entry]
  else:
   row=next(x for x in layout if int(x['address'],0)==entry);n=(int(row['end'],0)-entry)//4
  code.update({entry+4*i:w for i,w in enumerate(original(entry,n))})
 return code
def memory(c,gate):
 m=g.fixture(c);base,blob=sections(r.B/'conker/build/conker.us.elf')['.game_data']
 # Twelve callback value tables plus the thirteen adjacent function pointers.
 for start,end in((g.TABLE,g.TABLE+52),(0x800AB350,0x800AB3E8)):
  assert base<=start<end<=base+len(blob)
  m.update({p:blob[p-base]for p in range(start,end)})
 assert tuple(g.read(m,g.TABLE+4*i)for i in range(13))==g.CALLBACKS
 put=g.put;put(m,GATE,gate[0],4);put(m,INDEX,c.selector,1)
 return m
class Connected(g.Machine):
 def __init__(self,words,c,gate,wrapper=False):
  self.selector_gate=gate;self.allocations=0;self.observations=[];code=dict(helpers());self.home=g.STACK+c.phase-(24 if wrapper else 0)
  if wrapper:code.update({g.ENTRY+4*i:w for i,w in enumerate(words)});body=original(WRAPPER,11);entry=WRAPPER
  else:body=words;entry=g.ENTRY
  super().__init__(body,c,memory(c,gate),entry=entry,connected=code,home=self.home)
 def record_call(self,t):
  assert t in ARITY,hex(t);a=tuple(map(g.u32,self.arguments(ARITY[t])));self.calls.append((t,a))
  if t==g.FACTORY:
   assert a==(self.home-92,2,0,0,24,255,1);self.observations.append(('descriptor',g.data(self.memory,a[0],88)))
  if t==g.COPY:
   assert a[2]in(24,88);self.observations.append(('copy',a,g.data(self.memory,a[1],a[2])))
  if t==ALLOC:assert a==(0x57 if g.read(self.memory,self.home-92+0x14,2)&0x20 else 0x5D,1,136,1,255,1)
  if t==QUERY:assert a==(0,0x1C)
 def hook(self,t):
  assert t in(ALLOC,QUERY),hex(t)
  if t==ALLOC:value=g.OUTPUT if self.c.allocated>>self.allocations&1 else 0;self.allocations+=1
  else:value=self.selector_gate[1]
  for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
  for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xA5000000+j
  self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=value
def main():
 target_packet.prepare()
 programs=g.streams();cases=executions=0;seen=set();callback_seen=set();seedchecks=0
 for selector,gate,allocated,wrapper in itertools.product(range(13),((1,0),(0,0),(0,1)),(0,1023),(False,True)):
  c=g.Case(slot=0xABCD8001 if selector&1 else 7,seed=selector+37,selector=selector,allocated=allocated,phase=(selector&1)*8,real_rng=1);states=[]
  for label,words in programs:
   m=Connected(words,c,gate,wrapper);m.run();seen.update(m.visits&set(helpers()));calls=[t for t,a in m.calls];callback_seen.update(t for t in calls if t in g.CALLBACKS)
   assert m.allocations==10 and calls.count(g.FACTORY)==10 and calls.count(g.RF)==60 and calls.count(g.SELECT)==10
   # RF calls RI once; each variable callback advances RI except constant callback10.
   callback=0x151D9AC0 if gate==(0,0)else g.CALLBACKS[selector]
   assert sum(calls.count(t)for t in set(g.CALLBACKS))==10 and calls.count(callback)==10
   steps=101+(0 if callback==0x151D9AC0 else 10);seed=(0x123456789ABCDEF0^c.seed)&((1<<64)-1)
   for _ in range(steps):seed=g.next_seed(seed)
   assert g.read(m.memory,g.SEED,8)==seed;seedchecks+=1
   spans={0x151D97A8:(0x800AB350,7),0x151D9820:(0x800AB36C,3),0x151D9878:(0x800AB378,3),0x151D98D0:(0x800AB384,2),0x151D9918:(0x800AB38C,2),0x151D9960:(0x800AB394,5),0x151D99C8:(0x800AB3A8,3),0x151D9A20:(0x800AB3B4,2),0x151D9A68:(0x800AB3BC,3),0x151D9AC0:(0x800AB3C8,1),0x151D9ADC:(0x800AB3CC,3),0x151D9B34:(0x800AB3D8,4)}
   expected_seed=g.next_seed(0x123456789ABCDEF0^c.seed);flags=25;descriptors=[x[1]for x in m.observations if x[0]=='descriptor'];payloads=[x[2]for x in m.observations if x[0]=='copy'and x[1][2]==24]
   for iteration,d in enumerate(descriptors):
    samples=[]
    for j in range(6):expected_seed=g.next_seed(expected_seed);samples.append(g.fp(g.bits(float(expected_seed&65535)),g.read(m.memory,g.SCALE),'mul'))
    base,count=spans[callback]
    if count>1:expected_seed=g.next_seed(expected_seed);index=(expected_seed&0xFFFFFFFF)%count
    else:index=0
    assert d[0x10]==g.read(m.memory,base+4*index)&255
    ints=[]
    for j in range(4):expected_seed=g.next_seed(expected_seed);ints.append(expected_seed&0xFFFFFFFF)
    flags|=(2 if ints[2]&1 else 0)|(4 if ints[3]&1 else 0)
    assert int.from_bytes(d[0x12:0x14],'big')==ints[0]%51+50 and d[0x1E]==ints[1]%101+100 and int.from_bytes(d[0x14:0x16],'big')==flags
    scale=g.fp(g.fp(g.fp(samples[2],g.bits(1579.),'mul'),g.bits(489.),'add'),g.bits(.01),'mul')
    xy=(g.fp(g.fp(samples[4],g.bits(200.),'mul'),g.bits(-100.),'add'),g.fp(g.fp(samples[5],g.bits(148.),'mul'),g.bits(-100.),'add'),scale,scale)
    assert struct.unpack('>4I',d[:16])==xy
    if allocated:
     p=payloads[iteration];assert int.from_bytes(p[:2],'big')==c.slot&65535
     assert struct.unpack('>4I',p[4:20])==(g.fp(g.fp(g.fp(samples[0],g.bits(105.),'mul'),g.bits(105.),'add'),g.bits(.001),'mul'),g.fp(g.fp(samples[1],g.bits(3008.),'mul'),g.bits(.001),'mul'),scale,g.fp(g.fp(g.fp(samples[3],g.bits(301.),'mul'),g.bits(94.),'add'),g.bits(.01),'mul'))
   assert expected_seed==seed
   if allocated:
    assert m.memory[g.OUTPUT+0x68]&255==2
    assert g.data(m.memory,g.OUTPUT+0x70,24)==g.data(m.memory,m.home-120,24)
    # Factory memcpy copies the full descriptor, followed by its callback byte.
    assert g.data(m.memory,g.OUTPUT+0x10,88)==g.data(m.memory,m.home-92,88)
   states.append((g.public(m.memory),m.calls,m.observations));executions+=1
  assert states.count(states[0])==4,('Connected stream difference',selector,gate,allocated,wrapper)
  cases+=1
 assert callback_seen==set(g.CALLBACKS)
 missing=set(helpers())-seen;assert missing==set(range(0x151554A8,0x151554E0,4))|{0x151554F4,0x151554F8}
 q=dict(function=r.FN,cases=cases,executions=executions,independent_final_RNG_seed_checks=seedchecks,independent_callback_values_RNG_durations_opacity_sticky_flags_and_all_computed_float_fields_checked=True,all12_unique_callbacks_and13_table_entries_executed=True,original_connected_helper_words=len(helpers()),helper_words_visited=len(seen),unvisited_helper_addresses=[hex(p)for p in sorted(missing)],unvisited_scope='Fixed NULL pair skips fourteen geometry words; initial flags25 skips two alternate allocation-kind words',original_wrapper_words=11,descriptor_factory_full88_byte_copy_and24_byte_payload_checked=True,fixed_NULL_pair_skips_geometry_branch=True,all_four_connected_stream_states_calls_and_observations_equal=True,allocator_and_selector_query_remain_bounded=True,source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-burst-connected.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
