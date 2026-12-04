"""Four complete streams: semantics, literal states, aliases and access cuts."""
import itertools,json,struct
from tools.experiments import game_sequence_time_bracket_15023de0_match as p
from tools.tests import game_sequence_time_bracket_15023de0_semantics as g
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
def state(m):return m.memory,m.r,m.f,m.trace,m.current_pc,m.delay_of,m.all_accesses,getattr(m,'dispatched_word',None)
def streams():return [g.bound_blob(*p.payload(p.O/name,p.FN),g.SYMS) for name in ('original-target.o','selected-owner.o','selected-generated.o','selected-generic.o')]
def cfg(words):
 seen=set();todo=[0]
 while todo:
  i=todo.pop()
  if i in seen:continue
  assert 0<=i<len(words);seen.add(i);w=words[i];op=w>>26
  if op in (4,5,20,21):
   seen.add(i+1);dest=i+1+(((w&65535)^32768)-32768)
   if w>>21&31==w>>16&31:todo.append(dest if op in (4,20) else i+2)
   else:todo.extend((dest,i+2))
  elif op==0 and w&63==8:assert w>>21&31==31;seen.add(i+1)
  else:
   assert op not in (2,3) and not (op==0 and w&63==9);todo.append(i+1)
 return seen
def memory_trace_equal(runs):
 assert all((m.memory,m.trace,m.all_accesses)==(runs[0].memory,runs[0].trace,runs[0].all_accesses) for m in runs)
 assert state(runs[0])==state(runs[2])==state(runs[3])
def home_cases():
 # The reference model intentionally covers the disjoint/record/global corpus
 # separately. Home aliases compare all actual streams, not a captured-arg model.
 aliases=[('before-time-clears-tag',2,0x14),('before-time-clears-value-flag',2,0x18),('before-time-clears-value',2,0x1c),('before-time-clears-filter-flag',2,0x20),('before-time-clears-filter-value',2,0x24),('after-time-overwrites-time-home',3,0x28),('before-clears-index-home',0,0x10),('before-time-clears-slot-home',2,0x2c)]
 for slot,index,pattern,phase,(name,which,at) in itertools.product((0,1),(0,29),(0,1,2,3,8),(0,8),aliases):
  c=g.Case(slot=slot,index=index,pattern=pattern,time=32767,global_time=-10,phase=phase,limit=12)
  args=list(g.arguments(c));args[which]=g.STACK+phase+at;yield name,c,tuple(args)
def homed(words,c,args):
 m=g.Machine(words,c,args=args)
 # Back both possible zeroed indices/slots; the alias itself may select either.
 for slot,index in itertools.product((0,1),(0,29)):
  g.put(m.memory,g.SYMS['D_800C3688']+slot*120+index*4,g.DATA)
  g.put(m.memory,g.COUNTS+slot*64+index*2,c.limit,2)
 return m.run()
def main():
 programs=streams();assert programs[0]==programs[2]==programs[3] and len(programs[1])==213
 assert struct.pack('>212I',*programs[0])==(p.O/'original-target.bin').read_bytes()
 cases=list(g.cases());visited=set()
 for i,c in enumerate(cases):
  runs=[g.verify(words,c)[0] for words in programs];visited.update(runs[0].visits);memory_trace_equal(runs)
  if (i+1)%768==0:print(json.dumps(dict(guest_cases_completed=i+1)),flush=True)
 reachable=cfg(programs[0]);unreachable=set(range(212))-reachable;assert unreachable=={116,129,169}
 indexes={(at-g.ENTRY)//4 for at in visited if g.ENTRY<=at<g.ENTRY+848};assert indexes==reachable
 home_count=0;home_names=set()
 for name,c,args in home_cases():
  runs=[homed(words,c,args) for words in programs];memory_trace_equal(runs);home_count+=1;home_names.add(name)
 prefixes=0
 for c in (g.Case(root=0),g.Case(pattern=1,time=32767,global_time=-32768,check4=1),g.Case(pattern=3,time=32767,tag=-128),g.Case(pattern=5,limit=5),g.Case(slot=1,pattern=7,alias=3)):
  complete=g.verify(programs[0],c)[0]
  for cut in range(complete.all_accesses+1):
   runs=[]
   for words in programs:
    m=g.Machine(words,c);m.cut=cut
    try:m.run()
    except AccessBoundary:pass
    runs.append(m)
   memory_trace_equal(runs);prefixes+=1
 controls=[];retail=programs[0]
 specs=[('null-root-gate',[(36,retail[36]^(1<<26))],g.Case(root=0)),
        ('flag-domain-one',[(i,0x24150002) for i,w in enumerate(retail) if w==0x24150001],g.Case(check=1,value=30)),
        ('initial-signed-time',[(47,(retail[47]&~65535)|4)],g.Case()),
        ('signed-filter4',[(i,w|(4<<26)) for i,w in enumerate(retail) if w>>26==32 and w&65535==4],g.Case(pattern=6,time=32767,check4=1,value4=-128)),
        ('signed-tag',[(i,w|(4<<26)) for i,w in enumerate(retail) if w>>26==32 and w&65535==0],g.Case(pattern=3,tag=-128,limit=16,time=32767)),
        ('outer-signed-time',[(i,w^1) for i,w in enumerate(retail) if w==0x0185082a],g.Case(time=-1)),
        ('inner-time-reload',[(i,0x8fab0048) for i,w in enumerate(retail) if w==0x8f0b0000],g.Case(pattern=1,time=32767,global_time=-32768,check4=1))]
 for label,edits,c in specs:
  assert edits;words=retail[:]
  for i,w in edits:words[i]=w
  try:g.verify(words,c)
  except AssertionError:controls.append(dict(label=label,indices=[i for i,_ in edits]))
  else:raise AssertionError(('Ineffective semantic control',label))
 tail_faults=0;c=g.Case(pattern=5,limit=5)
 for words in programs:
  m=g.Machine(words,c);del m.memory[g.DATA+5*8+1]
  try:m.run()
  except g.Unmapped as error:assert error.args[0][0:2]==('read',hex(g.DATA+5*8+1));tail_faults+=1
  else:raise AssertionError('Missing backed tail access fault')
 null_home_faults=0
 for which,offset in ((0,4),(2,12)):
  c=g.Case();args=list(g.arguments(c));args[which]=g.STACK+offset;runs=[];faults=[]
  for words in programs:
   m=g.Machine(words,c,args=tuple(args))
   try:m.run()
   except g.Unmapped as error:faults.append(error.args);runs.append(m);null_home_faults+=1
   else:raise AssertionError('Mandatory output pointer clobber must fault')
  assert len(set(faults))==1 and faults[0][0][0:2]==('write','0x0');memory_trace_equal(runs)
 report=dict(function=p.FN,cases=len(cases),executions=len(cases)*4,home_alias_cases=home_count,home_alias_executions=home_count*4,home_alias_kinds=sorted(home_names),source_words=213,retail_words=212,guard_rows=73,omissions=1,insertions=0,original_words_visited=len(indexes),unreachable_indices=sorted(unreachable),unreachable_words_retained_and_static_CFG_proved=True,all212_literal_words_and_bindings_equal=True,independent_model_public_bytes_and_four_outputs_equal=True,all_four_streams_full_memory_and_ordered_accesses_equal=True,full_guarded_literal_states_equal=True,twelve_word_ABI_and_saved_state_checked=True,fault_prefix_quadruples=prefixes,semantic_controls=controls,backed_tail_fault_controls=tail_faults,null_output_home_fault_controls=null_home_faults,raw_fault_register_state_parity_not_claimed=True,source_installed=False,matching_credit=0)
 (p.O/'guest-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
