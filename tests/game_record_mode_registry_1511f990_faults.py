"""Literal padded-retail fault prefixes; raw C private-frame parity is not claimed."""
import json,struct
from tools.experiments import game_record_mode_registry_1511f990_match as p
from tools.tests import game_record_mode_registry_1511f990_models as g
from tools.tests import test_game_actor_burst_consumer_match as fault

def run(words,c,cut=None,remove=None,arg=None,stack=None):
    q=g.Machine(words,c);q.cut=cut;q.code=fault.TrackedCode(q.code,q)
    if remove is not None:q.memory.pop(remove,None)
    if arg is not None:q.r[4]=arg
    if stack is not None:q.r[29]=stack
    error=None
    try:q.run()
    except fault.AccessBoundary:error=('access-cut',cut)
    except KeyError as ex:error=('unmapped-byte',ex.args)
    except AssertionError as ex:
        if len(ex.args)!=1 or not isinstance(ex.args[0],tuple)or ex.args[0][0]not in('unmapped store','unmapped read'):raise
        error=('unmapped-memory',ex.args[0])
    return q,error
def state(q,e):return e,q.memory,q.r,q.f,q.hi,q.lo,q.fcsr,q.condition,q.trace,q.calls,q.current_pc,q.delay_of

def main():
    original=g.streams()[0];b,r=p.payload(p.O/'selected-v73-generated.o',p.FN);selected=tuple(p.bound_blob(b,r,p.SYMBOLS));assert original==selected;c=g.Case(seed=7,phase=8,rm=2,flags=5,count=4,present=1,peer_flags=0x02020202);normal,error=run(original,c);assert error is None
    for cut in range(normal.all_accesses+1):
        a,e=run(original,c,cut=cut);b,f=run(selected,c,cut=cut);assert state(a,e)==state(b,f),(cut,'access prefix')
    addresses=sorted({a+i for item in normal.trace if item[0]in('R','W')for _,a,n,_ in(item,)for i in range(n)});faults=0
    for at in addresses:
        a,e=run(original,c,remove=at);b,f=run(selected,c,remove=at);assert state(a,e)==state(b,f),(hex(at),'sparse');faults+=e is not None
    failures=0
    for kind in('record','stack'):
        for v in(0,3,0x2f0000):
            kwargs=dict(arg=v)if kind=='record'else dict(stack=v);a,e=run(original,c,**kwargs);b,f=run(selected,c,**kwargs);assert state(a,e)==state(b,f)and e is not None;failures+=1
    bad=list(selected);at=next(i for i,w in enumerate(bad)if w>>26==40 and(w&65535)==0x73);bad[at]+=4;q,e=run(tuple(bad),c);assert e is None and state(q,e)!=state(normal,error)
    row=dict(function=p.FN,actual_padded_body_literal_retail=True,access_cut_pairs=normal.all_accesses+1,sparse_byte_pairs=len(addresses),sparse_faults=faults,invalid_record_and_stack_pairs=failures,all_memory_GPR_FPR_HILO_FP_state_and_access_prefixes_equal=True,effective_control='peer-flags-store-to-valid-wrong-field',raw_fault_parity_or_portable_C_fault_semantics_not_claimed=True,source_installed=False,matching_credit=0)
    (p.O/'faults-v75.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
