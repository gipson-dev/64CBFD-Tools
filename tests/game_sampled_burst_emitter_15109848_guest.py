"""Fresh original/raw/actual-padded semantic screen after the closed normalization proof."""
from tools.experiments.game_sampled_burst_emitter_15109848_match import *
from tools.tests import game_sampled_burst_emitter_15109848_models as g
from tools.tests.game_sampled_burst_emitter_15109848_native_model import corpus
def main():
    original=struct.unpack('>246I',(O/'original-target.bin').read_bytes())
    b,r=payload(O/'selected-owner-v17.o',FN);raw=tuple(bound_blob(b,r,SYMBOLS))
    b,r=payload(O/'selected-v18-generated.o',FN);normalized=tuple(bound_blob(b,r,SYMBOLS));assert original==normalized
    programs=(original,raw,normalized);seen=[set(),set(),set()];count=0
    for c in corpus():
        qs=[]
        for i,words in enumerate(programs):
            q=g.Machine(words,c).run();q.verify();qs.append(q)
            seen[i]|={pc-ENTRY for pc in q.visits if ENTRY<=pc<ENTRY+984}
        def state(q):return q.memory,q.r,q.f,q.hi,q.lo,q.fcsr,q.condition,q.calls,q.observations
        assert state(qs[0])==state(qs[1])==state(qs[2])
        def trace(q):return[v for v in q.trace if not g.home(c)-2048<=v[1]<g.home(c)+256]
        assert trace(qs[0])==trace(qs[1])==trace(qs[2]);count+=1
    assert count==512 and all(s==set(range(0,984,4))for s in seen)
    row=dict(function=FN,cases=count,executions=count*3,original_raw_actual_padded=True,
        all_246_words_reached=True,all_return_memory_GPR_FPR_HILO_FP_state_calls_and_observations_equal=True,
        ordered_public_accesses_equal=True,all_RMs_two_stack_phases_aliases_and_live_provider_mutations=True,
        private_initialization_schedule_is_covered_by_closed_proof=True,bounded_providers_only=True,
        source_installed=False,matching_credit=0)
    (O/'semantic-screen-v23.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
