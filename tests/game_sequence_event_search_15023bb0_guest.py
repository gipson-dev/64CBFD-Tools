"""Full literal guarded/retail states plus raw semantic C, fault prefixes and controls."""
import json,struct
from tools.experiments import game_sequence_event_search_15023bb0_match as p
from tools.tests import game_sequence_event_search_15023bb0_semantics as g
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
def state(m):return m.memory,m.r,m.f,m.trace,m.current_pc,m.delay_of,m.all_accesses,getattr(m,'dispatched_word',None)
def corpus():
    yield from g.cases()
    yield g.Case(pattern=1,previous=2,check5=1,value5=0)
def streams():return [g.bound_blob(*p.payload(p.O/name,p.FN),g.SYMS) for name in ('original-target.o','selected-owner.o','selected-generated.o','selected-generic.o')]
def cfg(words):
    seen=set();todo=[0]
    while todo:
        i=todo.pop()
        if i in seen:continue
        assert 0<=i<len(words);seen.add(i);w=words[i];op=w>>26
        if op in (1,4,5,6,7,20,21,22,23):
            assert i+1<len(words);seen.add(i+1);dest=i+1+(((w&65535)^32768)-32768)
            if op in (4,20) and w>>21&31==w>>16&31:todo.append(dest)
            else:todo.extend((dest,i+2))
        elif op==0 and w&63==8:
            assert w>>21&31==31;seen.add(i+1)
        else:
            assert op not in (2,3) and not (op==0 and w&63==9);todo.append(i+1)
    return seen
def main():
    programs=streams();assert programs[0]==programs[2]==programs[3] and len(programs[1])==141
    assert struct.pack('>140I',*programs[0])==(p.O/'original-target.bin').read_bytes()
    cases=list(corpus());visited=set();success=0
    for i,c in enumerate(cases):
        runs=[g.verify(words,c) for words in programs];visited.update(runs[0][0].visits);success+=runs[0][1] is not None
        assert state(runs[0][0])==state(runs[2][0])==state(runs[3][0])
        if (i+1)%768==0:print(json.dumps(dict(guest_cases_completed=i+1)),flush=True)
    reachable=cfg(programs[0]);unreachable=set(range(140))-reachable
    assert unreachable=={82,120} and programs[0][82]==0x24a50008 and programs[0][120]==0x90820001
    indexes={(at-g.ENTRY)//4 for at in visited if g.ENTRY<=at<g.ENTRY+560};assert indexes==reachable,sorted(reachable-indexes)
    prefixes=0
    for c in (g.Case(root=0),g.Case(pattern=1,previous=2,check5=1,value5=0),g.Case(pattern=3,previous=5,tag=-128),g.Case(pattern=5,limit=5),g.Case(slot=1,pattern=7,alias=5)):
        complete,_=g.verify(programs[0],c)
        for cut in range(complete.all_accesses+1):
            runs=[]
            for j in (0,2,3):
                m=g.Machine(programs[j],c);m.cut=cut
                try:m.run()
                except AccessBoundary:pass
                runs.append(m)
            assert state(runs[0])==state(runs[1])==state(runs[2]);prefixes+=1
    controls=[]
    # Each control targets a real semantic boundary, not just a checksum.
    specs=[('null_root_gate',[(17,programs[0][17]^(1<<26))],g.Case(root=0)),
           ('unsigned_cursor_order',[(37,0x0204082a)],g.Case(previous=5)),
           ('filter_flag_one',[(29,0x240d0002)],g.Case(check=1,value=30)),
           ('initial_signed_time',[(28,(programs[0][28]&~65535)|4)],g.Case()),
           ('signed_filter4',[(i,w|(4<<26)) for i,w in enumerate(programs[0]) if w>>26==32 and w&65535==4],g.Case(pattern=6,check4=1,value4=-128)),
           ('signed_tag',[(i,w|(4<<26)) for i,w in enumerate(programs[0]) if w>>26==32 and w&65535==0],g.Case(pattern=3,tag=-128,limit=16))]
    assert programs[0][37]==0x0204082b and programs[0][29]==0x240d0001
    for label,edits,c in specs:
        words=programs[0][:];assert edits
        for i,w in edits:words[i]=w
        try:g.verify(words,c)
        except AssertionError:controls.append(dict(label=label,indices=[i for i,_ in edits]))
        else:raise AssertionError(('Ineffective semantic control',label))
    tail_faults=0;c=g.Case(pattern=5,limit=5)
    for j in (0,1,2,3):
        m=g.Machine(programs[j],c);del m.memory[g.DATA+5*8+1]
        try:m.run()
        except g.Unmapped as error:
            assert error.args[0][0:2]==('read',hex(g.DATA+5*8+1));tail_faults+=1
        else:raise AssertionError('Tail-delta read was hidden')
    report=dict(function=p.FN,cases=len(cases),executions=len(cases)*4,raw_C_semantic_streams=1,literal_retail_and_guarded_streams=3,source_words=141,retail_words=140,guard_rows=18,omissions=1,insertions=0,successes=success,original_words_visited=len(indexes),unreachable_indices=sorted(unreachable),unreachable_words_retained_and_static_CFG_proved=True,all140_literal_words_and_bindings_equal=True,all_public_bytes_and_signed_return_and_output_match=True,full_guarded_literal_states_and_ordered_accesses_equal=True,eleven_word_ABI_and_saved_state_checked=True,guest_only_incompatible_output_and_home_aliases=True,literal_fault_prefix_triples=prefixes,semantic_controls=controls,backed_tail_delta_access_fault_controls=tail_faults,raw_private_and_fault_state_parity_not_claimed=True,source_installed=False,matching_credit=0)
    (p.O/'guest-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
