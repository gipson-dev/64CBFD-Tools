"""Prove the closed FPR dataflow on every CFG path and qualify the unused index-cell map."""
from tools.experiments.game_linked_actor_position_150b17dc_match import *
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG,rw
ENTRY=0x150b17dc;SELECTOR=0x1505eeb0;SINE=0x150ad78c;ANGLE=0x1505a630

def contains_undefined(x):
    return isinstance(x,tuple)and(x and x[0]=='UNSPECIFIED' or any(contains_undefined(y)for y in x))

def main():
    assert not(O/'structural-v10.json').exists()
    truth=tuple(struct.unpack('>129I',(O/'original-target.bin').read_bytes()))
    raw=tuple(bound_blob(*payload(O/'selected-v11-owner.o',FN),SYMBOLS));assert len(raw)==129
    old,new=CFG(truth,ENTRY),CFG(raw,ENTRY);assert old.edges==new.edges and old.calls==new.calls
    assert (truth[0],raw[0])==(0x27bdffc0,0x27bdffc0)and(truth[7],raw[7])==(0x27a5003c,0x27a50038)
    selector=tuple(struct.unpack('>17I',(O/'interfaces-v3/func_1505EEB0.bin').read_bytes()))
    scfg=CFG(selector,SELECTOR);assert not scfg.calls
    assert [(i,w)for i,w in enumerate(selector)if w>>26 in(40,41,42,43,46,57,61,63)]==[(13,0xaca60000)]
    assert [i for i,w in enumerate(selector)if 5 in rw(w)[0]]==[13]
    # The two four-byte index cells are private, disjoint from all saved slots,
    # three vector outputs and outgoing arguments, and are never reloaded.
    for words in(truth,raw):
        assert not any(w>>26 in(32,33,34,35,36,37,38,49,53)and w>>21&31==29 and w&65535 in(0x38,0x3c)for w in words)
    common_gp=[];differences={i for i,(a,b)in enumerate(zip(truth,raw))if a!=b};covered=set();paths=[]
    todo=[(old.start,[('ENTRY_FP',i)for i in range(32)],[('ENTRY_FP',i)for i in range(32)],[],[])]
    while todo:
        node,of,nf,history,visited=todo.pop();of=of.copy();nf=nf.copy();history=history.copy();visited=visited.copy()
        kind,i,*_=node;visited.append(node)
        if kind in('i','d'):
            a,b=truth[i],raw[i];op=a>>26;assert b>>26==op
            if op in(49,57):
                assert a&~(31<<16)==b&~(31<<16),(i,hex(a),hex(b))
                af,bf=a>>16&31,b>>16&31
                if op==49:of[af]=nf[bf]=('LOAD',i,a>>21&31,a&65535)
                else:
                    assert of[af]==nf[bf]and not contains_undefined(of[af]),('FP store',i,of[af],nf[bf])
                    history.append(('FP_STORE',i,of[af]))
            elif op==17:
                fmt=a>>21&31;assert fmt==b>>21&31
                fs,ns=a>>11&31,b>>11&31
                if fmt in(0,4):
                    assert a&~(31<<11)==b&~(31<<11),(i,hex(a),hex(b))
                    if fmt==4:of[fs]=nf[ns]=('GP_VALUE',i,a>>16&31)
                    else:
                        assert of[fs]==nf[ns]and not contains_undefined(of[fs]),('MFC1',i,of[fs],nf[ns])
                        history.append(('MFC1',i,a>>16&31,of[fs]))
                else:
                    assert fmt in(16,20)and a&~(0x7fff<<6)==b&~(0x7fff<<6),(i,hex(a),hex(b))
                    fn=a&63;assert fn in(0,1,2,32),('Unmodeled FP operation',i,fn)
                    at,bt=a>>16&31,b>>16&31;fd,nd=a>>6&31,b>>6&31
                    av=(of[fs],of[at])if fn in(0,1,2)else(of[fs],)
                    bv=(nf[ns],nf[bt])if fn in(0,1,2)else(nf[ns],)
                    assert av==bv and not contains_undefined(av),('Ordered FP operands',i,av,bv)
                    of[fd]=nf[nd]=('FP',fmt,fn,*av);history.append(('FP',i,of[fd]))
            else:
                assert a==b or i==7,('Non-FPR difference',i,hex(a),hex(b))
                common_gp.append(i)
            if i in differences:covered.add(i)
        elif kind=='c':
            target=old.calls[i]['target'];formal=(12,)if target==SINE else(12,14)if target==ANGLE else()
            for reg in formal:assert of[reg]==nf[reg]and not contains_undefined(of[reg]),('FP formal',i,reg)
            history.append(('CALL',i,target,tuple(of[r]for r in formal)))
            for r in range(20):of[r]=nf[r]=('UNSPECIFIED',i,r)
            if target==SINE:of[0]=nf[0]=('SINE_RESULT',i)
        elif kind=='r':
            assert of[20:]==nf[20:]==[('ENTRY_FP',r)for r in range(20,32)]
            paths.append(dict(nodes=len(visited),events=len(history),FP_operations=sum(e[0]=='FP'for e in history),calls=[hex(e[2])for e in history if e[0]=='CALL']))
        else:raise AssertionError(node)
        assert len(visited)<200,'Unexpected loop'
        for dest in old.edges[node]:todo.append((dest,of,nf,history,visited))
    assert len(paths)==3 and covered==differences and len(differences)==33,(paths,sorted(differences-covered))
    q=dict(passed=True,all_CFG_paths=len(paths),paths=paths,guard_differences=len(differences),all_guard_words_covered=True,
        same_CFG_and_calls=True,all_GP_operations_identical_except_private_index_pointer=True,
        every_ordered_FP_operation_and_memory_store_and_formal_argument_proved=True,FP_results_and_status_are_parameterized_by_identical_ordered_operations=True,
        no_read_of_unknown_volatile_FP_outputs=True,saved_FPRs_untouched=True,
        private_index_cell_raw=0x38,private_index_cell_retail=0x3c,private_cell_size=4,private_cell_bijection=[0x38,0x3c],
        selector_actual_leaf_words=17,selector_only_A1_use_is_four_byte_index_store=True,selector_does_not_escape_output_pointer=True,
        no_index_reload=True,all_three_vector_outputs_and_saved_slots_disjoint=True,
        original_normalized_literal_fault_equivalence_still_requires_object_and_access_checks=True,
        source_installed=False,matching_credit=0)
    (O/'structural-v10.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
