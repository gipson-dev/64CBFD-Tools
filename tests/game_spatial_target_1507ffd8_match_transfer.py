"""Complete allocation relation, private role split, F24 necessity and effective controls."""
from tools.tests.game_spatial_target_1507ffd8_match_selection import *
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_view_render_pass_oracle import STACK

def setup_state(words,raw,seed,symbols):
    r=[(0x91827364+i*0x1020304+seed*0x12345)&0xffffffff for i in range(32)];r[0]=0;r[29]=STACK-(168 if raw else 176);r[17]=0x81100040;f=[0xdead0000+i for i in range(32)];m={}
    values=((21,22,23),(23,21,22),(0xffffffff,0,0x80000000),(0x12345678,0xaabbccdd,0xfedcba98))[seed%4]
    for i,v in enumerate(values):put(m,symbols['D_80086C50']+4*i,v)
    put(m,symbols['D_8009BD04'],(0x49742400,0x7fc12345,0,0xbf800000)[seed%4])
    for w in words:
        op,rs,rt=w>>26,w>>21&31,w>>16&31;off=((w&65535)^32768)-32768
        if op==15:r[rt]=(w&65535)<<16
        elif op==9:r[rt]=(r[rs]+off)&0xffffffff
        elif op==35:r[rt]=read(m,(r[rs]+off)&0xffffffff)
        elif op==43:put(m,(r[rs]+off)&0xffffffff,r[rt])
        elif op==49:f[rt]=read(m,(r[rs]+off)&0xffffffff)
        elif op==17 and rs==4:f[w>>11&31]=r[rt]
        elif op==0 and w&63==37:r[w>>11&31]=r[rs]|r[rt]
        else:raise AssertionError(('Unexpected setup instruction',hex(w)))
        r[0]=0
    return r,f,m

def prove(a,b,refs,truth_refs):
    out,rr,replacements,ins=transfer(a,refs);assert out==b and rr==truth_refs
    assert ins=={10:0xf7b80038,122:0xd7b80038}
    assert b[11:14]==(0xf7b80038,0xf7b60030,0xf7b40028) and b[122:125]==(0xd7b40028,0xd7b60030,0xd7b80038)
    assert b[55]==0x4481c000 and a[59]==0x4481b000
    # The third physical callee-saved pair is genuinely clobbered by the live angle limit.
    assert b[11]>>16&31==24 and b[124]>>16&31==24 and b[55]>>11&31==24
    assert b[106]==0xe7b8001c and a[105]==0xe7b6001c
    assert set(PERM)==set(range(42,64))
    # The source's merged end/output numeric address has only these distinct role uses.
    uses=[]
    for i,w in enumerate(a[42:120],42):
        if w>>26 in(9,35,43,0) and (w>>21&31==18 or w>>16&31==18 or w>>26==0 and w>>11&31==18):uses.append(i)
    assert uses==[46,53,104],uses
    # No source arithmetic is inserted: only preserve/restore external F24:F25.
    assert len(out)==len(a)+2 and all(w>>26 in(61,53) for w in ins.values())
    return True

def main():
    dest=O/'transfer-v16.json';assert not dest.exists();raw=payload(RAW,FN);truth=payload(ORIGINAL,FN);layouts=[]
    for delta in(0,0x7ff0,0x8000,0xfff0,0x10004):layouts.append({n:(v+delta)&0xffffffff for n,v in SYMBOLS.items()})
    for n in('D_80086C50','D_8009BD04','D_800DCE50'):
        syms=dict(SYMBOLS);syms[n]=(syms[n]+0x8004)&0xffffffff;layouts.append(syms)
    controls=0;setups=0
    for j,syms in enumerate(layouts):
        a=tuple(bound_blob(*raw,syms));b=tuple(bound_blob(*truth,syms));assert prove(a,b,raw[1],truth[1])
        for seed in range(8):
            ar,af,am=setup_state(a[42:64],True,seed,syms);br,bf,bm=setup_state(b[43:65],False,seed,syms)
            for x,y in((19,18),(20,19),(21,21),(23,22)):assert ar[x]==br[y],(x,y)
            assert ar[18]==STACK-12 and br[20]==STACK-52
            assert ar[22]==br[23]==STACK-12 and ar[21]==br[21]==STACK-24
            assert ar[15]==br[2] and af[20]==bf[22] and af[22]==bf[24]
            assert [read(am,STACK-24+4*i) for i in range(3)]==[read(bm,STACK-24+4*i) for i in range(3)]
            setups+=1
        if j==0:
            for i in range(133):
                bad=list(a);bad[i]^=1
                try:prove(tuple(bad),b,raw[1],truth[1])
                except AssertionError:controls+=1
                else:raise AssertionError(('Ineffective source control',i))
    report=dict(passed=True,raw_words=133,retail_body_words=135,slot_words=138,trailing_alignment_words=3,raw_frame=168,retail_frame=176,
        symbol_layouts=len(layouts),complete_word_mutation_controls=controls,setup_symbolic_role_cases=setups,
        all_source_words_retained_once=True,only_inserted_operations_are_necessary_F24_pair_preservation=True,
        physical_saved_register_roles_not_renamed=True,FP_live_value_renaming_and_dead_product_reuse_checked=True,
        private_output12_and_group_end_roles_split=True,shared_zero_gate_retarget_requires_first_result_nonzero=True,
        portable_C_private_pointer_numeric_observation_and_precise_fault_equivalence_not_claimed=True,
        guest_native_fullcaller_and_fullimage_pending=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
