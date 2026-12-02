"""Fresh original-RNG paths and explicit rejection of changed helper arithmetic."""
from dataclasses import replace
import json
from tools.experiments import game_randomized_owner_edge_sampler_150b0a60_compile as r
from tools.experiments import game_randomized_owner_edge_sampler_150b0a60_packet as target_packet
from tools.tests import game_randomized_owner_edge_sampler_150b0a60_guest as g
def main():
 target_packet.prepare()
 images=g.streams();count=0
 for c in g.corpus():
  if c.mode:g.compare(c,images);count+=1
 controls=[];c=g.Case(angle=g.bits(90.),mode=1,seed=0x123456789ABCDEF0);initial=g.fixture(c);expected,calls,snapshots=g.reference(initial,c)
 for label,index,bit in(('wrong-64bit-shift',2,1<<6),('wrong-seed-xor',9,1<<21)):
  code=g.connected(c);pc=g.RNG+4*index;code[pc]^=bit
  try:
   m=g.Oracle(images[0][1],dict(initial),c,connected=code).run();assert(g.public(m.memory),m.calls,m.heading_snapshots)==(g.public(expected),calls,snapshots)
  except (AssertionError,KeyError):controls.append(label)
  else:raise AssertionError(('Ineffective helper control',label))
 q=dict(function=r.FN,original_RNG_words=25,connected_cases=count,executions=count*len(images),original_caller_window_executions=g.callers(images),effective_helper_controls=controls,all_public_bytes_seed_calls_and_heading_snapshots_equal=True,source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-connected-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
