"""Compare fault prefixes in the actual padded retail body, without claiming portable C faults."""

from tools.experiments.game_owner_matrix_emitter_15109fb8_match import *

from tools.tests import game_owner_matrix_emitter_15109fb8_models as g

from tools.tests import test_game_actor_burst_consumer_match as fault

class TargetBoundary(Exception):pass

class Machine(g.Machine):

    def record_call(self,t):

        if t not in g.ARITY:raise TargetBoundary(t)

        super().record_call(t)

def run(words,c,cut=None,remove=None,arg=None,stack=None,write=None):

    q=Machine(words,c);q.cut=cut

    if remove is not None:q.memory.pop(remove,None)

    if arg:

        i,value=arg

        if i<4:q.r[4+i]=value

        else:g.put(q.memory,q.r[29]+4*i,value)

    if stack is not None:q.r[29]=stack
    if write is not None:g.put(q.memory,*write)

    error=None

    try:q.run()

    except fault.AccessBoundary:error=('access-cut',cut)

    except KeyError as ex:error=('unmapped-byte',ex.args)

    except TargetBoundary as ex:error=('invalid-target',ex.args)

    except AssertionError as ex:

        if len(ex.args)!=1 or not isinstance(ex.args[0],tuple)or ex.args[0][0]not in('unmapped store','unmapped read'):raise

        error=('unmapped-memory',ex.args[0])

    return q,error

def state(q,e):return e,q.memory,q.r,q.f,q.hi,q.lo,q.fcsr,q.condition,q.trace,q.calls,q.observations,q.current_pc,q.delay_of

def main():

    original=struct.unpack('>227I',(O/'original-target.bin').read_bytes())

    b,r=payload(O/'selected-v13-generated.o',FN);selected=tuple(bound_blob(b,r,SYMBOLS));assert original==selected

    c=g.Case(seed=7,phase=8,rm=2,mutation=31,emit=0,update=0,initial_phase=g.fp.bits(4.5));normal,error=run(original,c);assert error is None

    cuts=normal.all_accesses

    for i in range(cuts+1):

        a,ae=run(original,c,cut=i);b,be=run(selected,c,cut=i);assert state(a,ae)==state(b,be)

    addresses=sorted({address+j for kind,address,n,value in normal.trace if kind=='R'for j in range(n)})

    sparse=0

    for address in addresses:

        a,ae=run(original,c,remove=address);b,be=run(selected,c,remove=address);assert state(a,ae)==state(b,be);sparse+=ae is not None

    cases=[dict(arg=(0,p)) for p in (0,0x40000000,0xfffffff0)]
    cases +=[dict(stack=p) for p in (0,0x40000000,0xfffffff0)]
    cases +=[dict(write=(g.STATE+j,index,1)) for j in (12,13) for index in (3,127,128)]
    cases +=[dict(write=(p,0,4)) for p in (g.EMITTERS,g.UPDATES)]
    invalid=unused=0

    for case in cases:

        a,ae=run(original,c,**case);b,be=run(selected,c,**case);assert state(a,ae)==state(b,be)

        invalid+=ae is not None;unused+=ae is None

    bad=list(selected);bad[27]+=4;q,e=run(tuple(bad),c);assert state(q,e)!=state(normal,error)

    row=dict(function=FN,actual_padded_body_literal_retail=True,access_cut_pairs=cuts+1,sparse_byte_pairs=len(addresses),

        sparse_faults=sparse,invalid_effect_stack_selector_and_target_pairs=len(cases),invalid_faults=invalid,

        nonfaulting_invalid_probes=unused,all_boundary_memory_register_FP_state_and_access_call_prefixes_equal=True,

        effective_control='shifted-initial-phase-store',raw_instruction_fault_parity_and_portable_C_fault_semantics_not_claimed=True,

        source_installed=False,matching_credit=0)

    (O/'faults-v18.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
