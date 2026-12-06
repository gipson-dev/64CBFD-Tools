"""Closed linear-block equivalence and dead-scratch lifetime to the next helper."""
from tools.experiments.game_owner_weighted_emitter_151094fc_match import *
from tools.tests.game_owner_weighted_emitter_151094fc_normalize import normalize,original,DELTA,WEIGHT,TOTAL
from tools.tests.game_record_hud_151ec3e8_terms import Symbols
from collections import deque
U=lambda v:v&0xffffffff
S16=lambda v:((v&65535)^32768)-32768
def alias(symbols):assert symbols[TOTAL]==U(symbols[WEIGHT]+DELTA),'Broken weight/total alias'
def symbolic(words,refs,s,delta=DELTA,reverse=False):
    base=s.node('WEIGHT-BASE');addresses={WEIGHT:base,TOTAL:s.add(base,delta)};memory=s.node('PUBLIC-MEMORY');rounding=s.node('ENTRY-ROUNDING')
    registers=[s.node('ENTRY-GPR',j)for j in range(32)];registers[0]=0;floating=[s.node('ENTRY-FPR',j)for j in range(32)];floating[0]=s.node('FINITE-RANDOM')
    flags=s.node('ENTRY-CAUSE');sticky={s.node('ENTRY-STICKY')};condition=s.node('ENTRY-CONDITION');reads=[]
    order=list(range(54,61))
    if reverse:order[:4]=[56,57,54,55]
    for i in order:
        w=words[i];op,rs,rt,fs,fd=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31;rel=refs.get(4*i,[])
        if op==15:
            assert len(rel)==1 and rel[0][0]=='R_MIPS_HI16'and w&65535==0
            registers[rt]=('HI16',rel[0][1])
        elif op in(9,49):
            if rel:
                assert len(rel)==1 and rel[0][0]=='R_MIPS_LO16'and registers[rs]==('HI16',rel[0][1])and w&65535==0
                address=addresses[rel[0][1]]
            else:address=s.add(registers[rs],S16(w))
            if op==9:registers[rt]=address
            else:
                value=s.node('READ',memory,address,4);reads.append(('READ',address,4,value));floating[rt]=value
        elif op==17 and rs==16 and w&63==2:
            assert not rel
            a,b=sorted((floating[fs],floating[rt]),key=str);flags=s.node('FINITE-MUL-FLAGS',a,b,rounding);sticky.add(flags);floating[fd]=s.node('FINITE-MUL-VALUE',a,b,rounding)
        else:raise AssertionError(('Unsupported head instruction',i,hex(w)))
    return reads,tuple(registers[j]for j in range(32)if j not in(1,3)),tuple(floating),(rounding,tuple(sorted(sticky)),flags,condition)
def decode(w):
    op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63
    if not w:return set(),set()
    if op==0:
        if fn==0:return{rt},{rd}
        if fn==8:return{rs},set()
        if fn==9:return{rs},{rd}
        if fn in(33,35,37):return{rs,rt},{rd}
    if op in(3,):return set(),{31}
    if op in(4,5,20,21):return{rs,rt},set()
    if op in(9,):return{rs},{rt}
    if op==15:return set(),{rt}
    if op in(32,33,35,36):return{rs},{rt}
    if op in(40,41,43):return{rs,rt},set()
    if op in(49,53,57,61):return{rs},set()
    if op==17:
        if rs==4:return{rt},set()
        if rs==0:return set(),{rt}
        if rs in(8,16):return set(),set()
    raise AssertionError(('Unsupported GPR lifetime instruction',hex(w)))
def dead_scratch(words):
    todo=deque([(61,frozenset((1,3)))]);visited=set();calls=set()
    def execute(i,live):
        uses,defs=decode(words[i]);assert not(uses&live),(i,'unexplained live scratch use',uses&live);return frozenset(live-defs)
    while todo:
        i,live=todo.popleft()
        if(i,live)in visited:continue
        visited.add((i,live));w=words[i];op,rs,rt=w>>26,w>>21&31,w>>16&31
        if op==3 or op==0 and w&63==9:
            execute(i+1,live);calls.add(i);continue
        if op in(4,5,20,21)or op==17 and rs==8:
            live=execute(i,live);target=i+1+S16(w);take=execute(i+1,live);todo.append((target,take));todo.append((i+2,live if op in(20,21)or op==17 and rt&2 else take))
        else:todo.append((i+1,execute(i,live)))
    assert len(calls)==1;return sorted(calls),len(visited)
def main():
    blob,refs=payload(O/'selected-owner-v3.o',FN);normal,nrefs,prov=normalize(blob,refs);truth,trefs=payload(original(),FN);assert(normal,nrefs)==(truth,trefs)
    rw=tuple(bound_blob(blob,refs,SYMBOLS));ow=tuple(bound_blob(truth,trefs,SYMBOLS));assert all(a==b for i,(a,b)in enumerate(zip(rw,ow))if i not in range(54,60))
    alias(SYMBOLS);s=Symbols();left=symbolic(struct.unpack('>211I',truth),trefs,s);right=symbolic(struct.unpack('>211I',blob),refs,s);assert left==right
    # LUI(HI16(a))+signed(LO16(a)) == a modulo 2^32. Exhausting every
    # low half proves the carry cases; adding any high half is a translation.
    cases=0
    for low in range(65536):
        for high in(0,0x80000000,0xffff0000):
            b=U(high+low);a=U(b+DELTA)
            material=lambda x:U(((U(x+0x8000)>>16)<<16)+S16(x))
            assert material(b)==b and material(a)==U(material(b)+DELTA)
            cases+=1
    calls0,states0=dead_scratch(ow);calls1,states1=dead_scratch(rw);assert calls0==calls1
    controls=[]
    for name,kw in(('wrong-total-offset',dict(delta=20)),('reversed-public-loads',dict(reverse=True))):
        assert symbolic(struct.unpack('>211I',blob),refs,s,**kw)!=left;controls.append(name)
    bad=dict(SYMBOLS);bad[TOTAL]+=4
    try:alias(bad)
    except AssertionError:controls.append('broken-total-alias')
    else:raise AssertionError('Ineffective alias control')
    mutant=list(rw);mutant[61]=(9<<26)|(3<<21)|(2<<16)
    try:dead_scratch(tuple(mutant))
    except AssertionError:controls.append('scratch-V1-use-before-helper')
    else:raise AssertionError('Ineffective dead-scratch control')
    row=dict(function=FN,normalization_words=6,raw_and_retail_words=211,frame=200,all_other_205_words_literal_identical=True,all_211_source_words_have_unique_provenance=True,insertions=0,omissions=0,two_ordered_arbitrary_public_reads_equal_under_alias=True,arbitrary_private_frame_and_incoming_homes_untouched=True,all_FPR_values_and_masked_FP_status_equal=True,finite_commutative_multiply_and_flags_axiom=True,GPR_differences_only_AT_and_V1=True,AT_and_V1_dead_until_next_ABI_helper=True,next_helper_word=calls0[0],dead_scratch_CFG_states=[states0,states1],relocation_low_half_cases=cases,all_low_half_carries_exhausted=True,high_half_translation_identity=True,arbitrary_loop_counts_follow_from_same_block_interface_and_identical_remainder=True,effective_controls=controls,raw_intermediate_FP_traps_and_dead_scratch_identity_not_claimed=True,source_installed=False,matching_credit=0)
    (O/'closed-block-proof-v2.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
