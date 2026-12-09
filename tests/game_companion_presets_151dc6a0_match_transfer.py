"""Prove the observed permutation preserves every register and memory dependency."""
from tools.experiments.game_companion_presets_151dc6a0_match import *
from collections import Counter

def effects(w):
    op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63
    read={('control',0)};write=set()
    def gp(n):return ('GP',n)
    def fp(n):return ('FP',n)
    if not w:return read,write
    if op==0:
        if fn in (0,2,3):read.add(gp(rt));write.add(gp(rd))
        elif fn in (0x21,0x23,0x25):read.update((gp(rs),gp(rt)));write.add(gp(rd))
        elif fn==0x1b:read.update((gp(rs),gp(rt)));write.update((('HI',0),('LO',0)))
        elif fn in (0x10,0x12):read.add(('HI' if fn==0x10 else 'LO',0));write.add(gp(rd))
        elif fn==8:read.add(gp(rs));write.add(('control',0))
        else:raise AssertionError(('Unsupported SPECIAL effect',hex(w)))
    elif op in (9,12,13):read.add(gp(rs));write.add(gp(rt))
    elif op==15:write.add(gp(rt))
    elif op==3:write.update((('control',0),gp(31)))
    elif op in (35,36,37,40,41,43,49,57):
        read.update((gp(rs),('memory_trace',0)));write.add(('memory_trace',0))
        if op in (35,36,37):write.add(gp(rt))
        elif op in (40,41,43):read.add(gp(rt))
        elif op==49:write.add(fp(rt))
        elif op==57:read.add(fp(rt))
    elif op==17:
        # Conservatively retain all FP operation/transfer order and FCSR effects.
        read.add(('FCSR',0));write.add(('FCSR',0))
        if rs==0:read.add(fp(rd));write.add(gp(rt))
        elif rs==4:read.add(gp(rt));write.add(fp(rd))
        elif rs==16 and fn in (0,2):read.update((fp(rd),fp(rt)));write.add(fp(w>>6&31))
        else:raise AssertionError(('Unsupported COP1 effect',hex(w)))
    else:raise AssertionError(('Unsupported instruction effect',hex(w)))
    read.discard(gp(0));write.discard(gp(0));return read,write

def valid_order(words,order):
    assert sorted(order)==list(range(len(words)))
    position={source:dest for dest,source in enumerate(order)};deps=0
    for i in range(len(words)):
        ri,wi=effects(words[i])
        for j in range(i+1,len(words)):
            rj,wj=effects(words[j]);conflict=bool(wi&(rj|wj) or ri&wj)
            if conflict:
                assert position[i]<position[j],('Read/write dependency inversion',i,j)
                deps+=1
    memory=[i for i,w in enumerate(words) if w>>26 in (35,36,37,40,41,43,49,57)]
    assert [i for i in order if i in set(memory)]==memory
    for i,w in enumerate(words):
        if w>>26==3 or w>>26==0 and w&63==8:
            assert order[i]==i and order[i+1]==i+1,('Call/return or delay changed',i)
    return deps,len(memory)

def main():
    dest=O/'dependency-proof-v7.json';assert not dest.exists()
    report=json.loads((O/'order-v6.json').read_bytes());assert report['passed']
    a,ar=payload(O/'candidate-v20-owner.o',FN);b,br=payload(O/'original-v6.o',FN)
    aw,bw=struct.unpack('>135I',a),struct.unpack('>135I',b)
    order=tuple(report['order'].get(str(i),i) for i in range(135))
    assert tuple(aw[j] for j in order)==bw
    assert {i*4:ar[j*4] for i,j in enumerate(order) if j*4 in ar}==br
    deps,accesses=valid_order(aw,order)
    # Every actual dependent pair is a separate effective adversarial order.
    controls=0
    for i in range(135):
        ri,wi=effects(aw[i])
        for j in range(i+1,135):
            rj,wj=effects(aw[j])
            if not (wi&(rj|wj) or ri&wj):continue
            bad=list(range(135));bad[i],bad[j]=bad[j],bad[i]
            try:valid_order(aw,bad)
            except AssertionError:controls+=1
            else:raise AssertionError(('Ineffective dependency control',i,j))
    assert controls==deps
    result=dict(passed=True,complete_words=135,all_instructions_retained_once=True,
        direct_words=102,schedule_positions=33,GP_renames=0,FP_renames=0,
        private_object_relocations=0,insertions=0,omissions=0,
        register_HI_LO_FCSR_memory_and_control_dependencies=deps,
        effective_dependent_pair_permutation_controls=controls,ordered_memory_accesses=accesses,
        every_read_and_write_order_preserved=True,all_call_return_and_delay_indices_fixed=True,
        preservation_argument='Topological permutation of the identical deterministic instructions; every read/write conflict, conservative FP/FCSR order, memory-event order and call barrier is preserved',
        normally_completing_guest_executions_and_legal_provider_behaviors_qualified=True,
        precise_fault_prefix_register_equality_not_claimed=True,
        independent_guest_native_interfaces_objects_images_and_production_still_required=True,
        source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
