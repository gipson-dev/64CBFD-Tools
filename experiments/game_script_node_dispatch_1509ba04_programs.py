"""Two ADDU operand commutations; no scheduling, frame or control-flow changes."""
from pathlib import Path
from tools.experiments import game_script_node_dispatch_1509ba04_packet as target_packet
import hashlib,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
ENTRY=0x1509ba04;RESET=0x1509c228;FINALIZE=0x1509b764;HANDLER=0x150adaf0
SYMBOLS={n:int(n.rsplit('_',1)[1],16) for n in('D_800D2F48','D_800D2E69','D_800D2E4C','D_800D2E70','D_800BE9F0','D_8003C8E0','func_1509C228','func_1509B764','func_150ADAF0')}
def swap(w):
    assert w>>26==0 and w&63==33
    return (w&~((31<<21)|(31<<16)))|((w>>21&31)<<16)|((w>>16&31)<<21)
def normalize(words):
    w=list(words);assert len(w)==103
    for i in(38,78):w[i]=swap(w[i])
    return w
def streams():
    target_packet.prepare()
    q=json.loads((O/'selected.json').read_bytes());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    assert sha(O/'selected-source.c')==q['source_sha256'] and sha(O/'selected-owner.o')==q['owner_sha256']
    blob,refs=payload(O/'selected-owner.o','func_1509BA04');raw=bound_blob(blob,refs,SYMBOLS)
    truth=list(struct.unpack('>103I',(O/'original-function.bin').read_bytes()));norm=normalize(raw);assert norm==truth
    return truth,raw,norm

def prove(truth,raw):
    assert len(truth)==len(raw)==103
    assert [i for i,(a,b) in enumerate(zip(raw,truth)) if a!=b]==[38,78]
    for i in (38,78):
        a,b=raw[i],truth[i]
        assert a>>26==b>>26==0 and a&63==b&63==33
        assert (a&~((31<<21)|(31<<16)))==(b&~((31<<21)|(31<<16)))
        assert (a>>21&31,a>>16&31)==(b>>16&31,b>>21&31)
    assert normalize(raw)==list(truth)

def cfg(words):
    # Calls return to +8 under the common bounded helper contract. Delay-slot
    # nodes are counted but not independently followed as ordinary fallthrough.
    pending=[0];visited=set()
    while pending:
        i=pending.pop()
        if i in visited:continue
        assert 0<=i<len(words);visited.add(i);w=words[i];op=w>>26
        if op in(4,5,6,7,20,21,22,23):
            visited.add(i+1);off=((w&65535)^32768)-32768;pending.append(i+1+off)
            if not(op==4 and w>>21&31==0 and w>>16&31==0):pending.append(i+2)
        elif op==3:visited.add(i+1);pending.append(i+2)
        elif op==0 and w&63==8:visited.add(i+1)
        else:pending.append(i+1)
    return visited
def main():
    target_packet.prepare()
    truth,raw,norm=streams()
    prove(truth,raw)
    for i in(38,78):
        a,b=raw[i],truth[i]
        assert (a&~((31<<21)|(31<<16)))==(b&~((31<<21)|(31<<16)))
        assert (a>>21&31,a>>16&31)==(b>>16&31,b>>21&31)
        # ADDU is untrapped addition modulo2**32; commutation preserves its
        # destination and all other GPR/FPR/HI/LO/FCSR/memory/control state.
    assert [i for i,(a,b) in enumerate(zip(raw,truth)) if a!=b]==[38,78]
    assert all(i not in(38,78) or raw[i]>>26==0 and raw[i]&63==33 for i in range(103))
    controls=[]
    for label,index,mutate in [('destination',38,lambda w:w^(1<<11)),
        ('trapping-signed-add',38,lambda w:(w&~63)|32),
        ('different-input',78,lambda w:w^(1<<21)),('unapproved-other-word',84,lambda w:w^1)]:
        bad=list(raw);bad[index]=mutate(bad[index])
        try:prove(truth,bad)
        except AssertionError:controls.append(dict(control=label,rejected=True))
        else:raise AssertionError(('False proof accepted',label))
    assert cfg(raw)==cfg(truth)==set(range(103))-{85}
    assert raw[21]==0x0d42708a and raw[90]==truth[90]
    q=dict(words=103,frame=80,changed_words=[38,78],proof='Commutativity in Z/(2**32), untrapped ADDU with identical destination',
        instructionwise_complete_state_equivalence=True,no_register_role_or_stack_mapping=True,
        all_other101_words_literal=True,insertions=0,omissions=0,CFG_reachable_words=102,
        unreachable_original_and_compiler_word=85,snapshotted_u16_count_bounds_iterations=65535,
        effective_controls=controls,matching_credit=0)
    (O/'commutation-proof.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());print(json.dumps(q),flush=True)
if __name__=='__main__':main()
