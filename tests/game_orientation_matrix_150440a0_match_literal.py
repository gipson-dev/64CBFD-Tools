"""Literal original/raw/fitted state cuts and bounded binary stack aliases."""
from tools.tests.game_orientation_matrix_150440a0_match_model import *
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary

@dataclass(frozen=True)
class LiteralCase(Case):
    address:int=OUTPUT

def state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.events,m.trace,m.all_accesses,m.visits,m.current_pc,m.delay_of,m.observations)

def outcome(words,c,cut=None):
    m=Oracle(words,c);m.cut=cut
    try:m.run();result='return'
    except(AccessBoundary,AssertionError,KeyError,ValueError,ZeroDivisionError,OverflowError)as e:result=type(e).__name__
    return result,m

def main():
    dest=O/'literal-v12.json';assert not dest.exists()and json.loads((O/'objects-v10.json').read_bytes())['passed']
    truth=struct.unpack('>135I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/'candidate-v7-owner.o',FN),SYMBOLS));fit=tuple(bound_blob(*payload(O/'selected-v10-generic.o',FN),SYMBOLS));assert truth==raw==fit
    selected=[replace(c,phase=phase)for c in(cases()[0],cases()[127],cases()[3072],cases()[-1])for phase in(0,8)];cuts=0;vis=set()
    for c in selected:
        result,complete=outcome(truth,c);assert result=='return';vis.update(complete.visits)
        for cut in range(complete.all_accesses):
            a,left=outcome(truth,c,cut);assert a=='AccessBoundary'
            for words in(raw,fit):
                b,right=outcome(words,c,cut);assert b==a and state(left)==state(right),(c,cut)
            cuts+=1
    counts={};aliases=0
    for phase,offset in itertools.product((0,8),range(-112,129,8)):
        c=LiteralCase(seed=17,phase=phase,address=STACK+phase+offset);a,left=outcome(truth,c)
        for words in(raw,fit):
            b,right=outcome(words,c);assert b==a and state(left)==state(right),(phase,offset,a,b)
        counts[a]=counts.get(a,0)+1;aliases+=1
    bad=list(raw);bad[0]^=8;_,left=outcome(truth,selected[0],0);_,right=outcome(bad,selected[0],0);assert state(left)!=state(right),'An actual stack-frame drift must be visible at the first access boundary'
    row=dict(passed=True,ordinary_selected_cases=len(selected),fired_actual_memory_access_cuts=cuts,original_raw_fitted_tracked_register_memory_call_access_states_equal=True,binary_private_stack_aliases=aliases,alias_outcomes=counts,all135_original_instructions_visited=sum(ENTRY<=p<ENTRY+540 for p in vis)==135,effective_first_access_wrong_frame_control=True,all_real_sqrt_leaf_connected=True,no_word_normalization_or_output_masks=True,binary_aliases_only_not_portable_native_stack_alias_or_FCSR_hardware_claim=True,source_installed=False,new_matching_credit=0);dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
