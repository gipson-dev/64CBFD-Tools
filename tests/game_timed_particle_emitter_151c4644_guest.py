"""Original/raw/both-padder MIPS execution, callbacks, aliases and fault prefixes."""
from dataclasses import replace
from functools import lru_cache
import json,struct
from tools.experiments import game_timed_particle_emitter_151c4644_match as p
from tools.tests import game_timed_particle_emitter_151c4644_reference as ref
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.experiments.game_preset_pointer_selector_1519003c_match import bound_blob
class GuestBreak(Exception):pass
class Machine(FactoryOracle):
 def __init__(self,words,memory,c,entry=ref.ENTRY,connected=None):
  super().__init__(words,memory,c,entry=entry,arguments=(ref.ACTOR,),connected=connected);self.fi=self.ii=self.ordinal=0;self.target_home=ref.STACK+c.phase;self.packet_observations=[]
 def execute(self,w):
  op,fn=w>>26,w&63
  if op==0 and fn==27 and self.r[w>>16&31]==0:self.hi=self.r[w>>21&31];self.lo=0xffffffff;self.r[0]=0;return
  if op==0 and fn==13:raise GuestBreak((w>>6&0xfffff,self.current_pc))
  return super().execute(w)
 def record_call(self,target):
  counts={ref.FLOAT:0,ref.INTEGER:0,ref.FACTORY:9,ref.COPY:3,ref.ENTRY:1}
  assert target in counts,hex(target);args=tuple(map(ref.U,self.arguments(counts[target])));self.calls.append((target,args));self.events.append(('CALL',target,args))
  if target==ref.ENTRY:self.target_home=self.r[29]
  if target==ref.COPY:self.packet_observations.append(bytes(self.memory[args[1]+i]for i in range(args[2])))
 def hook(self,target):
  c=self.case;v=ref.params(c);args=self.calls[-1][1];actor,created,_=ref.context(c);self.ordinal+=1;ref.put(self.memory,ref.MARK,self.ordinal);float_value=None
  if target==ref.FLOAT:float_value=v['floats'][self.fi];self.fi+=1;value=0xdeadc0de
  elif target==ref.INTEGER:value=v['integers'][self.ii];self.ii+=1
  elif target==ref.FACTORY:ref.mutate(self.memory,c,'factory');value=created if c.outcome else 0
  else:
   assert target==ref.COPY and args[2]==68
   # The real helper is a byte-copy routine. This nonoverlapping stack-source
   # domain uses exactly its byte snapshot; caller/output aliases remain backed.
   blob=bytes(self.memory[args[1]+i]for i in range(args[2]))
   for i,byte in enumerate(blob):self.memory[args[0]+i]=byte
   ref.mutate(self.memory,c,'copy');value=args[0]
  for i in range(9 if target==ref.FACTORY else 4):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for register in (1,2,3,*range(4,16),24,25):self.r[register]=0xa5000000+register
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=ref.U(value)
  if float_value is not None:self.f[0]=float_value
@lru_cache(None)
def words(name):
 raw,refs=p.payload(p.O/name,p.FN);syms={n:int(n.rsplit('_',1)[1],16)if n.startswith(('D_','func_'))else ref.COPY for values in refs.values()for _,n in values};assert syms.get('memcpy')==ref.COPY
 return bound_blob(raw,refs,syms)
def run(name,c,cut=None,caller=False):
 connected=None;entry=ref.ENTRY;code=words(name)
 if caller:
  entry=0x15149264;connected=dict(zip(range(ref.ENTRY,ref.ENTRY+476,4),code));code=list(struct.unpack('>45I',(p.O/'original-callback-15149264.bin').read_bytes()))
 m=Machine(code,ref.fixture(c),c,entry=entry,connected=connected);m.cut=cut;fault=None
 try:m.run()
 except GuestBreak as e:fault=('break',e.args)
 except AccessBoundary:fault=('access',m.all_accesses)
 return m,fault
def snapshot(m,fault):return m.memory,m.r,m.f,m.calls,m.packet_observations,m.trace,m.hi,m.lo,fault
def main():
 names=('original-target.o','selected-owner.o','selected-generated.o','selected-generic.o');count=0;visited=set();calls=0;ordinary=0;alias_count=0;breaks=0
 corpus=[replace(c,phase=phase)for c in ref.cases()for phase in (0,8)]
 corpus.extend(ref.Case(seed=2+6*i,alias=alias,outcome=1,phase=phase)for i in range(12)for alias in range(1,6)for phase in (0,8))
 corpus.extend(ref.Case(seed=2,zero=zero,outcome=outcome,phase=phase)for zero in (1,2)for outcome in (0,1)for phase in (0,8))
 for c in corpus:
  initial=ref.fixture(c);expected,call_list,packets,fault_kind=ref.reference(initial,c);states=[]
  for name in names:
   m,fault=run(name,c);count+=1;visited|=m.visits;states.append(snapshot(m,fault));assert ref.public(m.memory)==ref.public(expected),(c,name,'RAM')
   assert m.calls==call_list and m.packet_observations==packets,(c,name,'calls/packet')
   assert (fault is not None)==(fault_kind is not None),(c,name,fault,fault_kind)
   # GNU's `break 7` stores 7 in the upper ten bits of the 20-bit code field.
   if fault_kind:assert fault[0]=='break' and fault[1][0][0]==7<<10,(c,name,fault)
   else:
    assert m.r[29]==ref.STACK+c.phase
    for reg in (*range(16,24),30,31):assert m.r[reg]==m.before[reg],(c,name,reg)
  assert all(s==states[0]for s in states[1:]);calls+=len(call_list);ordinary+=not c.alias;alias_count+=bool(c.alias);breaks+=bool(fault_kind)
 prefix_count=0
 for seed,outcome in ((2,1),(0,0),(31,1)):
  c=ref.Case(seed=seed,outcome=outcome);base,_=run(names[0],c)
  for cut in range(base.all_accesses+1):
   states=[snapshot(*run(name,c,cut))for name in names];assert all(s==states[0]for s in states[1:]);prefix_count+=1
 caller_cases=0;caller_visits=set()
 for seed,outcome,phase in __import__('itertools').product(range(32),(0,1),(0,8)):
  c=ref.Case(seed=seed,outcome=outcome,phase=phase);states=[]
  for name in names:
   m,fault=run(name,c,caller=True);assert fault is None
   expected,call_list,packets,fault_kind=ref.reference(ref.fixture(c),c,home=m.target_home)
   assert fault_kind is None and m.calls==[(ref.ENTRY,(ref.ACTOR,))]+call_list
   assert m.packet_observations==packets and ref.public(m.memory)==ref.public(expected)
   assert m.r[29]==ref.STACK+c.phase
   for reg in (*range(16,24),30,31):assert m.r[reg]==m.before[reg]
   caller_visits|=m.visits;states.append(snapshot(m,fault))
  assert all(s==states[0]for s in states[1:]);caller_cases+=1
 target_visits={va for va in visited if ref.ENTRY<=va<ref.ENTRY+476};assert len(target_visits)==119,len(target_visits)
 report=dict(function=p.FN,cases=len(corpus),executions=count,all119_words_reached=True,full_RAM_registers_calls_packet_and_access_traces_identical=True,independent_reference_public_RAM_and_calls=True,alias_cases=alias_count,software_divide_zero_break_cases=breaks,literal_access_prefix_quadruples=prefix_count,original_callback_cases=caller_cases,original_callback_executions=4*caller_cases,callback_input_and_ignored_return_qualified=True,callback_parent_words_visited=len({v for v in caller_visits if 0x15149264<=v<0x15149318}),complete_parent_all_branches_not_claimed=True,RNG_services_modify_only_own_state_not_input_payload=True,constructor_and_copy_input_mutations=True,all_services_clobber_caller_saved_GPR_FPR_HILO_and_argument_homes=True,native_or_hardware_FCSR_and_cycle_timing_not_claimed=True,source_installed=p.SOURCE_INSTALLED,matching_credit=0)
 (p.O/'guest-qualification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
