"""Bounded access cuts and sparse storage gates; no hardware MMU claim."""
from pathlib import Path
from tools.experiments import game_actor_category_flags_15039cc8_packet as target_packet
from dataclasses import replace
import json,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests.game_actor_category_flags_15039cc8_reference import Case, Oracle, fixture, programs, ACTOR, DESC, CHILD, MAP, COUNTS, POINTERS, FORCE, LIST, bits
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
class StorageFault(Exception):pass
class CheckedOracle(Oracle):
 def get(self,p,n):
  if self.own_instruction and not all(p+i in self.memory for i in range(n)):
   self.access();raise StorageFault(('R',p,n))
  return super().get(p,n)
 def put(self,p,value,n):
  if getattr(self,'recording',False)and self.own_instruction and not all(p+i in self.memory for i in range(n)):
   self.access();raise StorageFault(('W',p,n))
  return super().put(p,value,n)
def state(m,all_regs=False):
 regs=m.r if all_regs else[m.r[i]for i in(2,*range(16,24),26,27,28,29,30,31)]
 return(m.memory,regs,m.f,m.fcsr,m.condition,m.hi,m.lo,m.trace,m.calls,m.fp_events,m.current_pc,m.delay_of,m.all_accesses)
def main():
 target_packet.prepare()
 streams=programs();cases=[]
 for n in(0,1,4,7,8):
  for hit,phase in[(-1,0),(max(0,n-1),8)]:cases.append(Case(count=n,match=hit,phase=phase,state=1,water=1,value=bits(10.)))
 for alias in range(9):cases.append(Case(alias=alias,mode=64 if alias==6 else 1,force=1,health=alias%2,state=1,phase=8*(alias%2),seed=alias))
 cases +=[Case(caller=True,service=i,state=1,water=1,value=bits(25.),count=8,phase=8*(i%2))for i in range(3)]
 cases +=[Case(count=255,match=hit,kind=7,category=5)for hit in(-1,127,254)]
 groups=0
 for c in cases:
  base=CheckedOracle(streams[0],c).run();n=base.all_accesses
  cuts=range(n)if c.count<255 else sorted(set([0,1,2,3,n//2,max(0,n-3),max(0,n-2),n-1]))
  for cut in cuts:
   models=[]
   for words in streams:
    m=CheckedOracle(words,c);m.cut=cut
    try:m.run()
    except AccessBoundary:pass
    else:raise AssertionError(('Access cut did not fire',c,cut,n))
    models.append(m)
   assert state(models[0])==state(models[1])==state(models[2]),('Fault effects mismatch',c,cut)
   assert state(models[0],True)==state(models[2],True),('Normalized literal fault mismatch',c,cut)
   groups+=1
 sparse=[]
 for label,c,address,n,must_fault in[
  ('descriptor-pointer',Case(),ACTOR+0x324,4,True),
  ('category-byte',Case(),ACTOR+4,1,True),
  ('force-byte',Case(category=5),FORCE,1,True),
  ('category-map',Case(),MAP+83,1,True),
  ('count-byte',Case(),COUNTS,1,True),
  ('pointer-table-even-zero-count',Case(count=0),POINTERS,4,True),
  ('first-list-halfword',Case(kind=7,category=5),LIST,2,True),
  ('descriptor-store',Case(force=1),DESC+0x30,1,True),
  ('child-byte',Case(count=0,state=1),CHILD+0x197,1,True),
  ('upper-velocity',Case(count=0,state=1),ACTOR+0x3c,4,True),
  ('null-descriptor-skips-category',Case(present=False),ACTOR+4,1,False),
  ('special-type-skips-force-byte',Case(),FORCE,1,False),
  ('zero-mode-skips-count',Case(mode=0),COUNTS,1,False),
  ('dead-actor-skips-child',Case(count=0,state=1,health=0),ACTOR+0x31c,4,False),
  ('slow-water-skips-child',Case(count=0,state=1,water=1,value=bits(4.)),ACTOR+0x31c,4,False)]:
  models=[];faults=[]
  for words in streams:
   m=CheckedOracle(words,c)
   for i in range(n):del m.memory[address+i]
   try:m.run();faults.append(None)
   except StorageFault as error:faults.append(error.args)
   models.append(m)
  assert all(bool(x)==must_fault for x in faults)and faults[0]==faults[1]==faults[2],(label,faults)
  assert state(models[0])==state(models[1])==state(models[2])and state(models[0],True)==state(models[2],True),label
  sparse.append(dict(storage=label,actual_fault=must_fault))
 q=dict(access_fault_groups=groups,executions=groups*3,fixture_paths=len(cases),all_owned_access_cuts_for_short_paths=True,maximum_count_paths_have_eight_sampled_cuts=True,sparse_storage_cases=sparse,original_normalized_literal_complete_fault_states_equal=True,raw_complete_memory_trace_V0_preserved_ABI_all_FPR_FCSR_and_fault_PC_delay_equal=True,raw_scratch_GPR_fault_parity_claimed=False,hardware_MMU_or_unmasked_FP_trap_claimed=False,source_installed=target_packet.installed(),matching_credit=0)
 (O/'faults.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
