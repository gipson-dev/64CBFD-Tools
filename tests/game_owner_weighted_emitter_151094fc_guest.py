from tools.experiments.game_owner_weighted_emitter_151094fc_match import *
from tools.tests import game_owner_weighted_emitter_151094fc_models as g
from tools.tests.game_owner_weighted_emitter_151094fc_normalize import normalize,original
class Machine(g.Machine):
    def __init__(self,words,c):
        super().__init__(words,c,raw=False)
def streams():
    a,b=payload(O/'selected-owner-v3.o',FN);n,nr,_=normalize(a,b)
    return(struct.unpack('>211I',(O/'original-target.bin').read_bytes()),tuple(bound_blob(a,b,SYMBOLS)),tuple(bound_blob(n,nr,SYMBOLS)))
def main():
    programs=streams();seen=[set(),set(),set()];segments=set();count=0
    corpus=list(g.corpus())
    for rm in range(4):
        for phase in(0,8):
            corpus.append(g.Case(seed=rm,phase=phase,rm=rm,initial_phase=0x7fc12345,rate=0,emit=-1))
    for c in corpus:
        qs=[]
        for i,words in enumerate(programs):
            q=Machine(words,c).run();segments.update(q.verify());qs.append(q);seen[i]|={pc-ENTRY for pc in q.visits if ENTRY<=pc<ENTRY+844}
        a,b,n=qs
        assert(a.memory,a.r,a.f,a.hi,a.lo,a.fcsr,a.condition,a.trace,a.calls)==(n.memory,n.r,n.f,n.hi,n.lo,n.fcsr,n.condition,n.trace,n.calls)
        assert(a.memory,a.r,a.f,a.hi,a.lo,a.fcsr,a.condition,a.trace,a.calls,a.observations)==(b.memory,b.r,b.f,b.hi,b.lo,b.fcsr,b.condition,b.trace,b.calls,b.observations)
        count+=1
    assert segments==set(range(6))and all(v==set(range(0,844,4))-{100}for v in seen)
    row=dict(function=FN,candidate='candidate-v14',cases=count,executions=count*3,original_raw_normalized=True,raw_words=211,frame=200,reachable_words=210,unreachable_words=[25],all_six_weighted_segments=True,all_four_rounding_modes_and_two_stack_phases=True,quiet_NaN_phase_skip=True,live_alias_tables_owner_matrix_retained_vectors_phase_and_callback_mutations=True,all_memory_GPR_FPR_FP_status_and_root_accesses_equal_in_this_corpus=True,bounded_providers_only=True,full_native_connected_caller_fault_rebase_and_linked_gates_pending=True,source_installed=False,matching_credit=0)
    (O/'semantic-screen-v2.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
