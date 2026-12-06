"""Literal padded-retail memory-fault prefixes, without portable-C fault claims."""
import json,struct
from tools.experiments import game_vertex_uv_oscillator_1511d7bc_match as p
from tools.tests import game_vertex_uv_oscillator_1511d7bc_models as g
from tools.tests import test_game_actor_burst_consumer_match as fault

def run(words,c,cut=None,remove=None,arg=None,stack=None,write=None):
    q=g.Machine(words,c);q.cut=cut;q.code=fault.TrackedCode(q.code,q)
    if remove is not None:q.memory.pop(remove,None)
    if arg is not None:q.r[4]=arg
    if stack is not None:q.r[29]=stack
    if write is not None:g.put(q.memory,*write)
    error=None
    try:q.run()
    except fault.AccessBoundary:error=('access-cut',cut)
    except KeyError as ex:error=('unmapped-byte',ex.args)
    except AssertionError as ex:
        if len(ex.args)!=1 or not isinstance(ex.args[0],tuple)or ex.args[0][0]not in('unmapped store','unmapped read'):raise
        error=('unmapped-memory',ex.args[0])
    return q,error
def state(q,e):return e,q.memory,q.r,q.f,q.hi,q.lo,q.fcsr,q.condition,q.trace,q.calls,q.observations,q.entry_states,q.current_pc,q.delay_of
def main():
    original=struct.unpack('>138I',(p.O/'original-target.bin').read_bytes());b,r=p.payload(p.O/'selected-v46-generated.o',p.FN);selected=tuple(p.bound_blob(b,r,p.SYMBOLS));assert selected==original
    c=g.Case(seed=7,phase=8,rm=2,mutation=0,count=3);normal,error=run(original,c);assert error is None
    for cut in range(normal.all_accesses+1):
        a,e=run(original,c,cut=cut);b,f=run(selected,c,cut=cut);assert state(a,e)==state(b,f),(cut,'cut')
    addresses=sorted({a+i for item in normal.trace if item[0]in('R','W')for _,a,n,_ in(item,)for i in range(n)})
    faults=0
    for at in addresses:
        a,e=run(original,c,remove=at);b,f=run(selected,c,remove=at);assert state(a,e)==state(b,f),(hex(at),'sparse');faults+=e is not None
    invalid=[]
    for v in(0,3,0x2f0000):invalid.append(('record',c,dict(arg=v)));invalid.append(('stack',c,dict(stack=v)))
    for off in(0x20,0x24,0x28):
        for v in(0,0x2f0000):invalid.append(('vertex-bank-or-source',g.replace(c,page=int(off==0x24)),dict(write=(g.EFFECT+off,v))))
    invalid.append(('null-UV-allocation',g.replace(c,null_uv=1),{}))
    for v in (3,0x2f0000):invalid.append(('cached-state',g.replace(c,cached=1),dict(write=(g.EFFECT+0x7c,v))))
    failures=0
    for label,case,kwargs in invalid:
        a,e=run(original,case,**kwargs);b,f=run(selected,case,**kwargs);assert state(a,e)==state(b,f),(label,kwargs);assert e is not None;failures+=1
    bad=list(selected);at=next(i for i,w in enumerate(bad) if w>>26==43 and (w&65535)==0x80);bad[at]+=4
    q,e=run(tuple(bad),c);assert e is None and state(q,e)!=state(normal,error),'Ineffective shifted-phase-store control'
    row=dict(function=p.FN,actual_padded_body_literal_retail=True,access_cut_pairs=normal.all_accesses+1,sparse_byte_pairs=len(addresses),sparse_faults=faults,invalid_record_stack_source_bank_and_null_allocator_pairs=failures,all_boundary_memory_GPR_FPR_HILO_FP_state_access_and_call_prefixes_equal=True,effective_control='phase-store-to-valid-record-field',raw_instruction_fault_parity_or_portable_C_fault_semantics_not_claimed=True,bounded_helper_effects_not_hardware_acceptance=True,source_installed=False,matching_credit=0)
    (p.O/'faults-v54.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
