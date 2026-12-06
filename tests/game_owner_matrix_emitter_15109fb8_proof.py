"""Instruction-derived address fusion and both outcomes of conditional loop-copy folding."""
from tools.experiments.game_owner_matrix_emitter_15109fb8_match import *
from collections import deque
from tools.tests.game_record_hud_151ec3e8_terms import Symbols
U=lambda x:x&0xffffffff
S16=lambda x:((x&65535)^32768)-32768
WEIGHT,TOTAL,DELTA='D_800A2504','D_800A251C',24

def alias(s): assert s[TOTAL]==U(s[WEIGHT]+DELTA),'Broken table/total alias'

def head(words,refs,s,delta=24,reverse=False):
    base=s.node('WEIGHT-BASE');addresses={WEIGHT:base,TOTAL:s.add(base,delta)}
    memory=s.node('PUBLIC-MEMORY');rm=s.node('ENTRY-ROUNDING')
    regs=[s.node('ENTRY-GPR',i) for i in range(32)];regs[0]=0
    f=[s.node('ENTRY-FPR',i) for i in range(32)]
    flags=s.node('ENTRY-CAUSE');sticky={s.node('ENTRY-STICKY')};condition=s.node('ENTRY-CONDITION');reads=[]
    order=list(range(47,54))
    if reverse: order[:4]=[49,50,47,48]
    for i in order:
        w=words[i];op,rs,rt,fs,fd=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31
        rel=refs.get(4*i,[])
        if op==15:
            assert len(rel)==1 and rel[0][0]=='R_MIPS_HI16' and w&65535==0
            regs[rt]=('HI16',rel[0][1])
        elif op in (9,49):
            if rel:
                assert len(rel)==1 and rel[0][0]=='R_MIPS_LO16' and regs[rs]==('HI16',rel[0][1]) and w&65535==0
                address=addresses[rel[0][1]]
            else: address=s.add(regs[rs],S16(w))
            if op==9: regs[rt]=address
            else:
                value=s.node('READ',memory,address,4);reads.append(('READ',address,4,value));f[rt]=value
        elif op==17 and rs==16 and w&63==2:
            assert not rel
            # Ordered operands and the same opaque operation preserve all input
            # bits and flags; no finite/commutative FP axiom is invoked.
            flags=s.node('MUL-FLAGS',f[fs],f[rt],rm);sticky.add(flags)
            f[fd]=s.node('MUL-VALUE',f[fs],f[rt],rm)
        else: raise AssertionError(('Unsupported head instruction',i,hex(w)))
    return reads,tuple(regs[i] for i in range(32) if i not in (1,3)),tuple(f),(rm,tuple(sorted(sticky)),flags,condition)

def decode(w):
    op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63
    if not w: return set(),set()
    if op==0:
        if fn==0:return {rt},{rd}
        if fn==8:return {rs},set()
        if fn==9:return {rs},{rd}
        if fn in (33,35,37):return {rs,rt},{rd}
    if op==3:return set(),{31}
    if op in (4,5,20,21):return {rs,rt},set()
    if op==9:return {rs},{rt}
    if op==15:return set(),{rt}
    if op in (32,33,35,36):return {rs},{rt}
    if op in (40,41,43):return {rs,rt},set()
    if op in (49,53,57,61):return {rs},set()
    if op==17:
        if rs==4:return {rt},set()
        if rs==0:return set(),{rt}
        if rs in (8,16):return set(),set()
    raise AssertionError(('Unsupported lifetime instruction',hex(w)))

def dead_scratch(words):
    todo=deque([(54,frozenset((1,3)))]);visited=set();calls=set()
    def execute(i,live):
        uses,defs=decode(words[i]);assert not (uses&live),(i,'live scratch use',uses&live)
        return frozenset(live-defs)
    while todo:
        i,live=todo.popleft()
        if (i,live) in visited:continue
        visited.add((i,live));w=words[i];op,rs,rt=w>>26,w>>21&31,w>>16&31
        if op==3 or op==0 and w&63==9:execute(i+1,live);calls.add(i);continue
        if op in (4,5,20,21) or op==17 and rs==8:
            live=execute(i,live);target=i+1+S16(w);taken=execute(i+1,live)
            todo.append((target,taken));todo.append((i+2,live if op in (20,21) or op==17 and rt&2 else taken))
        else:todo.append((i+1,execute(i,live)))
    assert calls=={67};return len(visited)

def latch(words,condition):
    regs=[('GPR',i) for i in range(32)];regs[0]=0
    fp=tuple(('FPR',i) for i in range(32));memory=('MEMORY',);csr=('CSR',condition);pc=185;visits=[]
    def execute(i):
        w=words[i]
        if not w:return
        assert w>>26==0 and w&63==37 and w>>16&31==0,('Unexpected latch instruction',i,hex(w))
        regs[w>>11&31]=regs[w>>21&31]
    w=words[pc];assert w>>26==17 and w>>21&31==8
    rt=w>>16&31;taken=condition==bool(rt&1);likely=bool(rt&2)
    if taken or not likely:execute(186);visits.append(186)
    pc=186+S16(w) if taken else 187
    if pc==41:execute(41);visits.append(41);pc=42
    assert pc in (42,187),('Wrong common boundary',pc)
    return pc,tuple(regs),fp,memory,csr

def certify(blob,refs,normal,nrefs):
    raw=struct.unpack('>227I',blob);retail=struct.unpack('>227I',normal)
    changed={i for i,(a,b) in enumerate(zip(raw,retail)) if a!=b}
    assert changed==set(range(47,53))|{185,186}
    assert raw[41]==retail[41]==raw[186]==0x02802025 and retail[186]==0
    assert raw[185]==0x4503ff70 and retail[185]==0x4501ff6f
    alias(SYMBOLS);s=Symbols();expected=head(retail,nrefs,s)
    assert head(raw,refs,s)==expected
    states=[dead_scratch(raw),dead_scratch(retail)]
    for condition in (False,True):assert latch(raw,condition)==latch(retail,condition)
    cases=0
    for low in range(65536):
        for high in (0,0x80000000,0xffff0000):
            b=U(high+low);a=U(b+DELTA)
            material=lambda x:U(((U(x+0x8000)>>16)<<16)+S16(x))
            assert material(a)==U(material(b)+DELTA)==a;cases+=1
    controls=[]
    assert head(raw,refs,s,delta=20)!=expected;controls.append('wrong-total-offset')
    assert head(raw,refs,s,reverse=True)!=expected;controls.append('reversed-public-loads')
    wrong=dict(SYMBOLS);wrong[TOTAL]+=4
    try:alias(wrong)
    except AssertionError:controls.append('broken-total-alias')
    else:raise AssertionError('Ineffective alias control')
    bad=list(raw);bad[54]=(9<<26)|(3<<21)|(2<<16)
    try:dead_scratch(bad)
    except AssertionError:controls.append('scratch-use-before-helper')
    else:raise AssertionError('Ineffective lifetime control')
    for label,i,value in (('lost-delay-annul',185,0x4501ff70),('wrong-branch-condition',185,0x4502ff70),
                           ('wrong-entry-target',185,0x4503ff71),('wrong-matrix-source',186,0x02a02025)):
        bad=list(raw);bad[i]=value
        try:same=all(latch(bad,c)==latch(retail,c) for c in (False,True))
        except AssertionError:same=False
        assert not same,label;controls.append(label)
    return dict(function=FN,guards=8,address_group_words=6,loop_CFG_words=2,raw_and_retail_words=227,frame=272,
                all_other_219_words_literal_identical=True,ordered_arbitrary_public_reads_equal=2,
                all_FPR_bits_and_FP_operation_order_preserved=True,no_FP_commutativity_axiom=True,
                private_memory_and_incoming_homes_unchanged=True,AT_V1_only_head_GPR_differences=True,
                dead_scratch_CFG_states=states,next_helper_word=67,low_half_translation_cases=cases,
                six_word_address_group_unique_provenance=True,latch_both_boolean_outcomes_symbolic=True,
                all_GPR_FPR_memory_CSR_and_join_PC_equal_at_latch_boundaries=True,
                first_entry_uses_common_word41_in_both=True,
                latch_boundaries=[42,187],copied_move_role_retained_at_common_entry=True,
                static_word_bijection_not_claimed_for_inverse_delay_copy=True,
                raw_intermediate_PC_retired_count_and_FP_trap_identity_not_claimed=True,
                effective_controls=controls,source_installed=False,matching_credit=0)
