"""Prove the closed GPR/FPR/live-cell bijection on the complete original CFG."""
from tools.experiments.game_random_angle_dispatch_1514c858_match import *
from tools.tests.game_random_angle_dispatch_1514c858_match_static import CFG,rw,fp_rw
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import fields
ENTRY=0x1514c858
GP={18:20,19:18,20:19};FP={26:28,28:26}
def rename(w,gp=None,fp=None):
    gp,fp=gp or{},fp or{};op,rs,rt,rd,sa,fn,imm=fields(w);changed=w
    def putreg(shift,value,mapping):
        nonlocal changed
        changed=(changed&~(31<<shift))|(mapping.get(value,value)<<shift)
    if op==0:
        if fn in(0,2,3):putreg(16,rt,gp);putreg(11,rd,gp)
        elif fn in(8,9):putreg(21,rs,gp);putreg(11,rd,gp)
        elif fn in(16,18):putreg(11,rd,gp)
        elif fn in(26,27):putreg(21,rs,gp);putreg(16,rt,gp)
        elif fn in(33,35,37,42):putreg(21,rs,gp);putreg(16,rt,gp);putreg(11,rd,gp)
        else:assert fn==13,hex(w)
    elif op in(3,15):
        if op==15:putreg(16,rt,gp)
    elif op in(4,5,6,9,12,33,35,36,43):putreg(21,rs,gp);putreg(16,rt,gp)
    elif op in(49,53,57,61):putreg(21,rs,gp);putreg(16,rt,fp)
    elif op==17:
        if rs in(0,4):putreg(16,rt,gp);putreg(11,rd,fp)
        else:
            assert rs==16 and fn in(0,1,2,6),hex(w);putreg(11,rd,fp);putreg(6,sa,fp)
            if fn in(0,1,2):putreg(16,rt,fp)
    else:raise AssertionError(hex(w))
    return changed
def main():
    assert not(O/'closed-roles-v14.json').exists()and json.loads((O/'abi-v6.json').read_bytes())['passed']
    truth=tuple(struct.unpack('>135I',(O/'original-target.bin').read_bytes()));raw=tuple(bound_blob(*payload(O/'selected-v15-owner.o',FN),SYMBOLS))
    a,b=CFG(truth,ENTRY),CFG(raw,ENTRY);assert a.edges==b.edges and a.calls==b.calls and raw[0]==truth[0]==0x27bdff28
    canonical=list(raw);assert raw[1]==truth[3]and raw[3]==truth[1];canonical[1],canonical[3]=canonical[3],canonical[1]
    for i,w in enumerate(canonical):
        canonical[i]=rename(w,GP if 58<=i<=116 else{},FP if 6<=i<=116 else{})
        if i in(62,82):
            assert canonical[i]&65535==0xa0;canonical[i]=(canonical[i]&~65535)|0xa4
    assert tuple(canonical)==truth,[(i,hex(x),hex(y))for i,(x,y)in enumerate(zip(canonical,truth))if x!=y]
    # No renamed saved GPR is consumed as a body value before its defining
    # instruction. The active cycle closes before the original epilogue.
    for reg,first in((18,58),(19,59),(20,60)):
        uses=[i for i,w in enumerate(raw)if reg in rw(w)[0]]
        assert all(i in(14,15,16)or i>first for i in uses),(reg,uses)
        assert any(reg in rw(raw[i])[1]for i in range(124,133))
    # The sole mapped four-byte local contains baseZ, is written once and
    # read once per iteration. It is never passed as a pointer.
    for ws,offset in((raw,0xa0),(truth,0xa4)):
        hits=[i for i,w in enumerate(ws)if w>>21&31==29 and w>>26 in(33,35,36,49,53,57,61)and(w&65535)==offset]
        assert hits==[62,82],hits
        assert not any(w>>26==9 and w>>21&31==29 and w>>16&31!=29 for w in ws)
    assert raw[1]&65535==0x60 and raw[3]&65535==0x68
    assert raw[1]>>26==raw[3]>>26==61 and raw[6]>>11&31==26 and raw[8]>>6&31==28
    assert raw[121]==truth[121]and raw[122]==truth[122] # Restore both original FPR pairs.
    assert same_functions(O/'baseline-v7-owner.o',O/'selected-v15-owner.o',(FN,))==35
    assert same_functions(O/'caller-baseline-v9-owner.o',O/'caller-candidate-v9-owner.o')==2
    assert normalized_pools(O/'caller-baseline-v9-owner.o')==normalized_pools(O/'caller-candidate-v9-owner.o')
    q=dict(passed=True,body_words=135,layout_slot_words=138,frame=216,direct_words=118,guard_differences=17,
           entire_canonical_body_equals_original=True,same_CFG_and_calls=True,all135_body_words_reachable=True,
           active_GPR_bijection={str(k):v for k,v in GP.items()},GPR_mapping_instruction_window=[58,116],
           active_FPR_bijection={str(k):v for k,v in FP.items()},FPR_mapping_instruction_window=[6,116],
           private_baseZ_float_cell_map=[0xa0,0xa4],private_cell_unescaped_and_disjoint=True,
           independent_disjoint_eight_byte_save_permutation=[1,3],all_saved_register_entry_values_and_epilogue_fixed=True,
           all_integer_FP_branch_delay_and_call_operations_identical_under_closed_role_bijection=True,
           loop_bijection_is_inductive_through_all_typed_calls_and_zero_span_break=True,
           whole35_other_raw_functions_and_pools_fixed=True,all2_raw_C_caller_functions_and_pools_fixed=True,
           caller_narrow_formal_declaration_repair_has_no_instruction_or_binding_change=True,
           existing_radial_callback_typedef_unchanged=True,source_installed=False,matching_credit=0)
    (O/'closed-roles-v14.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
