"""Literal original/raw/guarded guest execution and explicit public fault prefixes."""
from dataclasses import replace
from functools import lru_cache
import json,struct
from tools.tests import game_sine_particle_stream_151c4820_reference as ref
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.experiments.game_preset_pointer_selector_1519003c_match import bound_blob
class Machine(FactoryOracle):
 def __init__(self,words,memory,c,entry=ref.ENTRY,connected=None):
  super().__init__(words,memory,c,entry=entry,arguments=(ref.actor(c),),connected=connected);self.fi=self.ii=self.ordinal=self.factories=self.wraps=0;self.observations=[];self.target_home=ref.STACK+c.phase
 def record_call(self,target):
  if target in(ref.SINE,ref.WRAP):args=(self.f[12],)
  elif target==ref.POINT:args=(self.f[12],self.f[14],self.r[6],self.r[7])
  else:
   assert target in(ref.FLOAT,ref.INTEGER,ref.FACTORY,ref.ENTRY),hex(target);args=self.arguments(27 if target==ref.FACTORY else 1 if target==ref.ENTRY else 0)
  args=tuple(map(ref.U,args));self.calls.append((target,args));self.events.append(('CALL',target,args))
  if target==ref.ENTRY:self.target_home=self.r[29]
  if target==ref.FACTORY:self.observations.append((tuple(ref.read(self.memory,args[1]+4*i)for i in range(3)),tuple(ref.read(self.memory,args[0]+4*i)for i in range(3))))
 def hook(self,target):
  args=self.calls[-1][1];self.ordinal+=1;ref.put(self.memory,ref.MARK,self.ordinal);fp=None;value=0xdeadc0de
  if target==ref.SINE:fp=ref.sine(args[0])
  elif target==ref.POINT:
   for i,w in enumerate(ref.point(args)):ref.put(self.memory,args[3]+4*i,w)
  elif target==ref.FLOAT:fp=ref.floats(self.case,self.fi);self.fi+=1
  elif target==ref.INTEGER:value=ref.integers(self.case,self.ii);self.ii+=1
  elif target==ref.FACTORY:self.factories+=1;ref.mutate(self.memory,self.case,'factory',self.factories);value=0
  else:assert target==ref.WRAP;self.wraps+=1;ref.mutate(self.memory,self.case,'wrap',self.wraps);fp=ref.wrap(args[0])
  for i in range(27 if target==ref.FACTORY else 4):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
  self.f[:20]=[0xa5000000+i for i in range(20)];self.r[2]=ref.U(value);self.hi,self.lo=0xa5000010,0xa5000011
  if fp is not None:self.f[0]=fp
@lru_cache(None)
def words(name):
 from tools.experiments import game_sine_particle_stream_151c4820_match as p
 raw,refs=p.payload(p.O/name,p.FN);symbols={n:int(n.rsplit('_',1)[1],16)if n.startswith(('D_','func_'))else ref.SINE for values in refs.values()for _,n in values};assert symbols.get('sinf')==ref.SINE;return bound_blob(raw,refs,symbols)
@lru_cache(None)
def parent():
 from tools.experiments import game_sine_particle_stream_151c4820_match as p
 path=p.R/'conker/conker.us.bin';assert p.sha(path)==json.loads((p.B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin'];data=path.read_bytes();at=0x15149264-0x15000000+0x2d4b0;return list(struct.unpack_from('>45I',data,at))
def run(name,c,cut=None,caller=False):
 code=words(name);entry=ref.ENTRY;connected=None
 if caller:connected=dict(zip(range(ref.ENTRY,ref.ENTRY+4*len(code),4),code));entry=0x15149264;code=parent()
 m=Machine(code,ref.fixture(c),c,entry,connected);m.cut=cut;fault=None
 try:m.run()
 except AccessBoundary:fault='access'
 return m,fault
def public_prefix(m,fault):return m.memory,m.calls,m.observations,m.trace,fault
def full(m,fault):return public_prefix(m,fault),m.r,m.f,m.hi,m.lo
def main():
 from tools.experiments import game_sine_particle_stream_151c4820_match as p
 names=('original-target.o','selected-owner.o','screen-selected-generated.o','screen-selected-generic.o');visits=set();corpus=[replace(c,phase=phase)for c in ref.cases()for phase in(0,8)];aliases=[ref.Case(seed=i,phase=phase,alias=1)for i in range(24)for phase in(0,8)];executions=0
 for c in corpus+aliases:
  states=[]
  if not c.alias:expected,calls,obs=ref.reference(ref.fixture(c),c)
  for name in names:
   m,fault=run(name,c);assert fault is None;executions+=1;visits|=m.visits
   if not c.alias:assert ref.public(m.memory)==ref.public(expected)and m.calls==calls and m.observations==obs,(c,name,'reference',m.calls,calls)
   assert m.r[29]==ref.STACK+c.phase
   for r in(*range(16,24),30,31):assert m.r[r]==m.before[r],(c,name,r)
   states.append(full(m,fault))
  assert all(s==states[0]for s in states[1:]),(c,'guest mismatch')
 prefix_count=0
 for c in(ref.Case(seed=0),ref.Case(seed=7,mutation=1),ref.Case(seed=7,mutation=2)):
  m,_=run(names[0],c)
  for cut in range(m.all_accesses+1):
   runs=[run(n,c,cut)for n in names];states=[public_prefix(*r)for r in runs];assert all(s==states[0]for s in states[1:]),(c,cut,'public fault prefix');assert full(*runs[0])==full(*runs[2])==full(*runs[3]),(c,cut,'normalized complete fault state');prefix_count+=1
 caller_cases=0;caller_visits=set()
 for seed,phase in __import__('itertools').product(range(48),(0,8)):
  c=ref.Case(seed=seed,phase=phase,mutation=seed%5);states=[]
  for name in names:
   m,fault=run(name,c,caller=True);assert fault is None;expected,calls,obs=ref.reference(ref.fixture(c),c,home=m.target_home);assert m.calls==[(ref.ENTRY,(ref.actor(c),))]+calls and m.observations==obs and ref.public(m.memory)==ref.public(expected)
   caller_visits|=m.visits;states.append(full(m,fault))
  assert all(s==states[0]for s in states[1:]);caller_cases+=1
 reached={v for v in visits if ref.ENTRY<=v<ref.ENTRY+656};original=words('original-target.o');missing=[i for i in range(164)if ref.ENTRY+4*i not in reached];assert len(missing)==1 and original[missing[0]]==0x0007000d,missing
 report=dict(function=p.FN,cases=len(corpus)+len(aliases),executions=executions,ordinary_cases=len(corpus),stack_alias_cases=len(aliases),original_instructions_reached=163,unreachable_instruction='break7 guarded by constant nonzero divisor56',full_RAM_registers_calls_point_and_access_traces_equal_at_normal_return=True,independent_reference_for_all_disjoint_cases=True,literal_public_fault_prefix_quadruples=prefix_count,normalized_complete_CPU_fault_prefix_triples=prefix_count,raw_private_fault_register_identity_not_claimed=True,original_callback_cases=caller_cases,original_callback_executions=4*caller_cases,callback_parent_instructions_reached=len({v for v in caller_visits if 0x15149264<=v<0x15149318}),complete_parent_branch_space_not_claimed=True,all_services_clobber_caller_saved_GPR_FPR_HILO_and_argument_homes=True,all27_factory_words_and_point_origin_snapshots_checked=True,constructor_and_wrap_mutations_checked=True,FCSR_exceptions_cycle_timing_and_complete_math_helpers_not_claimed=True,source_installed=p.SOURCE_INSTALLED,matching_credit=0)
 (p.O/'guest-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
