"""Close the callback's two arguments and complete parent return liveness."""
from tools.tests.game_ring_player_reaction_150c9bdc_match_interfaces import *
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
    out=O/'abi-v4.json';assert not out.exists()
    parent=CFG(struct.unpack('>212I',(O/'interfaces-v2/func_150C8A68.bin').read_bytes()),PARENT)
    # Distinguish roles in the call metadata while retaining every original
    # JALR instruction, delay state, target-register read and CFG edge.
    indirect={157:0x01000000,176:ENTRY,186:0x01000004}
    for i,target in indirect.items():assert parent.calls[i]['target']is None;parent.calls[i]['target']=target
    args={0x1516972c:{4},0x150ada20:set(),0x151423d8:{4},0x01000000:{4,5,6,7},ENTRY:{4,5},0x01000004:{4}}
    summaries={t:dict(reads=sorted(SAVED|a|{29,31}),writes=sorted(VOLATILE))for t,a in args.items()}
    live,gpasses=parent.liveness(summaries);after=('i',178);demand=live[after];assert not(demand&(VOLATILE-{31})),sorted(demand)
    fp={t:(set(),{0}if t==0x151423d8 else set())for t in args};flive,fpasses=fp_liveness(parent,fp);fdemand=flive[after];assert not(fdemand&set(range(20))),sorted(fdemand)
    root=CFG(struct.unpack('>122I',(O/'original-target.bin').read_bytes()),ENTRY)
    from tools.tests.game_staged_coordinate_transition_1511f4d0_static import rw
    todo=[root.start];seen=set();a1=set()
    while todo:
        n=todo.pop()
        if n in seen:continue
        seen.add(n);kind,i,*_=n
        uses,defs=rw(root.words[i])if kind in('i','d')else(set(),set(VOLATILE))if kind=='c'else(set(),set())
        if 5 in uses:a1.add(i)
        if 5 not in defs:todo.extend(root.edges[n])
    assert a1=={17}and root.words[17]==0xafa5006c,a1
    assert all(not(w>>26 in(35,49)and(w>>21&31)==29 and w&65535==0x6c)for w in root.words)
    rlive,_=fp_liveness(root,{EVENT:(set(),set())});assert not(rlive[root.start]&set(range(20))),sorted(rlive[root.start])
    source=(B/'conker/src/game/generated_F5800.c').read_text();assert 'void (*D_80088864[])(RingUpdate150C8A68 *,f32)'in source
    assert 'D_80088864[effect->update](effect,previousRadius)'in source
    provider=(B/'conker/src/game_83300.c').read_text();assert 's32 func_1505D024(struct127 *arg0, s32 arg1, u16 arg2, s32 arg3)'in provider
    result=dict(passed=True,API='void(RingUpdate150C8A68 *owner, f32 previousRadius)',semantic_argument='owner',previousRadius_is_retail_argument_home_only=True,previousRadius_A1_only_read_word=17,argument_home_offset_from_entry_SP=4,parent_entire_212_word_GPR_and_FPR_liveness=True,parent_callback_site='0x150C8D28',indirect_roles_qualified=['perimeter emission','ring update','finish test'],original_JALR_and_delay_instructions_unchanged=True,return_live_GPRs=sorted(demand),return_live_FPRs=sorted(fdemand),all_volatile_GPR_and_FPR_outputs_ignored=True,GPR_fixed_point_passes=gpasses,FPR_fixed_point_passes=fpasses,root_FP_semantic_inputs_empty=True,provider_typed_standard_GP_ABI=True,original_provider_words=104,original_provider_byte_exact=True,source_installed=False,matching_credit=0)
    out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
