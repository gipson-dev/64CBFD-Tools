"""Own-access cuts and sparse faults under the explicit private-frame relation.

These compare effects and normalized literal machine state at the boundary.
Raw register-role correspondence at intermediate PCs belongs to role_proof.py;
physical private addresses, hardware MMU and unmasked FP faults are not equated.
"""
from pathlib import Path
from tools.experiments import game_actor_texture_rotation_15062e24_packet as target_packet
import json,sys
O=target_packet.OUT
from tools.tests.game_actor_texture_rotation_15062e24_reference import *

def boundary(m,kind,allow_complete=False):
    try:m.run()
    except kind as e:return e.args
    if allow_complete:return None
    raise AssertionError(('missing boundary',kind.__name__,m.c,m.cut))

def effects_state(m,delta):
    return (public(m.memory,m.c),canonical_trace(m,delta),m.calls,m.call_observations,
            m.fp,m.fcsr,m.condition,m.hi,m.lo)

def check_three(ms):
    a,b,c=[effects_state(m,d) for m,d in zip(ms,(0,8,0))]
    assert a==b,(ms[0].c,'raw boundary effects')
    assert a==c,(ms[0].c,'normalized boundary effects')
    assert ms[0].memory==ms[2].memory and state(ms[0])==state(ms[2]),(ms[0].c,'normalized literal boundary state')

def rows():
    for pattern in range(10):yield Case(pattern=pattern,vertexCount=3,effects=3 if pattern==7 else 0)
    for alias in range(5):yield Case(pattern=5,alias=alias,vertexCount=1,effects=15)
    for alias in range(4):yield Case(pattern=5,alias=alias,vertexCount=3,connected=True,effects=3)

def main():
    target_packet.prepare()
    programs=streams();cuts=sparse=repaired=0;shape=set()
    for c in rows():
        initial=fixture(c)
        template=Oracle(programs[0],c,memory=initial,retain_initial=False).run()
        for cut in range(template.all_accesses):
            ms=[Oracle(w,c,memory=initial,retain_initial=False) for w in programs]
            for m in ms:m.cut=cut;boundary(m,AccessBoundary)
            check_three(ms);cuts+=1
        # Remove each first byte of each distinct accessed cell, after entry
        # initialization. A private byte is removed at its related raw address.
        seen=set()
        for k,p,n,v in template.trace:
            if (p,n) in seen:continue
            seen.add((p,n));ms=[Oracle(w,c,memory=initial,retain_initial=False) for w in programs];errors=[]
            for index,m in enumerate(ms):
                h=STACK+c.phase;q=p-8 if index==1 and h-4096<=p<h else p
                del m.memory[q]
                e=boundary(m,SparseFault,allow_complete=True)
                if e is None:errors.append(None)
                else:
                    kind,at,size=e[0]
                    errors.append((kind,at+8 if index==1 and h-4096<=at<h else at,size))
            assert errors[0]==errors[1]==errors[2],(c,'sparse boundary',errors)
            check_three(ms)
            if errors[0] is None:compare(ms,c);repaired+=1
            else:sparse+=1
            shape.add((k,n))
        assert initial==fixture(c),'Oracle mutated shared fixture'
        print(json.dumps(dict(pattern=c.pattern,alias=c.alias,connected=c.connected,cuts=cuts,sparse=sparse)),flush=True)
    q=dict(access_cut_groups=cuts,sparse_fault_groups=sparse,callback_repaired_sparse_groups=repaired,streams=3,
        ordered_effect_prefixes_public_bytes_calls_FP_and_modeled_status_equal=True,
        normalized_complete_register_and_memory_state_equal_at_boundaries=True,
        raw_intermediate_register_relation_proved_separately=True,
        raw_physical_stack_addresses_equal_claimed=False,
        own_access_kinds_and_widths=sorted(shape),hardware_MMU_or_unmasked_FP_faults_claimed=False,
        matching_credit=0)
    (O/'faults.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());print(json.dumps(q),flush=True)
if __name__=='__main__':main()
