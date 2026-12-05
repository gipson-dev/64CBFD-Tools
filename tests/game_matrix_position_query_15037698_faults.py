"""Literal original/normalized access-cut and sparse/alignment prefix states."""
from pathlib import Path
import json,sys
from tools.experiments import game_matrix_position_query_15037698_match as p
R,O=p.R,p.O
from tools.tests import game_matrix_position_query_15037698_execution as e
def run(m):
    try:m.run();return None
    except(e.old.AccessBoundary,e.old.SparseFault,KeyError)as ex:return type(ex).__name__,ex.args
    except AssertionError as ex:
        assert ex.args and isinstance(ex.args[0],tuple)and ex.args[0][0]in('unmapped read','unmapped store','unowned jump'),ex
        return('unowned-edge'if ex.args[0][0]=='unowned jump'else'opaque-sparse'),ex.args
def main():
    original,_,normal=e.streams();cuts=sparse=0;fixtures=[]
    for mode,phase,alias,gate in [(0,0,0,0),(3,8,8,0),(4,0,13,0),(0xffffffff,8,14,0),(0,0,6,2),(1,8,0,1)]:
        c=e.old.Case(mode=mode,phase=phase,coefficient=e.bits(1.),effects=3,returns=(e.bits(0.),e.bits(1.)));fixtures.append((c,*e.fixture(c,alias=alias,gate=gate)))
    for c,memory,args in fixtures:
        base=e.machine(original,c,memory,args).run()
        for cut in range(base.all_accesses+1):
            a,b=[e.machine(w,c,memory,args)for w in(original,normal)];a.cut=b.cut=cut
            assert run(a)==run(b)and e.complete(a)==e.complete(b),('access cut',cut);cuts+=1
        for address,n in sorted({(address,n)for _,address,n,_ in base.trace}):
            a,b=[e.machine(w,c,memory,args)for w in(original,normal)];a.memory.pop(address,None);b.memory.pop(address,None)
            assert run(a)==run(b)and e.complete(a)==e.complete(b),('sparse',address,n);sparse+=1
    extra=[]
    for label,options in [('misaligned-output',dict()),('misaligned-matrix',dict(bank=e.MATRIX+2)),('matrix-output-home-alias',dict(bank=e.old.STACK-4)),('overwritten-return-word',dict(alias=0))]:
        c=e.old.Case(coefficient=e.bits(1.),returns=(e.bits(0.),e.bits(1.)));memory,args=e.fixture(c,**options);args=list(args)
        if label=='misaligned-output':args[6]=e.RESULT+2
        if label=='overwritten-return-word':args[6]=e.old.STACK-104+0x1c
        a,b=[e.machine(w,c,memory,args)for w in(original,normal)];x,y=run(a),run(b);assert x==y and x is not None and e.complete(a)==e.complete(b),(label,x,y);extra.append(dict(case=label,observed=x))
    row=dict(original_normalized_access_cut_pairs=cuts,original_normalized_sparse_pairs=sparse,additional_guest_fault_aliases=extra,literal_complete_register_memory_access_call_FP_FCSR_and_fault_PC_states_equal=True,raw_fault_or_portable_C_fault_or_hardware_exception_claimed=False,source_installed=False,matching_credit=0)
    (O/'fault-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
