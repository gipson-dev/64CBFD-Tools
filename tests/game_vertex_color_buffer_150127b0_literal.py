"""Original versus guarded complete machine state and sampled access cutoffs."""

from tools.experiments import game_vertex_color_buffer_150127b0_packet as target_packet
from tools.tests import game_vertex_color_buffer_150127b0_reference as g
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
import json,struct
def state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.trace,m.calls,m.events,m.current_pc,m.delay_of,m.all_accesses)
def streams():
 d,rr=g.payload(g.O/'replay-proposed-generic.o','func_150127B0');special=dict(allocate_memory=g.ALLOC,bzero=g.ZERO);syms={n:special[n]if n in special else int(n.rsplit('_',1)[1],16)for rows in rr.values()for _,n in rows}
 words=g.bound_blob(d,rr,syms);truth=list(struct.unpack('>309I',(g.O/'original-function.bin').read_bytes()));assert words==truth
 return truth,words
def main():
 target_packet.prepare()
 ws=streams();count=0;faults=0
 cases=list(g.cases())+[g.Case(flags=4,groups=1,pattern=1,alias=a)for a in range(1,6)]+[g.Case(flags=1,mutation=m)for m in (9,10)]
 for c in cases:
  pair=[];failures=[]
  for w in ws:
   m=g.Oracle(w,c);failures.append(g.finish(m));pair.append(m)
  assert state(pair[0])==state(pair[1])and failures[0]==failures[1],c
  count+=1;faults+=failures[0]is not None
 cuts=0
 for c in (g.Case(flags=0),g.Case(fail=1),g.Case(),g.Case(flags=4,groups=1,pattern=1,alias=3)):
  end=g.Oracle(ws[0],c);g.finish(end)
  for cut in range(0,end.all_accesses,max(1,end.all_accesses//64)):
   pair=[]
   for w in ws:
    m=g.Oracle(w,c);m.cut=cut
    try:m.run();raise AssertionError('missed access cutoff')
    except AccessBoundary:pair.append(m)
   assert state(pair[0])==state(pair[1]),(c,cut);cuts+=1
 q=dict(cases=count,executions=count*2,fault_cases=faults,original_and_guarded_all309_words_equal=True,complete_machine_state_calls_and_all_access_trace_equal=True,sampled_access_cut_pairs=cuts,ABI_void_ignored_result_channels_not_masked=True,original_and_raw_literal_equal_claimed=False,hardware_exception_EPC_claimed=False,source_installed=target_packet.installed(),matching_credit=0)
 (g.O/'replay-literal-guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
