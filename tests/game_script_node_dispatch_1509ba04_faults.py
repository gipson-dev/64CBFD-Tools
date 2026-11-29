"""Literal full-state comparisons at own-access cuts and sparse byte faults."""
from pathlib import Path
from tools.experiments import game_script_node_dispatch_1509ba04_packet as target_packet
import json,sys
O=target_packet.OUT
from tools.tests.game_script_node_dispatch_1509ba04_reference import *
def stop(m,kind,complete=False):
    try:m.run()
    except kind as e:return e.args
    except KeyError as e:
        # Opaque hooks and passive call observations use shared dictionary reads.
        # A removed byte can violate that common contract before an own-access
        # fault. Keep this distinct from modeled guest load/store failures.
        if complete:return ('common-helper-contract-missing-byte',e.args[0])
        raise
    if complete:return None
    raise AssertionError(('Expected boundary',m.c,m.cut,kind.__name__))
def main():
    target_packet.prepare()
    programs=streams();cuts=sparse=repaired=contract=0;shapes=set()
    rows=[Case(count=2,pattern=p,active=p%4,dirty=255,effects=127,phase=8*(p&1))for p in range(8)]
    rows.extend(Case(count=2,alias=a,pattern=3,dirty=255,effects=3)for a in(1,2,3))
    rows.extend(Case(count=4,connected=True,dirty=255,pattern=p,active=p%4,effects=3)for p in(0,1,2,3))
    for c in rows:
        initial=fixture(c);template=Oracle(programs[0],c,memory=initial).run()
        for cut in range(template.all_accesses):
            ms=[Oracle(w,c,memory=initial)for w in programs]
            for m in ms:m.cut=cut;stop(m,AccessBoundary)
            assert state(ms[0])==state(ms[1])==state(ms[2]),(c,'cut',cut);cuts+=1
        for p,n in sorted({(p,n)for _,p,n,_ in template.trace}):
            ms=[Oracle(w,c,memory=initial)for w in programs];errors=[]
            for m in ms:del m.memory[p];errors.append(stop(m,SparseFault,True))
            assert errors[0]==errors[1]==errors[2],(c,'sparse',p,n,errors)
            assert state(ms[0])==state(ms[1])==state(ms[2]),(c,'sparse state',p,n)
            if errors[0] is None:repaired+=1
            elif errors[0][0]=='common-helper-contract-missing-byte':contract+=1
            else:sparse+=1
        shapes|={(k,n)for k,_,n,_ in template.trace}
    q=dict(access_cut_groups=cuts,sparse_fault_groups=sparse,common_helper_contract_boundary_groups=contract,callback_repaired_sparse_groups=repaired,streams=3,
        literal_complete_GPR_FPR_HILO_FCSR_memory_PC_delay_and_trace_equal=True,raw_physical_private_stack_included=True,
        bounded_access_model_only=True,hardware_MMU_claimed=False,own_access_kinds_widths=sorted(shapes),matching_credit=0)
    (O/'faults.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());print(json.dumps(q),flush=True)
if __name__=='__main__':main()
