"""Literal normalized guest states plus the proved raw private-word relation."""
from pathlib import Path
from tools.experiments import game_linked_attachments_update_150f6178_packet as target_packet
from dataclasses import replace
import itertools,json,sys
R=target_packet.ROOT;O=target_packet.OUT;from tools.tests import game_linked_attachments_update_150f6178_reference as g
from tools.experiments import game_linked_attachments_update_150f6178_objects as objects
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
def canon_address(p,c):
 base=g.STACK+c.phase-104
 if base+24<=p<base+28:return p+4
 if base+28<=p<base+32:return p-4
 return p
def canonical_memory(m,c):return{canon_address(p,c):v for p,v in m.items()}
def canonical_trace(trace,c):return[(action,canon_address(p,c),n,value)for action,p,n,value in trace]
def state(m):return(m.memory,m.r,m.f,m.fcsr,m.calls,m.events,m.trace,m.hi,m.lo,m.condition)
def machine(ws,c,raw=False,initial=None):
 memory=g.fixture(c)if initial is None else dict(initial)
 if raw:memory=canonical_memory(memory,c)
 return g.Oracle(ws,c,memory=memory)
def relation(a,b,c):
 assert canonical_memory(a.memory,c)==b.memory
 assert canonical_trace(a.trace,c)==b.trace and a.calls==b.calls and a.canonical==b.canonical
 assert(a.f,a.fcsr,a.hi,a.lo)==(b.f,b.fcsr,b.hi,b.lo)
 assert [a.r[i]for i in(*range(16,24),28,29,30,31)]==[b.r[i]for i in(*range(16,24),28,29,30,31)]
def rows():
 result=[g.Case(active=a,match=match,matrix=matrix,flags=flags,children=ch,phase=phase,seed=i)for i,(a,match,matrix,flags,ch,phase)in enumerate(itertools.product((0,1,0x80000000),(0,1),(0,0xa0000),(0,2,0x80000000),range(4),(0,8)))]
 result += [g.Case(mode=mode,alias=alias,fcsr=rm,seed=mode,values=vs)for mode,alias,rm,vs in itertools.product((0,1,2,4,8,16,31,32,63),(0,1),range(4),((g.bits(1.5),g.bits(-2.25),g.bits(32767.75)),(0x7f800000,0x7fc12345,0xcf000001)))]
 result += [g.Case(alias=alias,values=vs,phase=phase,fcsr=rm)for alias,vs in((2,(g.FIRST,g.SECOND,g.RENDER)),(3,(g.RENDER2,g.bits(2.),g.bits(3.))))for phase,rm in itertools.product((0,8),range(4))]
 return result
def main():
 target_packet.prepare()
 retail=objects.original();normalized=objects.bound(O/'pad-screen/selected-generic.o');raw=objects.bound(O/'selected-owner.o');assert retail==normalized
 cases=rows();coverage=[set(),set(),set()]
 for c in cases:
  r,n,a=machine(retail,c).run(),machine(normalized,c).run(),machine(raw,c,True).run();expected,calls,fcsr=g.reference(g.fixture(c),c)
  for i,m in enumerate((r,n,a)):
   assert g.public(m.memory)==expected and m.canonical==calls and m.fcsr==fcsr;coverage[i].update(m.visits)
  assert state(r)==state(n);relation(a,r,c)
 assert coverage[0]==coverage[1]=={g.ENTRY+i*4 for i in range(105)if i!=14};assert coverage[2]=={g.ENTRY+i*4 for i in range(102)if i!=14}
 faults=0
 for c in(g.Case(),g.Case(active=0),g.Case(match=0),g.Case(matrix=0),g.Case(flags=2),g.Case(mode=31,alias=1,phase=8),g.Case(alias=2,values=(g.FIRST,g.SECOND,g.RENDER)),g.Case(alias=3,values=(g.RENDER2,g.bits(2.),g.bits(3.)))):
  full=machine(retail,c).run()
  for cut in range(full.all_accesses):
   ms=[machine(retail,c),machine(normalized,c),machine(raw,c,True)]
   for m in ms:
    m.cut=cut
    try:m.run()
    except AccessBoundary:pass
    else:raise AssertionError('Access cut failed to fire')
   assert state(ms[0])==state(ms[1]);relation(ms[2],ms[0],c);faults+=1
 sparse=0
 for c in(g.Case(active=0),g.Case(match=0),g.Case(matrix=0,children=0)):
  memory=g.fixture(c)
  remove=[g.OWNER+148+j for j in range(4)]
  if not c.active or not c.match:remove +=[g.OWNER+468+j for j in range(4)]+[g.RECORD+48+j for j in range(8)]
  if not c.active:remove +=[g.OWNER+59,g.RECORD+44]
  for p in remove:memory.pop(p,None)
  for ws,israw in((retail,False),(normalized,False),(raw,True)):
   m=machine(ws,c,israw,memory).run();expected,calls,fcsr=g.reference(memory,c);assert g.public(m.memory)==expected and m.canonical==calls;sparse+=1
 q=dict(cases_per_stream=len(cases),streams=3,executions=3*len(cases),normalized_literal_complete_states_equal=True,raw_canonical_private_word_relation_equal=True,private_word_bijection=[24,28],all104_reachable_original_words_visited=True,unreachable_original_index=14,all101_reachable_raw_words_visited=True,access_fault_triples=faults,normalized_literal_complete_fault_states_equal=True,raw_canonical_fault_memory_trace_FP_and_ABI_equal=True,raw_literal_scratch_GPR_EPC_fault_equality_claimed=False,sparse_executions=sparse,helper_opaque=True,guest_incoming_home_mutations_not_portable_native_C=True,source_installed=target_packet.installed(),matching_credit=0)
 (O/'guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
