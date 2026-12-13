"""Actual callback dispatch, literal access cuts and structural dead-path proof."""
from tools.tests.game_view_channels_150e1860_match_model import *
PARENT=0x15130230;TABLE=0x80089670;SCENE=0x50000;POINTER=0x800B0DF0

def cfg(words):
    pending=[(0,None)];seen=set();visited=set()
    while pending:
        i,delay=pending.pop()
        if(i,delay)in seen:continue
        assert 0<=i<len(words),(i,delay)
        seen.add((i,delay));visited.add(i);w=words[i];op=w>>26
        if delay is not None:
            if delay>=0:pending.append((delay,None))
            continue
        if op==0 and w&63==8:
            assert w>>21&31==31
            pending.append((i+1,-1));continue
        if op==3:pending.append((i+1,i+2));continue
        if op in(4,5,0x14,0x15,1):
            target=i+1+((w&65535)^32768)-32768
            rs=w>>21&31;rt=w>>16&31;likely=op in(0x14,0x15)
            outcomes=(True,False)
            if op in(4,0x14)and rs==rt:outcomes=(True,)
            if op in(5,0x15)and rs==rt:outcomes=(False,)
            for taken in outcomes:
                if taken:pending.append((i+1,target))
                elif likely:pending.append((i+2,None))
                else:pending.append((i+1,i+2))
        else:pending.append((i+1,None))
    return visited

def machine(words,c,index=35,broken=False):
    body=list(struct.unpack('>17I',(O/'original-func_15130230-v12.bin').read_bytes()))
    assert body[11:13]==[0x0320F809,0]
    if broken:body[12]=0x00002025
    memory=fixture(c);memory.update({SCENE+i:0xA5 for i in range(32)});memory[SCENE+15]=index;put(memory,POINTER,SCENE)
    memory.update({TABLE+i:b for i,b in enumerate((O/'original-callback-table-v12.bin').read_bytes())})
    return Oracle(body,c,entry=PARENT,connected=dict(zip(range(ENTRY,ENTRY+588,4),words)),memory=memory,arguments=(VIEW,0x87654321))

def main():
    dest=O/'boundaries-v15.json';assert not dest.exists()
    assert json.loads((O/'objects-v14.json').read_bytes())['passed']
    raw,truth=streams();fitted=tuple(bound_blob(*payload(O/'selected-v14-generated.o',FN),SYMBOLS));assert fitted==truth
    count=0;visits=set()
    replies=((0,0,0,0,0),(1,0,0,0,1),(0,1,1,0,0),(1,1,1,1,1),(0xFFFFFFFF,2,0x80000000,1,0xFFFFFFFF))
    for q,mode,phase,rm in itertools.product(replies,(0,7),(0,8),range(4)):
        c=Case(replies=q,mode=mode,phase=phase,fcsr=rm|0x54);pair=[]
        for ws in(raw,truth,fitted):
            m=machine(ws,c).run();expected,calls,observations=reference(m.initial,c)
            assert m.calls==[(ENTRY,(VIEW,))]+calls and m.observations[1:]==observations
            assert public(m.memory)==public(expected)and m.fcsr==c.fcsr
            assert m.r[16:24]==m.before[16:24]and m.r[28:]==m.before[28:]
            pair.append((m.memory,m.r,m.f,m.fcsr,m.hi,m.lo,m.calls,m.observations));visits.update(m.visits)
        assert pair[0]==pair[1]==pair[2];count+=1
    for phase in(0,8):
        m=machine(truth,Case(phase=phase),index=0).run();assert not m.calls and public(m.memory)==public(m.initial)
    try:machine(truth,Case(),broken=True).run()
    except AssertionError as e:assert 'unmapped read'in str(e),str(e)
    else:raise AssertionError('missing-view control was ineffective')
    assert {PARENT+4*i for i in range(17)}<=visits
    cuts=0
    for c in(Case(),Case(replies=(0,0,0,0,0),mode=7,phase=8),Case(colors=(bits(4294967296.),)*4)):
        full=check(truth,c)
        for cut in range(full.all_accesses):
            pair=[]
            for ws in(truth,fitted):
                m=Oracle(ws,c);m.cut=cut
                try:m.run()
                except AccessBoundary:pass
                else:raise AssertionError('missing actual access cut')
                pair.append(state(m))
            assert pair[0]==pair[1];cuts+=1
    reach=cfg(truth);missed=sorted(set(range(147))-reach)
    assert missed==[94,127]
    # A wrong unconditional branch must break each dead-word obligation.
    controls=[]
    for dead in missed:
        found=[]
        for i,w in enumerate(truth):
            if w>>26==4 and w>>21&31==w>>16&31:
                mutant=list(truth);mutant[i]=0
                try:visited=cfg(mutant)
                except AssertionError:continue
                if dead in visited:found.append(i)
        assert found,(dead,'dead-path control ineffective');controls.append(dict(dead_index=dead,unconditional_branch_controls=found))
    row=dict(passed=True,caller_cases=count,caller_runs=3*count,original_caller_words=17,caller_slot_padding_bytes=12,callback_index=35,callback_table_prefix_entries=36,callback_A0_preserved=True,O32_saved_registers_preserved=True,zero_index_gate=True,effective_missing_view_control=True,fitted_original_literal_access_cut_pairs=cuts,raw_fault_identity_claimed=False,structural_dead_word_indices=missed,structural_cfg_reachable_words=len(reach),effective_dead_path_controls=controls,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
