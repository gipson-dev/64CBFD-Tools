"""Certify one saved-register cycle and two independent instruction schedules."""
from tools.experiments.game_view_channels_150e1860_match import *
from collections import Counter
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
LABEL='candidate-v7-0-implicit';RAW=O/(LABEL+'-owner.o')

def assemble(text,label):
    p=O/(label+'.s');obj=p.with_suffix('.o');assert not p.exists()and not obj.exists();p.write_text(text)
    cmd=list(json.loads((O/'baseline-v4-commands.json').read_bytes())['expanded_frozen_recipe'][-1])
    cmd[cmd.index('-o')+1]=relative(obj);cmd[-1]=relative(p)
    q=subprocess.run(cmd,cwd=C,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
    assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout+q.stderr)
    return obj

def mapped(word):
    op=word>>26;swap=lambda r:30 if r==22 else 22 if r==30 else r
    if op==0:
        assert word&63==37
        return (word&~((31<<21)|(31<<16)|(31<<11)))|(swap(word>>21&31)<<21)|(swap(word>>16&31)<<16)|(swap(word>>11&31)<<11)
    assert op in(4,5,9,13,15),hex(word)
    return(word&~((31<<21)|(31<<16)))|(swap(word>>21&31)<<21)|(swap(word>>16&31)<<16)

def effects(w):
    op=w>>26;rs=w>>21&31;rt=w>>16&31;rd=w>>11&31
    if op==0:
        if w&63==37:return{rs,rt}-{0},{rd}-{0},set(),set()
        raise AssertionError(hex(w))
    if op in(9,13):return{rs}-{0},{rt}-{0},set(),set()
    if op==0x23:return{rs}-{0},{rt}-{0},set(),set()
    if op==0x2B:return{rs,rt}-{0},set(),set(),set()
    if op==0x39:return{rs}-{0},set(),{rt},set()
    if op==0x31:return{rs}-{0},set(),set(),{rt}
    if op==0x11 and rs==0:return set(),{rt}-{0},{rd},set()
    raise AssertionError(hex(w))

def certificate(raw,truth):
    assert len(raw)==len(truth)==147
    changed_roles=(30,34,41,51,52,108)
    normalized=list(raw)
    sx=lambda w:((w&65535)^32768)-32768
    assert raw[28]&0xFFFF0000==truth[28]&0xFFFF0000==0x3C120000
    assert raw[29]&0xFFFF0000==truth[29]&0xFFFF0000==0x3C170000
    assert raw[39]&0xFFFF0000==truth[37]&0xFFFF0000==0x26520000
    assert raw[40]&0xFFFF0000==truth[36]&0xFFFF0000==0x26F70000
    base=(((raw[28]&65535)<<16)+sx(raw[39]))&0xFFFFFFFF
    original_base=(((truth[28]&65535)<<16)+sx(truth[37]))&0xFFFFFFFF
    intended=(base+16)&0xFFFFFFFF
    original_end=(((truth[29]&65535)<<16)+sx(truth[36]))&0xFFFFFFFF
    raw_end=(((raw[29]&65535)<<16)+sx(raw[40]))&0xFFFFFFFF
    assert base==original_base and original_end==intended
    assert(raw[40]&65535)==(intended&65535)
    assert raw[29]&65535==raw[28]&65535
    end_hi=((intended+32768)>>16)&65535
    assert truth[29]==0x3C170000|end_hi
    # Distinct E0 binding is one of the declared 17 guards. GNU groups both
    # pending D0 HIs with its first LO; a shared D0+16 LO need not carry into
    # the second HI at a signed-low boundary. Normalize the binding explicitly,
    # deriving its high half from the legal C array end, never an arbitrary word.
    normalized[29]=0x3C170000|end_hi
    end_proof=dict(base=base,intended_end=intended,raw_grouped_end=raw_end,
                   raw_end_matches_C_under_this_layout=raw_end==intended,
                   guarded_distinct_end_binding_matches_C=True,
                   raw_rebase_identity_claimed_only_when_end_address_matches=True)
    for i in changed_roles:
        assert raw[i]!=mapped(raw[i]);normalized[i]=mapped(raw[i])
    # These are the complete computational uses/definitions of the two roles;
    # their original prologue saves and epilogue restores remain literal.
    uses=[]
    for i,w in enumerate(raw[16:128],16):
        op=w>>26;rs=w>>21&31;rt=w>>16&31;rd=w>>11&31
        fields=({rs,rt,rd}if op==0 else{rs,rt}if op in(4,5,9,13,15)else set())
        if fields&{22,30}:uses.append(i)
    assert uses==list(changed_roles),uses
    groups=((33,42),(56,60))
    proofs=[]
    for lo,hi in groups:
        before=normalized[lo:hi];after=truth[lo:hi]
        assert Counter(before)==Counter(after)and len(set(before))==len(before)
        ef=[effects(w)for w in before]
        for i,a in enumerate(ef):
            for b in ef[i+1:]:
                assert not(a[1]&(b[0]|b[1])or b[1]&(a[0]|a[1])or a[3]&(b[2]|b[3])or b[3]&(a[2]|a[3]))
        # First interval has only one memory access, the flags store.
        # Second has one stack store and two external loads; require ABI frame
        # disjointness, not arbitrary binary aliases of globals with SP homes.
        memory=[w>>26 for w in before if w>>26 in(0x23,0x2B,0x31,0x39)]
        assert memory==([0x2B]if lo==33 else[0x23,0x39,0x31]),memory
        normalized[lo:hi]=after
        proofs.append(dict(indices=[lo,hi],same_instruction_multiset=True,register_and_FPR_dependencies_pairwise_independent=True,memory_opcodes=memory))
    assert tuple(normalized)==tuple(truth)
    assert all(raw[i]==truth[i]for i in range(147)if i not in {29}|set(changed_roles)|{j for lo,hi in groups for j in range(lo,hi)})
    return dict(array_end_binding=end_proof,saved_register_cycle=[22,30],complete_computational_role_indices=list(changed_roles),original_saved_register_homes_unchanged=True,independent_schedules=proofs,required_memory_contract='valid O32 private frame disjoint from complete view and fixed global arrays',raw_private_fault_state_identity_claimed=False,register_values_and_memory_effects_unchanged_under_contract=True)

def main():
    dest=O/'schedule-v11.json';assert not dest.exists()
    text=(O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN)
    original=O/'original-reference-v11.o'
    if not original.exists():original=assemble(text,'original-reference-v11')
    else:assert(O/'original-reference-v11.s').read_text()==text and not(O/'original-reference-v11.log').read_bytes()
    data,refs=payload(RAW,FN);gold,gr=payload(original,FN)
    raw=bound_blob(data,refs,SYMBOLS);truth=struct.unpack('>147I',(O/'original-target.bin').read_bytes())
    assert struct.pack('>147I',*bound_blob(gold,gr,SYMBOLS))==(O/'original-target.bin').read_bytes()
    proof=certificate(raw,truth)
    assert SYMBOLS['D_800889D0']+16==SYMBOLS['D_800889E0']
    rows=[]
    rw=struct.unpack('>147I',data);gw=struct.unpack('>147I',gold)
    rel=lambda at,rr:';'.join(kind+':'+name for kind,name in rr.get(at,[]))or'-'
    for i,(a,b)in enumerate(zip(rw,gw)):
        at=4*i
        if a==b and refs.get(at,[])==gr.get(at,[]):continue
        rows.append(dict(filename=OWNER,function=FN,offset='0x%X'%at,expected='0x%08X'%a,replacement='0x%08X'%b,expected_relocations=rel(at,refs),replacement_relocations=rel(at,gr),note='Normalize view channel saved-register cycle and independent setup schedule',insert_after='',insert_after_relocations='',omit='false'))
    old=(B/'conker/retail_word_patches.us.csv').read_bytes();assert old.endswith(b'\n')
    import io
    buf=io.StringIO(newline='');writer=csv.DictWriter(buf,fieldnames=list(csv.DictReader(old.decode().splitlines()).fieldnames),lineterminator='\r\n');writer.writerows(rows)
    guards=O/'proposed-retail-word-patches-v11.csv';guards.write_bytes(old+buf.getvalue().encode());assert guards.read_bytes().startswith(old)
    assert len(rows)==17 and sum(a!=b for a,b in zip(raw,truth))==16
    row=dict(passed=True,raw_words=147,slot_words=148,alignment_words=1,frame=104,direct_words=131,guard_rows=17,instruction_difference_rows=16,additional_end_symbol_binding_guard=1,legal_C_array_limit='&D_800889D0[4]',retail_end_symbol='D_800889E0',original_and_current_end_symbol_relation_verified=True,independent_rebases_must_preserve_array_end_relation=True,insertions=0,omissions=0,source=LABEL+'.c',source_SHA256=sha(O/(LABEL+'.c')),guard_SHA256=sha(guards),certificate=proof,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
