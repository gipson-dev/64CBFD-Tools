"""Separate reachable-word census and discriminating instruction controls."""

from tools.experiments import game_vertex_color_buffer_150127b0_packet as target_packet
from tools.tests import game_vertex_color_buffer_150127b0_reference as g
import itertools,json
def check(w,c):
 expected=g.Semantics(g.fixture(c),c)
 try:expected.run();wanted=None
 except g.MemoryBoundary as e:wanted=e.args
 m=g.Oracle(w,c);failure=g.finish(m)
 assert(g.public(m.memory),m.calls,failure)==(g.public(expected.m),expected.calls,wanted),c
 return m
def main():
 target_packet.prepare()
 ws=g.streams('shape9');seen=[set(),set()];cases=[]
 for flags,mask,pattern in itertools.product((0,1,2,4,7,8),(0,1,14,15),(0,1,2,3)):
  c=g.Case(flags=flags,mask=mask,pattern=pattern);cases.append(c)
  for j,w in enumerate(ws):
   m=check(w,c);seen[j].update(set(m.visits)&set(range(g.ENTRY,g.ENTRY+1236,4)))
 for c in (g.Case(flags=2,actors=0),g.Case(flags=2,actors=-1),g.Case(flags=8,fail=1)):
  cases.append(c)
  for j,w in enumerate(ws):
   m=check(w,c);seen[j].update(set(m.visits)&set(range(g.ENTRY,g.ENTRY+1236,4)))
 controls=[]
 for label,old,new,c in [('missing-reset',0xae800000,0,g.Case(flags=0)),('wrong-blue',0x91e9000e,0x91e9000d,g.Case()),('wrong-actor-count-field',0x946a0016,0x946a0014,g.Case(flags=2)),('wrong-allocator-pool',0x24050001,0x24050002,g.Case(flags=8))]:
  w=list(ws[0]);assert old in w;w[w.index(old)]=new
  try:check(w,c)
  except(AssertionError,g.MemoryBoundary,KeyError):controls.append(label)
  else:raise AssertionError(('ineffective control',label))
 q=dict(cases=len(cases),executions=2*len(cases),original_reached_words=len(seen[0]),raw_C_reached_words=len(seen[1]),original_unreached_word_offsets=[hex(p-g.ENTRY)for p in range(g.ENTRY,g.ENTRY+1236,4)if p not in seen[0]],raw_C_unreached_word_offsets=[hex(p-g.ENTRY)for p in range(g.ENTRY,g.ENTRY+1236,4)if p not in seen[1]],effective_controls=controls,union_of_different_instruction_streams_is_not_individual_coverage=True,source_installed=target_packet.installed(),matching_credit=0)
 (g.O/'replay-guest-controls.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
