"""Actual registry dispatch, static dead paths and fitted literal memory cuts."""
from tools.tests.game_segment_emitter_150b6110_match_model import *
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary

def static_paths(words):
    assert words[109]==0x304E00FF and words[112]==0x05C10005
    assert words[143]==0x320900FF and words[144]==0x01208025 and words[150]==0x05210004
    assert words[146]==0x16E00002 and words[148]==0x0007000D
    assert 0x24170081 in words[:108]
    # The masks produce values 0..255, so both signed-negative alternatives are
    # unreachable. S7's original 129 initialization survives all O32 calls.
    assert all(0<=(v&255)<=255 and(v&255)<0x80000000 for v in range(65536))
    dests=[]
    for i,w in enumerate(words[:196]):
        op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63
        dst=rd if op==0 and fn in(0,2,3,4,6,7,16,18,32,33,34,35,36,37,38,39,42,43)else rt if op in(8,9,10,11,12,13,14,15,32,33,35,36,37)else None
        if dst==23:dests.append((i,w))
    assert len(dests)==1 and dests[0][1]==0x24170081,dests
    return [114,115,116,117,148,152,153,154]
class Caller(Oracle):
    def record_call(self,t):
        if t==ENTRY:
            a=tuple(self.arguments(1));self.calls.append((t,a));self.events.append(('CALL',t,a));return
        super().record_call(t)
def caller_run(words,c):
    data=(O/'original-helper-func_15149264-v36.bin').read_bytes();body=struct.unpack('>45I',data);assert body[0]==0x27BDFFE8
    initial=fixture(c);table=(O/'original-callback-table-v36.bin').read_bytes()
    for i,b in enumerate(table):initial[0x8008A4E8+i]=b
    rootcase=replace(c,phase=c.phase-24);code=helper_code().copy();code.update(zip(range(ENTRY,ENTRY+832,4),words));m=Caller(body,c,initial,entry=0x15149264,connected=code);m.case=rootcase
    m.r[29]=c.stack+c.phase;m.before=m.r[:];m.before_f=m.f[:];want,calls,snapshots=reference(initial,rootcase);m.run()
    assert m.calls==[(ENTRY,(c.record,))]+calls and m.snapshots==snapshots,(c,m.calls[:6],([(ENTRY,(c.record,))]+calls)[:6],[(i,a,b)for i,(a,b)in enumerate(zip(m.calls,[(ENTRY,(c.record,))]+calls))if a!=b][:2],len(m.snapshots),len(snapshots))
    assert public(m.memory,c)==public(want,c)
    assert all(m.r[i]==m.before[i]for i in(*range(16,24),28,29,30,31))and m.f[20:]==m.before_f[20:]
    return m
class Literal(Oracle):
    attempted_memory=None
    def get(self,p,n):
        if getattr(self,'own_instruction',False):self.attempted_memory=('R',p,n)
        return super().get(p,n)
    def put(self,p,v,n):
        if getattr(self,'recording',False)and getattr(self,'own_instruction',False):self.attempted_memory=('W',p,n,v&((1<<(8*n))-1))
        return super().put(p,v,n)
def state(m):return(m.r,m.f,m.memory,m.trace,m.calls,m.events,m.snapshots,m.hi,m.lo,m.condition,m.current_pc,m.delay_of,m.all_accesses,m.attempted_memory,m.visits)
def outcome(words,c,cut=None):
    m=Literal(words,c);m.cut=cut
    try:m.run();result='return'
    except(AccessBoundary,AssertionError,KeyError,ValueError,ZeroDivisionError,OverflowError)as e:result=type(e).__name__
    return result,m
def main():
    dest=O/'callers-literal-v46b.json';assert not dest.exists()
    truth=struct.unpack('>208I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/'candidate-v28-owner.o',FN),SYMBOLS));fit=tuple(bound_blob(*payload(O/'selected-v44-generated.o',FN),SYMBOLS));assert truth==fit
    unreachable=static_paths(truth);assert unreachable==json.loads((O/'model-v42b.json').read_bytes())['unvisited_indices']
    controls=0
    for i,value in((109,0x344E00FF),(143,0x360900FF),(94,0)):
        bad=list(truth);bad[i]=value
        try:static_paths(tuple(bad))
        except AssertionError:controls+=1
        else:raise AssertionError('ineffective static proof negative')
    rows=[Case(n*47,phase,state,previous,0x40200000,mode)for n,(phase,state,previous,mode)in enumerate(itertools.product((0,8),(0,1,2),(0,1),(0,3,5)))];caller_visits=set()
    for c in rows:
        a=caller_run(truth,c);b=caller_run(raw,c);d=caller_run(fit,c);assert a.r==b.r==d.r and a.f==b.f==d.f and a.memory==b.memory==d.memory;caller_visits.update(a.visits)
    selected=[Case(17,phase,state,0,0x40200000,mode)for phase,state,mode in itertools.product((0,8),(0,1),(0,3,5))];cuts=0
    for c in selected:
        result,m=outcome(truth,c);assert result=='return'
        for cut in range(m.all_accesses):
            a,left=outcome(truth,c,cut);b,right=outcome(fit,c,cut);assert a==b=='AccessBoundary'and state(left)==state(right);cuts+=1
    aliases=[]
    for phase,off in itertools.product((0,8),range(-48,65,8)):
        aliases.append(replace(Case(seed=31,phase=phase,mode=3),stack=ACTOR+200-140+off))
        aliases.append(replace(Case(seed=37,phase=phase,mode=3),stack=GLOBAL[0]+200-140+off))
    counts=Counter()
    for c in aliases:
        a,left=outcome(truth,c);b,right=outcome(fit,c);assert a==b and state(left)==state(right);counts[a]+=1
    for i,v in((1,truth[1]+4),(0,0x27BDFF30)):
        bad=list(fit);bad[i]=v;a,left=outcome(truth,Case(),0);b,right=outcome(tuple(bad),Case(),0);assert a==b=='AccessBoundary'and state(left)!=state(right)
    row=dict(passed=True,original_dispatcher_words=45,actual_slot70_call_cases=len(rows),caller_runs=3*len(rows),actual_return_epilogue_and_O32_saved_registers=True,full_other_selectors_cleanup_hardware_not_claimed=True,root_visited_words=200,statically_proven_dead_words=unreachable,static_controls=controls,fired_fitted_original_literal_memory_cuts=cuts,alias_cases=len(aliases),alias_outcomes=dict(counts),original_fitted_full_GP_FP_RAM_trace_calls_private_homes_and_attempted_access_equal=True,raw_only_final_state_relation_not_private_fault_order=True,first_access_and_wrong_frame_controls_effective=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
