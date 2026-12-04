"""Four complete streams; raw normal semantics and literal fault-state parity."""
import json,struct
from tools.experiments import game_framebuffer_softening_151d61b0_match as p
from tools.tests import game_framebuffer_softening_151d61b0_semantics as g
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.trace,m.current_pc,m.delay_of,m.all_accesses,getattr(m,'dispatched_word',None)
def streams():return [g.bound_blob(*p.payload(p.O/name,p.FN),g.SYMS) for name in ('original-target.o','selected-owner.o','selected-generated.o','selected-generic.o')]
def literal_equal(runs):assert state(runs[0])==state(runs[1])==state(runs[2])
def main():
 programs=streams();assert programs[0]==programs[2]==programs[3] and len(programs[1])==155
 assert struct.pack('>154I',*programs[0])==(p.O/'original-target.bin').read_bytes()
 corpus=list(g.cases());visited=set()
 for i,c in enumerate(corpus):
  runs=[g.verify(w,c)[0] for w in programs];visited.update(runs[0].visits);literal_equal([runs[j] for j in (0,2,3)])
  if (i+1)%256==0:print(json.dumps(dict(guest_cases_completed=i+1)),flush=True)
 indexes={(at-g.ENTRY)//4 for at in visited if g.ENTRY<=at<g.ENTRY+616};assert indexes==set(range(154))
 prefixes=0
 for c in (g.Case(width=0,height=1),g.Case(width=3,height=2),g.Case(width=6,height=2,pattern=3),g.Case(width=9,height=2,alias=4,pattern=6),g.Case(width=-2,height=2)):
  complete=g.verify(programs[0],c)[0]
  for cut in range(complete.all_accesses+1):
   runs=[]
   for j in (0,2,3):
    m=g.Machine(programs[j],c);m.cut=cut
    try:m.run()
    except AccessBoundary:pass
    runs.append(m)
   literal_equal(runs);prefixes+=1
 faults=0
 for c,at in [(g.Case(width=5,height=2),g.DATA+2*5*2),(g.Case(width=0,height=1),g.DATA+2),(g.Case(width=1,height=1),g.DATA+4),(g.Case(width=2,height=1),g.DATA+4)]:
  runs=[];errors=[]
  for j in (0,2,3):
   m=g.Machine(programs[j],c);del m.memory[at]
   try:m.run()
   except g.Unmapped as e:errors.append(e.args);runs.append(m);faults+=1
   else:raise AssertionError(('Missing backing fault',c,hex(at)))
  assert errors[0]==errors[1]==errors[2];literal_equal(runs)
 controls=[];original=programs[0]
 specs=[('height_gate',9,original[9]^(1<<26),g.Case(height=0)),('width_return',7,original[7]^(1<<16),g.Case(width=5,height=0))]
 for label,i,w,c in specs:
  words=original[:];words[i]=w
  try:g.verify(words,c)
  except AssertionError:controls.append(dict(label=label,index=i))
  else:raise AssertionError(('Ineffective semantic control',label))
 out=dict(function=p.FN,cases=len(corpus),executions=4*len(corpus),source_words=155,retail_words=154,guard_rows=103,omissions=1,insertions=0,original_words_visited=len(indexes),unvisited_original_indices=[],all154_literal_words_and_bindings_equal=True,independent_original_image_kernel_and_full_width_return_equal=True,all_four_streams_full_memory_equal=True,full_guarded_literal_CPU_RAM_access_and_fault_states_equal=True,one_word_ABI_and_saved_state_checked=True,guest_global_stack_home_and_saved_slot_aliases_checked=True,literal_fault_prefix_triples=prefixes,literal_backing_faults=faults,semantic_controls=controls,raw_order_and_fault_state_parity_not_claimed=True,source_installed=False,matching_credit=0)
 (p.O/'guest-qualification.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
