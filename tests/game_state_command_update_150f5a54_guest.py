"""Sparse gates and real access-cut prefixes for the complete guest bodies."""
from pathlib import Path
from tools.experiments import game_state_command_update_150f5a54_packet as target_packet
from dataclasses import replace
import json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT;from tools.tests import game_state_command_update_150f5a54_reference as g
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
def raw_words():
 data,refs=g.payload(O/'selected-owner.o','func_150F5A54');assert not refs;return list(struct.unpack('>109I',data))
def state(m):return(m.memory,m.r,m.f,m.fcsr,m.condition,m.hi,m.lo,m.trace,m.current_pc,m.delay_of,m.all_accesses)
def run_faults(streams):
 total=0
 for c in(g.Case(),g.Case(first=0),g.Case(first=23,phase=8),g.Case(kind=0),g.Case(state=1,kind=0),g.Case(state=2,kind=0),g.Case(value=g.bits(85.)),g.Case(present=False),g.Case(alias=4),g.Case(alias=5)):
  full=g.Oracle(streams[0],c).run()
  for cut in range(full.all_accesses):
   models=[]
   for ws in streams:
    m=g.Oracle(ws,c);m.cut=cut
    try:m.run()
    except AccessBoundary:pass
    else:raise AssertionError('Actual access-cut gate failed to fire')
    models.append(m)
   a=models[0]
   if len(models)==3:assert state(models[0])==state(models[1])
   for b in models[1:]:
    assert(a.memory,a.trace,a.f,a.fcsr,a.condition,a.hi,a.lo)==(b.memory,b.trace,b.f,b.fcsr,b.condition,b.hi,b.lo)
    assert [a.r[j]for j in(*range(16,24),26,27,28,29,30,31)]==[b.r[j]for j in(*range(16,24),26,27,28,29,30,31)]
   total+=1
 return total
def sparse(streams):
 total=0
 for c in(g.Case(present=False),g.Case(state=1,kind=0),g.Case(state=2,kind=0),g.Case(state=0,kind=0)):
  memory=g.fixture(c)
  if not c.present:
   for base,length in((g.NODE,1024),(g.CONTAINER,16),(g.COMMANDS,320),(g.SOURCE,1024)):
    for p in range(base,base+length):memory.pop(p,None)
   for p in range(g.ACTOR,g.ACTOR+1024):
    if not g.ACTOR+0x2d0<=p<g.ACTOR+0x2d4:memory.pop(p,None)
  else:
   for p in range(g.SOURCE,g.SOURCE+1024):memory.pop(p,None)
  expected=g.reference(memory,c)[0]
  for ws in streams:
   m=g.Oracle(ws,c,memory=memory).run();assert g.public(m.memory)==expected;total+=1
 return total
def required_faults(streams):
 class StorageOracle(g.Oracle):
  def get(self,p,n):
   try:return super().get(p,n)
   except (AssertionError,KeyError):self.failed_read=(p,n);raise
 specs=[(g.ACTOR+0x2d0,4),(g.NODE+0x38,4),(g.NODE+0x24,4),(g.CONTAINER,4),(g.ACTOR+0x84,2),(g.SOURCE+8,4),(g.COMMANDS+24,1)]
 fixtures=[]
 for p,n in specs:
  memory=g.fixture(g.Case());memory.pop(p);fixtures.append((memory,(p,n)))
 memory=g.fixture(g.Case());g.put(memory,g.NODE+0x24,0);fixtures.append((memory,(0,4)))
 memory=g.fixture(g.Case());g.put(memory,g.CONTAINER,0);fixtures.append((memory,(0,1)))
 memory=g.fixture(g.Case())
 for i in range(40):memory[g.COMMANDS+8*i]=0xff
 fixtures.append((memory,(g.COMMANDS+320,1)))
 for initial,expected in fixtures:
  models=[]
  for ws in streams:
   m=StorageOracle(ws,g.Case(),memory=initial)
   try:m.run()
   except (AssertionError,KeyError):assert getattr(m,'failed_read',None)==expected,(expected,getattr(m,'failed_read',None))
   else:raise AssertionError(('Missing required-storage fault',expected))
   models.append(m)
  if len(models)==3:assert state(models[0])==state(models[1])
  a=models[0]
  for b in models[1:]:assert(a.memory,a.trace,a.f,a.fcsr,a.condition,a.hi,a.lo)==(b.memory,b.trace,b.f,b.fcsr,b.condition,b.hi,b.lo)
 return len(fixtures)
def main():
 target_packet.prepare()
 normalized='--raw-only'not in sys.argv
 retail=list(struct.unpack('>109I',(O/'original-function.bin').read_bytes()));raw=raw_words();streams=[retail,raw]
 if normalized:
  from tools.experiments import game_state_command_update_150f5a54_objects as objects
  norm=objects.bound(O/'pad-screen/selected-generic.o');assert norm==retail;streams=[retail,norm,raw]
 rows=g.cases();seen=[set()for _ in streams]
 for c in rows:
  expected,_,fcsr,trace=g.reference(g.fixture(c),c);models=[]
  for i,ws in enumerate(streams):
   m=g.Oracle(ws,c).run();assert g.public(m.memory)==expected and m.r[2]==0 and m.fcsr==fcsr and not m.calls
   assert [e for e in m.trace if not g.STACK-1024<=e[1]<g.STACK+2048]==trace
   models.append(m);seen[i]|=m.visits
  if normalized:assert state(models[0])==state(models[1])
  for b in models[1:]:assert(models[0].memory,models[0].trace,models[0].f,models[0].fcsr,models[0].hi,models[0].lo)==(b.memory,b.trace,b.f,b.fcsr,b.hi,b.lo)
 assert seen[0]=={g.ENTRY+4*i for i in range(109)if i not in(7,52,62,84,86)}
 faults=run_faults(streams);lazy=sparse(streams);required=required_faults(streams)
 q=dict(cases_per_stream=len(rows),streams=len(streams),executions=len(rows)*len(streams),all104_reachable_original_words_visited=True,normalized_literal_complete_states_equal=normalized,normalized_literal_complete_fault_states_equal=normalized,actual_access_fault_groups=faults,required_storage_fault_groups=required,missing_sentinel_fault=True,complete_memory_trace_FP_FCSR_CC_HI_LO_fault_prefixes_equal=True,literal_scratch_GPR_EPC_fault_parity_claimed=False,sparse_gate_executions=lazy,no_new_null_or_sentinel_cap=True,source_installed=target_packet.installed(),matching_credit=0)
 (O/('guest.json'if normalized else'guest-fault-pre.json')).write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
