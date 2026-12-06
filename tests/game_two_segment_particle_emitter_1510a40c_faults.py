"""Actual padded retail fault prefixes and separately labeled bounded-provider frontiers."""
from tools.experiments.game_two_segment_particle_emitter_1510a40c_match import *
from tools.tests import game_two_segment_particle_emitter_1510a40c_models as g
from tools.tests import test_game_actor_burst_consumer_match as fault

class TargetBoundary(Exception):pass
class Machine(g.Machine):
    def record_call(self,t):
        if t not in g.ARITY:raise TargetBoundary(('invalid-target',t))
        super().record_call(t)
    def hook(self,t):
        if t==g.TRANSFORM and self.calls[-1][1][2]not in(g.MATRIX+576,g.MATRIX+704):raise TargetBoundary(('matrix-provider-domain',self.calls[-1][1][2]))
        super().hook(t)
def run(words,c,cut=None,remove=None,arg=None,stack=None,write=None):
    q=Machine(words,c);q.cut=cut
    if remove is not None:q.memory.pop(remove,None)
    if arg is not None:q.r[4]=arg
    if stack is not None:q.r[29]=stack
    if write is not None:g.put(q.memory,*write)
    error=None
    try:q.run()
    except fault.AccessBoundary:error=('access-cut',cut)
    except KeyError as ex:error=('unmapped-byte',ex.args)
    except TargetBoundary as ex:error=('bounded-provider-frontier',ex.args)
    except AssertionError as ex:
        if len(ex.args)!=1 or not isinstance(ex.args[0],tuple)or ex.args[0][0]not in('unmapped store','unmapped read'):raise
        error=('unmapped-memory',ex.args[0])
    return q,error
def state(q,error):return error,q.memory,q.r,q.f,q.hi,q.lo,q.fcsr,q.condition,q.trace,q.calls,q.observations,q.entry_states,q.current_pc,q.delay_of
def main():
    original=struct.unpack('>281I',(O/'original-target.bin').read_bytes());b,r=payload(O/'selected-v17-generated.o',FN);selected=tuple(bound_blob(b,r,SYMBOLS));assert selected==original
    c=g.Case(seed=7,phase=8,rm=2,mutation=16,initial_phase=g.fp.bits(4.5));normal,error=run(original,c);assert error is None
    for cut in range(normal.all_accesses+1):
        a,e=run(original,c,cut=cut);b,f=run(selected,c,cut=cut);assert state(a,e)==state(b,f),(cut,'cut')
    addresses=sorted({a+i for _,a,n,_ in normal.trace for i in range(n)});step=max(1,len(addresses)//192);addresses=addresses[::step];faults=0
    for address in addresses:
        a,e=run(original,c,remove=address);b,f=run(selected,c,remove=address);assert state(a,e)==state(b,f),(hex(address),'sparse');faults+=e is not None
    invalid=[]
    for value in(0,3,0x2f0000):invalid.append(('effect',dict(arg=value)))
    for value in(0,3,g.home(c)+0x100000):invalid.append(('stack',dict(stack=value)))
    for value in(0,3,0x2f0000):invalid.append(('owner',dict(write=(g.STATE,value))))
    for value in(1,0x2f0000,0xfffffff0):invalid.append(('matrix-frontier',dict(write=(g.OWNER+468,value))))
    failures=frontiers=0
    for label,kwargs in invalid:
        a,e=run(original,c,**kwargs);b,f=run(selected,c,**kwargs);assert state(a,e)==state(b,f),(label,kwargs);assert e is not None
        failures+=e[0]!='bounded-provider-frontier';frontiers+=e[0]=='bounded-provider-frontier'
    bad=list(selected);assert bad[43]==0xe6240008;bad[43]+=4
    q,e=run(tuple(bad),c);assert e is None and state(q,e)!=state(normal,error),'Ineffective shifted-phase-store control'
    row=dict(function=FN,actual_padded_body_literal_retail=True,access_cut_pairs=normal.all_accesses+1,sparse_byte_pairs=len(addresses),sparse_faults=faults,invalid_effect_stack_owner_pairs=failures,invalid_matrix_provider_frontier_pairs=frontiers,bounded_provider_frontiers_not_claimed_as_CPU_memory_faults=True,all_boundary_memory_GPR_FPR_HILO_FP_state_access_and_call_prefixes_equal=True,effective_control='phase-store-to-valid-rate-field',raw_instruction_fault_parity_or_portable_C_fault_semantics_not_claimed=True,source_installed=False,matching_credit=0)
    (O/'faults-v24.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
