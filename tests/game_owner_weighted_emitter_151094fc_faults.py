from tools.experiments.game_owner_weighted_emitter_151094fc_match import *
from dataclasses import replace
from tools.tests.game_owner_weighted_emitter_151094fc_guest import Machine
from tools.tests import game_owner_weighted_emitter_151094fc_models as g
from tools.tests import test_game_actor_burst_consumer_match as fault
class TargetBoundary(Exception):pass
class FaultMachine(Machine):
    def record_call(self,t):
        if t not in g.ARITY:raise TargetBoundary(t)
        return super().record_call(t)
def run(words,c,cut=None,remove=None,patch=None):
    q=FaultMachine(words,c);q.cut=cut
    if remove is not None:q.memory.pop(remove,None)
    if patch:
        for addr,value,size in patch:g.put(q.memory,addr,value,size)
    error=None
    try:q.run()
    except fault.AccessBoundary:error=('access-cut',cut)
    except KeyError as ex:error=('unmapped-byte',ex.args)
    except TargetBoundary as ex:error=('invalid-target',ex.args)
    except AssertionError as ex:
        if len(ex.args)!=1 or not isinstance(ex.args[0],tuple)or ex.args[0][0]not in('unmapped store','unmapped read'):raise
        error=('unmapped-memory',ex.args[0])
    return q,error
def outcome(q,error):return error,q.memory,q.r,q.f,q.hi,q.lo,q.fcsr,q.condition,q.trace,q.calls,q.observations,q.current_pc,q.delay_of
def main():
    original=struct.unpack('>211I',(O/'original-target.bin').read_bytes());blob,refs=payload(O/'selected-v2-generated.o',FN);selected=tuple(bound_blob(blob,refs,SYMBOLS));assert original==selected
    c=g.Case(seed=5,initial_phase=g.fp.bits(4.5),rm=2,mutation=127,emit=0,update=0);normal,error=run(original,c);assert error is None;cuts=normal.all_accesses
    for i in range(cuts+1):
        a,ae=run(original,c,cut=i);b,be=run(selected,c,cut=i);assert outcome(a,ae)==outcome(b,be)
    addresses=sorted({address+j for kind,address,n,value in normal.trace if kind=='R'for j in range(n)});sparse_faults=0
    for address in addresses:
        a,ae=run(original,c,remove=address);b,be=run(selected,c,remove=address);assert outcome(a,ae)==outcome(b,be);sparse_faults+=ae is not None
    invalid=[]
    for i in(-128,-2,2,127):invalid.append((replace(c,emit=i),None))
    for i in(-128,-2,1,127):invalid.append((replace(c,emit=-1,update=i),None))
    for ptr in(0,0x40000000,0xfffffff0):invalid.append((c,[(g.STATE,ptr,4)]))
    invalid.append((c,[(g.EMITTERS,0,4)]));invalid.append((c,[(g.EMITTERS,0xdeadbeef,4)]));invalid.append((replace(c,emit=-1),[(g.UPDATES,0,4)]))
    invalid_faults=0
    for case,patch in invalid:
        a,ae=run(original,case,patch=patch);b,be=run(selected,case,patch=patch);assert outcome(a,ae)==outcome(b,be);invalid_faults+=ae is not None
    mutant=list(selected);mutant[55]+=4;bad,be=run(tuple(mutant),c);assert outcome(normal,error)!=outcome(bad,be)
    row=dict(function=FN,published_original_and_actual_padded_words_identical=True,access_cut_pairs=cuts+1,sparse_byte_pairs=len(addresses),sparse_faults=sparse_faults,invalid_pointer_selector_and_callback_pairs=len(invalid),invalid_faults=invalid_faults,all_boundary_memory_GPR_FPR_FP_state_accesses_and_call_prefixes_equal=True,effective_control='shifted-weight-address',raw_intermediate_instruction_or_trap_parity_not_claimed=True,guest_fault_model_not_portable_C_fault_semantics=True,source_installed=False,matching_credit=0)
    (O/'faults-v2.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
