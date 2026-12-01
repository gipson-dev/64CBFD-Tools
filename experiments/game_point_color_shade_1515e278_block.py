from tools.experiments import game_point_color_shade_1515e278_packet as target_packet
"""Prove only independent schedules and dead o32 temporary-register renaming.

No instruction insertion, omission, value-logic change, local-slot change,
fault-prefix, interruption or hidden-register-observer equivalence is claimed.
The loop proof is an instruction-by-instruction register-permutation induction,
so it preserves arbitrary memory aliases and all integer/HI/LO operations.
"""
from collections import Counter
import json,struct,subprocess
from tools.experiments import game_point_color_shade_1515e278_compile as r

def registers(w):
    op=w>>26;rs,rt,rd=w>>21&31,w>>16&31,w>>11&31
    if op==0:
        fn=w&63
        if fn in(0,2,3):return{rt},{rd}
        if fn in(16,18):return set(),{rd}
        if fn in(24,25,26,27):return{rs,rt},set()
        if fn in(8,9):return{rs},({rd}if fn==9 else set())
        return{rs,rt},{rd}
    if op==15:return set(),{rt}
    if op in(4,5,20,21):return{rs,rt},set()
    if op in(6,7,1,22,23):return{rs},set()
    if op in(2,3):return set(),({31}if op==3 else set())
    if op in(40,41,43):return{rs,rt},set()
    if op in(49,53,57,61):return{rs},set()
    return{rs},{rt}

def rename(w,mapping):
    op=w>>26
    fields=(21,16,11)if op==0 else (16,)if op==15 else ()if op in(2,3)else (21,16)
    for shift in fields:
        old=w>>shift&31
        if old in mapping:w=(w&~(31<<shift))|(mapping[old]<<shift)
    return w

def canonical(words,refs):
    values=list(words);bindings={i:list(v)for i,v in refs.items()}
    token=lambda i:(values[i],tuple(bindings.get(i*4,())))
    # SP+0x60 and the ordinary list-head load commute without writes. The
    # global HI/LO producer/consumer order stays intact in both schedules.
    assert words[6]==0x8FA40060 and words[7]==0x3C0E0000 and words[8]==0x8DCE0000
    assert refs[7*4]==[('R_MIPS_HI16','D_800DCD80')]and refs[8*4]==[('R_MIPS_LO16','D_800DCD80')]
    opening=[token(i)for i in(7,8,6)]
    for i,(w,rs)in zip(range(6,9),opening):values[i]=w;bindings.pop(i*4,None);bindings.update({i*4:list(rs)}if rs else{})
    # The found-path output home is reloaded before all three stores. A0
    # already contains that same pointer from the common branch-delay load.
    assert words[15]==words[16]==0x8FA40070
    for i in range(16,26):values[i]=rename(values[i],{4:9})
    # The two independently relocated address completions commute.
    assert words[34]==0x24420000 and words[35]==0x24630000
    assert refs[34*4]==[('R_MIPS_LO16','D_800DCD20')]and refs[35*4]==[('R_MIPS_LO16','D_800DCD23')]
    values[34],values[35]=values[35],values[34]
    bindings[34*4],bindings[35*4]=bindings[35*4],bindings[34*4]
    # A3 is assigned the secondary-array cursor before its first use; A2's
    # first access is the clamp-value definition. No incoming value survives.
    assert words[63]==0x27A70048
    for reg in(6,7):
        first=next((i,registers(words[i]))for i in range(63,109)if reg in set.union(*registers(words[i])))
        assert reg not in first[1][0]and reg in first[1][1],(reg,first)
    for i in range(63,109):values[i]=rename(values[i],{6:7,7:6})
    for w in words[109:]:assert not({6,7,9}&registers(w)[0])
    assert not any(9 in registers(w)[0]for w in words[44:59])
    return tuple(values),bindings

def main():
    target_packet.prepare()
    original=r.O/'replay-original-target.o';source=r.O/'original-func_1515E278.s'
    p=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(original),str(source)],cwd=r.R,capture_output=True,text=True);assert p.returncode==0 and not(p.stdout or p.stderr),p.stderr
    raw,refs=r.payload(r.O/'selected-owner.o',r.FN);truth,truth_refs=r.payload(original,r.FN)
    words=struct.unpack('>113I',raw);original_words=struct.unpack('>113I',truth)
    expected=canonical(words,refs);assert expected==(original_words,truth_refs),'The closed normalizations do not reproduce every instruction and binding'
    symbols={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
    assert struct.pack('>113I',*r.bound_blob(truth,truth_refs,symbols))==(r.O/'original-func_1515E278.bin').read_bytes()
    changes=[i for i,(a,b)in enumerate(zip(words,original_words))if a!=b or refs.get(i*4,[])!=truth_refs.get(i*4,[])]
    assert len(changes)==18 and words[0]==original_words[0]==0x27BDFFA0
    controls=[]
    for label,index,xor in [('wrong-found-home',16,4),('wrong-loop-byte-source',104,1<<16),('wrong-loop-branch-role',107,1<<21),('unguarded-scale-logic',27,1)]:
        bad=list(words);bad[index]^=xor
        try:assert canonical(bad,refs)==(original_words,truth_refs)
        except AssertionError:controls.append(label)
        else:raise AssertionError(('Ineffective proof control',label))
    bad_refs={i:list(v)for i,v in refs.items()};bad_refs[7*4]=[('R_MIPS_HI16','D_800DCD84')]
    try:assert canonical(words,bad_refs)==(original_words,truth_refs)
    except AssertionError:controls.append('wrong-HI-binding-with-identical-current-literal')
    else:raise AssertionError('Ineffective binding control')
    q=dict(function=r.FN,words=113,frame=96,direct_words_and_bindings=95,checked_words=18,opening_independent_schedule_words=[6,7,8],found_path_dead_register_words=[16,18,21,25],independent_address_schedule_words=[34,35],loop_closed_register_permutation_words=[i for i in changes if 63<=i<109],loop_mapping={'6':7,'7':6},arbitrary_integer_values_and_memory_aliases_preserved_under_register_induction=True,private_slots_and_call_arguments_unchanged=True,terminal_difference_only_dead_o32_temporaries=[6,7,9],complete_instruction_and_binding_identity_after_closed_normalizations=True,effective_controls=controls,insertions=0,omissions=0,source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-block-proof.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
    return q
