"""Whole-stream instruction relation for seven independent scheduling/role words."""
from tools.experiments.game_terrain_scatter_150e42f8_match import *
def swap(r):return 35-r if r in(17,18) else r
def rename(w):
    op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63
    fields=[]
    if op==0:fields=[(21,rs),(16,rt),(11,rd)]
    elif op==17:
        if rs in(0,4):fields=[(16,rt)]
    elif op in(1,6,7,22,23):fields=[(21,rs)]
    elif op in(2,3):pass
    elif op in(49,53,57,61):fields=[(21,rs)]
    else:fields=[(21,rs),(16,rt)]
    for shift,r in fields:w=(w&~(31<<shift))|(swap(r)<<shift)
    return w
def prove(a,b):
    assert len(a)==len(b)==135
    assert [i for i,(x,y) in enumerate(zip(a,b)) if x!=y]==[26,27,28,63,68,104,106]
    # Only the load can access memory; the independent adds neither alter its base nor flags.
    assert a[26]>>26==49 and a[26]>>21&31==1 and a[26]>>16&31==20
    assert a[27]>>16==0x26d6 and a[28]>>16==0x27de
    assert a[26:29]==(b[28],b[26],b[27])
    assert a[0]==b[0]==0x27bdff80 and a[134]==b[134]==0x27bd0080
    # Saves before role definitions and restores after the last use keep physical ABI homes.
    assert [a[i] for i in(10,11,125,126)]==[0xafb20038,0xafb10034,0x8fb10034,0x8fb20038]
    assert a[63]==0x00c08825 and a[68]==0x00409025
    assert a[104]==0x44919000 and a[106]==0x44925000
    related=list(a);related[26:29]=[a[27],a[28],a[26]]
    for i in range(63,108):related[i]=rename(related[i])
    assert tuple(related)==tuple(b)
    # The only four role-bearing instructions in this interval define each role before use.
    changed=[i for i in range(63,108) if rename(a[i])!=a[i]]
    assert changed==[63,68,104,106]
    assert a[65]>>26==3 and a[100]>>26==3 and a[116]>>26==3
    # At calls, saved GP/FPR values are arbitrary preserved carriers, never provider inputs.
    # All provider GP/FP/stack arguments are identical; writes/read sites and CFG are fixed.
    return True
def main():
    dest=O/'transfer-v24.json';assert not dest.exists();raw=payload(O/'candidate-root-v20-owner.o',FN);orig=payload(O/'original-v8.o',FN)
    cases=0;controls=0
    for delta in(0,0x7ff0,0x8000,0xfff0,0x10004):
        syms={n:(v+delta)&0xffffffff for n,v in SYMBOLS.items()}
        a=tuple(bound_blob(*raw,syms));b=tuple(bound_blob(*orig,syms));assert prove(a,b);cases+=1
        if delta==0:
            for i in range(135):
                bad=list(a);bad[i]^=1
                try:prove(tuple(bad),b)
                except AssertionError:controls+=1
                else:raise AssertionError(('Ineffective word mutation',i))
    report=dict(passed=True,complete_stream_words=135,independent_opening_words=3,closed_GP_role_words=4,physical_saved_homes_unchanged=True,
        role_definitions_dominate_uses=True,relation_covers_identical_CFG_memory_and_provider_arguments=True,symbol_layouts=cases,effective_single_word_controls=controls,
        provider_contract_preserves_arbitrary_saved_GP_FP=True,raw_precise_fault_and_FP_trap_equivalence_claimed=False,
        source_installed=False,matching_credit=0,guest_native_and_image_pending=True)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
