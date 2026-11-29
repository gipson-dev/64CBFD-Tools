"""Guest-only overlaps and cursor-wrap fault boundaries; no portable alias claim."""

from tools.experiments import game_vertex_color_buffer_150127b0_packet as target_packet
from tools.tests import game_vertex_color_buffer_150127b0_reference as g
import itertools,json
def main():
 target_packet.prepare()
 cases=[g.Case(flags=4,groups=1,pattern=1,alias=a,seed=s)for a,s in itertools.product(range(1,6),(0,1,7))]
 cases.extend(g.Case(flags=1,mutation=m)for m in (9,10));ws=g.streams('shape9');faults=0
 for c in cases:
  expected=g.Semantics(g.fixture(c),c)
  try:expected.run();wanted=None
  except g.MemoryBoundary as e:wanted=e.args
  for w in ws:
   m=g.Oracle(w,c);failure=g.finish(m)
   assert(g.public(m.memory),m.calls,failure)==(g.public(expected.m),expected.calls,wanted),(c,failure,wanted)
  faults+=wanted is not None
 q=dict(cases=len(cases),executions=len(cases)*2,model_equal_public_memory_ordered_calls_and_fault=True,fault_cases=faults,aliases=['indices halfword','descriptor count','outer pointer low byte','vertex RGB bytes','indices pointer low byte'],cursors_after_first_helper=[32768,65535],complete_access_order_claimed=False,portable_pointer_provenance_claimed=False,source_installed=target_packet.installed(),matching_credit=0)
 (g.O/'replay-alias-guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
