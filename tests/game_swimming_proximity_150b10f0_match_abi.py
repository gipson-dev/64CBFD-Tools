"""Original complete parent liveness under explicit typed o32 contracts."""
from tools.tests.game_swimming_proximity_150b10f0_match_static import *
VOLATILE={1,2,3,*range(4,16),24,25,31}

def fp_liveness(cfg,contracts):
    live={n:set()for n in cfg.edges};changed=True;passes=0
    while changed:
        changed=False;passes+=1
        for n,nexts in reversed(list(cfg.edges.items())):
            kind,i,*_=n
            uses,defs=fp_rw(cfg.words[i])if kind in('i','d')else contracts[cfg.calls[i]['target']]if kind=='c'else(set(),set())
            new=uses|(set().union(*(live[v]for v in nexts))-defs)
            if new!=live[n]:live[n]=new;changed=True
    return live,passes

def main():
    p=O/'abi-v13.json';assert not p.exists()
    cfg=CFG(struct.unpack('>424I',(O/'entry-packet-v4/func_1504A730.bin').read_bytes()),0x1504a730)
    for i,t in((242,0x1000000),(255,ENTRY),(336,0x1000004)):
        assert cfg.calls[i]['target']is None;cfg.calls[i]['target']=t
    args={0x1508295c:{4,5,6},0x15060f28:{4,5},0x1507d4f8:{4},0x1504c8bc:{4},0x100226f0:{4,5},0x150a11c4:{4},0x150a278c:{4},0x1000000:{4},ENTRY:{4},0x1507e73c:{4},0x1504af10:{4,5,6},0x15085710:{4,5,6},0x1000004:{4},0x15061b4c:set(),0x15080c64:set()}
    summaries={t:dict(reads=sorted(SAVED|a|{29,31}),writes=sorted(VOLATILE))for t,a in args.items()}
    live,gpasses=cfg.liveness(summaries);demand=live[('i',257)];assert not(demand&(VOLATILE-{31})),sorted(demand)
    # No guaranteed FP clobber is assumed at an ordinary call. The explicit
    # contracts are GP-only formal parameter lists; saved FP values remain live.
    flive,fpasses=fp_liveness(cfg,{t:(set(),set())for t in args});fdemand=flive[('i',257)]
    assert not(fdemand&set(range(20))),sorted(fdemand)
    variables=(B/'conker/include/variables.h').read_text();assert 'extern void (*D_80086014[])(s32);'in variables
    source=(B/'conker/include/functions.h').read_text()
    for proto in('u16  func_1505A630(f32 arg0, f32 arg1, s32 arg2);','f32  func_1505A6F8(struct127 *arg0, struct127 *arg1);','void func_1505A184(u16 arg0, f32 arg1, f32 arg2, f32 *arg3, f32 *arg4, f32 *arg5);','void func_1505E650(struct127 *arg0, u16 arg1, f32 arg2, f32 arg3, f32 arg4, f32 arg5, s32 arg6);'):assert proto in source,proto
    root=CFG(struct.unpack('>131I',(O/'original-target.bin').read_bytes()),ENTRY)
    rlive,_=fp_liveness(root,{0x1505a6f8:(set(),{0}),0x1505a630:({12,14},set()),0x1505a184:(set(),set()),0x1505e650:(set(),set())})
    assert not(rlive[root.start]&set(range(20))),sorted(rlive[root.start])
    # Read-before-definition GP proof for the root, including all direct calls.
    helpers={0x1505a6f8:{4,5},0x1505a630:{6},0x1505a184:{4,5,6,7},0x1505e650:{4,5,6,7}}
    root_summary=root.incoming_summary({t:dict(reads=sorted(SAVED|a|{29,31}),writes=sorted(VOLATILE))for t,a in helpers.items()})
    assert set(root_summary['reads'])-set(SAVED)-{31}=={4},root_summary
    result=dict(passed=True,API='void(struct127 *actor)',original_parent_words=424,current_parent_is_nonmatching=True,original_parent_callback_site='0x1504AB2C',post_callback_GPR_live=sorted(demand),post_callback_FPR_live=sorted(fdemand),all_volatile_GPR_and_FPR_outputs_ignored_under_explicit_typed_o32_contracts=True,GP_contracts={hex(t):sorted(a)for t,a in args.items()},parent_nested_contracts_are_GP_only_formal_lists_not_recursive_semantic_qualification=True,no_guaranteed_FP_clobber_assumed=True,parent_GPR_fixed_point_passes=gpasses,parent_FPR_fixed_point_passes=fpasses,root_actual_incoming_GP_arguments=[4],root_actual_incoming_FP_arguments=[],direct_helper_contracts_pin_existing_headers=True,direct_four_helpers_literal_retail=True,whole_ROM_only_pointer_table_slot=16,source_installed=False,matching_credit=0)
    p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
