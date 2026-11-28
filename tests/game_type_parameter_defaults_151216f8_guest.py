"""Original type defaults, raw normal completion, normalized precise access faults."""
from pathlib import Path
from tools.experiments import game_type_parameter_defaults_151216f8_packet as target_packet
from dataclasses import dataclass
import itertools,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.tests.game_secondary_angle_motion_150ea944_guest import CFG
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
ENTRY=0x151216f8;FN='func_151216F8';GLOBAL=0x800be9f0
@dataclass(frozen=True)
class Case:
 type:int=2;global_value:int=0;flags:int=0x12345678;seed:int=0;phase:int=0;realm:int=0;alias:int=-1
def owner(c):return GLOBAL-c.alias if c.alias>=0 else(0x30000,0x80040000,0xfffc8000)[c.realm]
def fixture(c):
 a=owner(c);m={STACK+i:(i*17+c.seed*13+0xa5)&255 for i in range(-1024,512)}
 m.update({a+i:(i*29+c.seed*13+0x5a)&255 for i in range(0x9a0)})
 m[a+0x23e]=c.type;put(m,a+0x84,c.flags);put(m,GLOBAL,c.global_value);return m
def reference(initial,c):
 m=dict(initial);a=owner(c);kind=m[a+0x23e]
 if kind==0:updates=((0x784,90.),(0x190,25.),(0x99c,0.))
 elif kind==0x34:updates=((0x190,80.),(0x784,350.))
 elif kind==0x3b and read(m,GLOBAL)in(0x41,0x3c):updates=((0x190,-12.),(0x99c,-28.),(0x784,106.))
 elif kind in(2,0xa,0x13):
  put(m,a+0x84,read(m,a+0x84)|0x80);updates=((0x190,10.),(0x784,135.),(0x99c,0.))
 elif kind==0x12 and read(m,GLOBAL)==0x3c:updates=((0x190,10.),(0x784,180.),(0x99c,0.))
 elif kind==0xf:updates=((0x190,10.),(0x784,480.),(0x99c,0.))
 elif kind==0x38:updates=((0x784,110.),(0x190,5.),(0x99c,0.))
 elif kind==0x15:updates=((0x784,110.),(0x190,25.),(0x99c,0.))
 else:updates=((0x190,5.),(0x784,75.),(0x99c,0.))
 for offset,value in updates:put(m,a+offset,struct.unpack('>I',struct.pack('>f',value))[0])
 return m
def corpus():
 rows=[];globals=(0,0x3b,0x3c,0x3d,0x40,0x41,0x42,0x80000000,0xffffffff);flags=(0,0x80,0x12345678,0xffffffff)
 for kind,g in itertools.product(range(256),globals):
  i=len(rows);rows.append(Case(kind,g,flags[i%4],i&255,8*(i&1),i%3))
 for kind,g,flag in itertools.product((0,2,0xa,0x13,0x34,0x3b,0x12,0xf,0x38,0x15,1,255),(0,0x3c,0x41),flags):
  i=len(rows);rows.append(Case(kind,g,flag,i&255,8*(i&1),i%3))
 for offset,g,kind in itertools.product((0x190,0x784,0x99c,0x84,0x23c),(0,0x3c,0x41),(2,0x12,0x3b,0x34)):
  rows.append(Case(kind,g,0x12345678,alias=offset))
 return rows
def public(m):return{a:v for a,v in m.items()if not STACK-1024<=a<STACK+512}
class Oracle(FactoryOracle):
 def __init__(self,words,c,initial=None,entry=ENTRY,connected=None,arguments=None):
  super().__init__(words,fixture(c)if initial is None else initial,c,entry=entry,arguments=(owner(c),)if arguments is None else arguments,connected=connected)
  self.before=self.r[:];self.before_f=self.f[:];self.fcsr=0x1000000;self.condition=False
 def execute(self,w):
  prior=self.own_instruction;self.own_instruction=True
  try:return super().execute(w)
  finally:self.own_instruction=prior
 def record_call(self,t):raise AssertionError(('unexpected leaf call',hex(t)))
def streams():
 out=[]
 for label,path in(('retail','original-target.o'),('raw','selected-owner.o'),('generic','qualified-owner/selected-generic.o'),('generated','qualified-owner/selected-generated.o')):
  blob,refs=payload(O/path,FN);out.append((label,bound_blob(blob,refs,{'D_800BE9F0':GLOBAL})))
 assert out[0][1]==out[2][1]==out[3][1]
 raw=out[1][1][:];raw[38],raw[39]=raw[39],raw[38];assert raw==out[0][1];return out
def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.fcsr,m.condition,m.calls,m.events,m.trace,m.current_pc,m.delay_of,m.all_accesses
def main():
 target_packet.prepare()
 routes=streams();words=routes[0][1];reachable=CFG(words);seen=set();cases=corpus();faults=0
 for i,c in enumerate(cases):
  initial=fixture(c);wanted=reference(initial,c);models=[Oracle(ws,c,initial).run()for _,ws in routes]
  for(label,_),m in zip(routes,models):
   assert public(m.memory)==public(wanted),('reference',i,c,label)
   assert m.r[16:24]==m.before[16:24]and m.r[28:]==m.before[28:]and m.f[20:]==m.before_f[20:]and not m.calls
   seen.update(m.visits)
  assert all(state(m)==state(models[0])for m in models[1:]),('normal state',i,c)
 # Fault comparisons deliberately use retail and both normalized streams.
 # The independent raw schedule has a different F18 value at the flag-load cut.
 fault_cases=[Case(k,g)for k,g in((0,0),(2,0),(0xa,0),(0x13,0),(0x34,0),(0x3b,0x3c),(0x3b,0x41),(0x3b,0),(0x12,0x3c),(0x12,0),(0xf,0),(0x38,0),(0x15,0),(255,0))]
 normalized=[routes[i]for i in(0,2,3)]
 for c in fault_cases:
  total=Oracle(words,c).run().all_accesses
  for cut in range(total):
   stopped=[]
   for _,ws in normalized:
    m=Oracle(ws,c);m.cut=cut
    try:m.run()
    except AccessBoundary:pass
    else:raise AssertionError('access cut did not fire')
    stopped.append(m)
   assert all(state(m)==state(stopped[0])for m in stopped[1:]);faults+=1
 counter=[]
 for i in(0,1):
  m=Oracle(routes[i][1],Case(2));m.cut=1
  try:m.run()
  except AccessBoundary:pass
  else:raise AssertionError('flag-load fault missing')
  counter.append(m)
 assert counter[0].memory==counter[1].memory and counter[0].f[18]!=counter[1].f[18]
 visited={(pc-ENTRY)//4 for pc in seen if ENTRY<=pc<ENTRY+460};assert visited==reachable,(sorted(reachable-visited),sorted(visited-reachable))
 controls={}
 for label,at,value in(('wrong-type',4,words[4]^1),('wrong-flag',43,(words[43]&0xffff0000)|0x40),('wrong-value',8,words[8]^1)):
  bad=words[:];bad[at]=value
  for c in cases:
   if public(Oracle(bad,c).run().memory)!=public(reference(fixture(c),c)):controls[label]=at;break
  else:raise AssertionError(('ineffective guest control',label))
 q=dict(cases=len(cases),streams=4,executions=4*len(cases),retail_words=115,reachable_words=len(reachable),unreachable_word_indices=sorted(set(range(115))-reachable),all_CFG_reachable_words_executed=True,
  literal_normal_completion_state_equal=True,normalized_access_fault_triples=faults,normalized_literal_fault_states_equal=True,raw_fault_full_state_parity_claimed=False,raw_flag_load_fault_F18_difference_observed=True,
  sparse_pointer_domains=3,stack_phases=2,all_type_bytes=True,global_boundaries=9,guest_only_global_alias_cases=sum(c.alias>=0 for c in cases),effective_semantic_controls=controls,
  floating_exception_flags_emulated=False,portable_C_fault_semantics_claimed=False,source_installed=target_packet.installed(),matching_credit=0)
 (O/'guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
