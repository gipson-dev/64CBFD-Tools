"""Instruction-derived bit-domain proof and explicit o32 dead-return-register audit."""
from tools.experiments.game_two_segment_particle_emitter_1510a40c_match import *
from collections import deque

def gpr(w):
    op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63
    if not w:return set(),set()
    if op==0:
        if fn==0:return {rt},{rd}
        if fn==8:return {rs},set()
        if fn==9:return {rs},{rd}
        if fn==18:return set(),{rd}
        if fn==25:return {rs,rt},set()
        assert fn in(33,35,36,37,43),(hex(w),fn)
        return {rs,rt},{rd}
    if op in(4,5,20,21):return {rs,rt},set()
    if op==1:
        assert rt in(0,1,2,3);return {rs},set()
    if op in(9,12,13):return {rs},{rt}
    if op==15:return set(),{rt}
    if op==3:return set(),{31}
    if op in(32,33,35,36):return {rs},{rt}
    if op in(40,41,43):return {rs,rt},set()
    if op in(49,53,57,61):return {rs},set()
    if op==17:
        if rs==4:return {rt},set()
        if rs==0:return set(),{rt}
        assert rs in(8,16);return set(),set()
    raise AssertionError(('Unknown GPR operation',hex(w)))

def atom(i):return 0 if i==0 else('input',i)
def bit(x,mask=1):return ('bit',x)if mask==1 else('and',x,mask)
def ult(a,b):
    if a==0 and isinstance(b,tuple)and b[0]=='bit':return b
    if b==0:return 0
    return ('ult',a,b)
def step(state,w):
    r=dict(state);op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63
    if not w:return r
    if op==12:r[rt]=bit(r[rs],w&65535)
    elif op==9:r[rt]=('add32',r[rs],((w&65535)^0x8000)-0x8000)
    elif op==0 and fn==37:
        assert rt==0;r[rd]=r[rs]
    elif op==0 and fn==43:r[rd]=ult(r[rs],r[rt])
    elif op==3:r[31]=('same-call-continuation',196)
    else:raise AssertionError(('Unsupported symbolic instruction',hex(w)))
    r[0]=0;return r

def selector_equal(raw,retail,delay):
    a=b={i:atom(i)for i in range(32)}
    for w in raw:a=step(a,w)
    for w in retail:b=step(b,w)
    # The same JAL executes at word194 in both streams, then word195 is its
    # real delay instruction. Compare at callee entry, after that overwrite.
    a=step(step(a,0x0c000000),delay);b=step(step(b,0x0c000000),delay)
    return a==b

def false_tail(words,start=252):
    pending=deque([(start,frozenset((5,16)))]);seen=set();returns=[]
    def execute(w,d):
        reads,writes=gpr(w);assert not(reads&d),('Different register read on null-matrix tail',reads&d,hex(w));return frozenset(d-writes)
    while pending:
        pc,d=pending.popleft()
        if(pc,d)in seen:continue
        seen.add((pc,d));assert 252<=pc<281
        w=words[pc];op,rs,rt,fn=w>>26,w>>21&31,w>>16&31,w&63
        d=execute(w,d)
        if op==0 and fn==8:
            assert rs==31;d=execute(words[pc+1],d);assert d=={5};returns.append(d);continue
        fpbranch=op==17 and rs==8
        if op in(4,5,20,21)or fpbranch:
            imm=((w&65535)^0x8000)-0x8000;target=pc+1+imm
            likely=op in(20,21)or fpbranch and rt in(2,3)
            outcomes=(True,)if op==4 and rs==rt==0 else(False,True)
            for take in outcomes:
                nextd=d if likely and not take else execute(words[pc+1],d)
                pending.append((target if take else pc+2,nextd))
        else:assert op!=3;pending.append((pc+1,d))
    assert returns;return len(seen)

def certify(blob,refs,normalized,nrefs):
    w=list(struct.unpack('>281I',blob));z=list(struct.unpack('>281I',normalized));assert refs==nrefs
    assert [i for i,(a,b)in enumerate(zip(w,z))if a!=b]==[53,54,192,193]
    assert w[52]==z[52]==0x104000c7 and w[55]==z[55]==0x0c000000
    assert w[194]==z[194]==0x0c000000 and refs[194*4]==[('R_MIPS_26','func_150ADA68')]
    assert w[195]==z[195]==0x01208025 and selector_equal(w[192:194],z[192:194],w[195])
    a=b={i:atom(i)for i in range(32)}
    for x in w[53:55]:a=step(a,x)
    for x in z[53:55]:b=step(b,x)
    assert a==b,'Non-null matrix helper entry differs'
    a=b={i:atom(i)for i in range(32)};a[2]=b[2]=0;a=step(a,w[53]);b=step(b,z[53])
    assert {i for i in range(32)if a[i]!=b[i]}=={5,16}
    states=false_tail(w);assert false_tail(z)==states
    caller=struct.unpack('>45I',(O/'original-caller-func_15149264.bin').read_bytes())
    assert all(5 not in gpr(x)[0]for x in caller),'Caller directly observes A1'
    controls=[]
    for name,raw,delay in(('mask-three',[w[192]|2,w[193]],w[195]),('reversed-Boolean-test',[w[192],(16<<21)|(9<<11)|43],w[195]),('missing-common-delay-overwrite',w[192:194],0)):
        assert not selector_equal(raw,z[192:194],delay),name;controls.append(name)
    bad=list(z[53:55]);bad[0]+=4;a=b={i:atom(i)for i in range(32)}
    for x in w[53:55]:a=step(a,x)
    for x in bad:b=step(b,x)
    assert a!=b;controls.append('wrong-matrix-byte-offset')
    bad=list(w);bad[253]=(5<<21)|(4<<11)|37
    try:false_tail(bad)
    except AssertionError:controls.append('null-tail-read-of-A1')
    else:raise AssertionError('Ineffective A1-liveness control')
    return dict(function=FN,raw_and_retail_words=281,frame=328,guards=4,all_other_277_words_and_all_bindings_literal_identical=True,selector_pair_symbolic_all_32_bit_inputs=True,Boolean_range_is_exactly_zero_or_one=True,common_call_word=194,common_overwrite_delay_word=195,complete_GPR_FPR_memory_HILO_CSR_PC_equal_at_helper_entries=True,non_null_matrix_group_is_exact_two_word_permutation=True,null_tail_CFG_states=states,null_tail_has_no_helper_calls_or_different_input_reads=True,null_tail_S0_restored_from_same_saved_slot=True,raw_null_matrix_return_difference_only_o32_caller_saved_A1=True,raw_all_return_GPR_identity_not_claimed_on_null_matrix_path=True,normalized_retail_return_state_is_literal_exact=True,complete_original_dispatcher_has_no_A1_reads=True,static_instruction_bijection_not_claimed_for_Boolean_identity=True,FP_rewrite_or_commutation=False,source_installed=False,matching_credit=0,effective_controls=controls)
