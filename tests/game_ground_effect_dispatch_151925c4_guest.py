from tools.experiments import game_ground_effect_dispatch_151925c4_packet as target_packet
"""Independent preset protocol, actual93-word constructor and full fault states."""
from dataclasses import replace
import itertools,json,struct
from tools.experiments import game_ground_effect_dispatch_151925c4_compile as m
from tools.tests import game_owner_ground_effect_15191be0_guest as g
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from functools import lru_cache
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
O=m.O;R=m.R;ENTRY=0x151925C4;CTOR=0x15191BE0;STACK=g.STACK;put,read,u32=g.put,g.read,g.u32
@lru_cache(maxsize=1)
def original_ctor():
 rom=(R/'conker/conker.us.bin').read_bytes();raw=rom[0x1bf090:0x1bf204];elf=(m.B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(elf,CTOR,len(raw));assert elf[at:at+len(raw)]==raw;return list(struct.unpack('>93I',raw))
@lru_cache(maxsize=1)
def original_tables():
 data=(O/'original-tables.bin').read_bytes();assert m.hashlib.sha256(data).hexdigest()==json.loads((O/'caller-census.json').read_bytes())['table_sha256'];return{0x800a8030+i:b for i,b in enumerate(data)}
def fixture(c,tag):
 mem=g.fixture(c);mem.update(original_tables());mem[g.OWNER+4]=tag;return mem
def packet(mem,owner,life,priority,context):
 if not owner:return None
 tag=mem[owner+4];index=0 if tag<=4 else{16:1,88:2,121:3}.get(tag,-1)
 if index<0:return None
 w=lambda p:read(mem,p+4*index)
 return tuple(map(u32,(owner,0x800a8030+12*index,mem[0x800a8060+index],w(0x800a8064),w(0x800a8074),g.s16(life),w(0x800a8084),w(0x800a8094),g.s16(read(mem,0x800a80a4+2*index,2)),g.s16(read(mem,0x800a80ac+2*index,2)),100,155,w(0x800a80b4),w(0x800a80c4),w(0x800a80d4),mem[0x800a80e4+index],priority&255,context)))
class Machine(g.Machine):
 def __init__(self,words,c,mem,arguments=None,entry=ENTRY,extra=None,home=None):
  self.c=c;self.observations=[];self.entries=[];self.expected=None
  code=dict(zip(range(CTOR,CTOR+372,4),original_ctor()));code.update(extra or{})
  FactoryOracle.__init__(self,words,mem,c,entry=entry,arguments=(0 if c.null else g.OWNER,u32(c.life),u32(c.priority),0x13579bdf)if arguments is None else arguments,s=g.SYMS,connected=code);self.target_home=STACK+c.phase-80 if home is None else home;self.initial=dict(self.memory);self.before_f=self.f[:]
 def record_call(self,t):
  if t==CTOR:
   a=tuple(map(u32,self.arguments(18)));expected=packet(self.initial,0 if self.c.null else g.OWNER,self.c.life,self.c.priority,self.context)
   assert a==expected,('preset packet',a,expected);self.entries.append(a);self.expected=g.reference(dict(self.memory),self.c,arguments=a,home=self.r[29]);self.events.append(('TARGET',t,a))
  else:super().record_call(t)
 @property
 def context(self):return getattr(self,'context_value',0x13579bdf)
def state(x):return g.state(x),x.entries
def check(words,c,tag):
 mem=fixture(c,tag);x=Machine(words,c,mem).run();want=x.expected if x.expected is not None else(g.public(mem),[],0,[])
 actual=(g.public(x.memory),x.calls,x.r[2],x.observations)
 assert actual==want,('wrapper contract',c,tag,[a==b for a,b in zip(actual,want)],x.calls,want[1],x.target_home)
 assert len(x.entries)==int(packet(mem,0 if c.null else g.OWNER,c.life,c.priority,x.context)is not None)
 assert all(x.r[i]==x.before[i]for i in(*range(16,24),28,29,30,31))and x.f[20:]==x.before_f[20:];return x
def streams():
 result=[list(struct.unpack('>110I',(O/'original-function.bin').read_bytes()))]
 for n in('qualified-owner.o','replay-proposed-generic.o','replay-proposed-generated.o'):result.append(m.bound_blob(*m.payload(O/n,m.FN),m.symbol_table))
 assert all(x==result[0]for x in result);return result
def cases():
 for tag,setting,outcome,mutation,phase,null in itertools.product(range(256),(0,1),(0,1),(0,4),(0,8),(0,1)):
  yield g.Case(seed=tag,life=(-1,0xabcd8001)[setting],priority=(0xabcdff80,255)[setting],outcome=outcome,mutation=mutation,phase=phase,null=null),tag
def main():
 target_packet.prepare()
 programs=streams();seen=set();count=0
 for c,tag in cases():
  xs=[check(w,c,tag)for w in programs];assert all(state(x)==state(xs[0])for x in xs[1:]);seen.update(xs[0].visits);count+=1
  if count%2048==0:print(json.dumps(dict(qualified_guest_cases=count)),flush=True)
 assert set(range(ENTRY,ENTRY+440,4))-seen=={ENTRY+4*i for i in(9,40)}
 prefixes=0
 for c,tag in((g.Case(null=1),0),(g.Case(),5),(g.Case(),88),(g.Case(mutation=6,phase=8),121)):
  complete=check(programs[0],c,tag)
  for cut in range(complete.all_accesses):
   xs=[]
   for words in programs:
    x=Machine(words,c,fixture(c,tag));x.cut=cut
    try:x.run();raise RuntimeError('missing fired access cut')
    except g.AccessBoundary:xs.append(x)
   assert all(state(x)==state(xs[0])for x in xs[1:]);prefixes+=1
 controls=[]
 for label,offset,value in [('wrong-priority-delay',103,0xafa00040),('wrong-alpha',85,0x240c009a),('wrong-lifetime-home',79,0x87b90054),('wrong-channel-table',88,0x240600ff),('wrong-context-home',74,0x8faf0058)]:
  bad=programs[0][:];bad[offset]=value
  try:check(bad,g.Case(life=0xabcd8001),88);raise RuntimeError('ineffective '+label)
  except(AssertionError,KeyError):pass
  controls.append(label)
 q=dict(cases_per_stream=count,executions=count*4,streams=4,retail_words=110,natural_words=108,unreachable_duplicate_words=[9,40],all256_tag_bytes=True,all18_arguments_from_independent_original_tables=True,actual93_word_constructor_connected=True,lower_surface_factory_copy_contracts_reused=True,private_argument_homes_and_padding_literal=True,fault_prefix_quads=prefixes,saved_GPR_FPR_and_return_pointer=True,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0);(O/'replay-guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
