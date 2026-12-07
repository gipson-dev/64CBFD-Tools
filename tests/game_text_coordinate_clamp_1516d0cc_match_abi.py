"""Original parent return lifetime, real unused A3 home and u16 range arms."""
from tools.tests.game_text_coordinate_clamp_1516d0cc_match_interfaces import *
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import SAVED,rw
from tools.tests.game_mesh_centroid_rotation_151196d4_match_fp_support import fp_rw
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
    p=O/'abi-v3.json';assert not p.exists()and json.loads((O/'interfaces-v2.json').read_bytes())['passed']
    root=CFG(struct.unpack('>133I',(O/'original-target.bin').read_bytes()),ENTRY)
    parent_blob=(O/'interfaces-v2/func_1516CC58.bin').read_bytes();parent=CFG(struct.unpack('>285I',parent_blob),PARENT)
    # The alternate path's unknown helper is maximally conservative. It is not
    # reachable from either positive callback return, so no guessed signature
    # or FP clobber is needed to prove either return boundary.
    args={ENTRY:{4,5,6,7},COS:set(),0x15047d60:set(),0x1501a764:{4,5,6,7}}
    summaries={t:dict(reads=sorted(SAVED|a|{29,31}),writes=sorted(VOLATILE))for t,a in args.items()}
    glive,gpasses=parent.liveness(summaries)
    fp={ENTRY:(set(),set()),COS:({12},{0}),0x15047d60:({12},{0}),0x1501a764:(set(range(20)),set())}
    flive,fpasses=fp_liveness(parent,fp);boundaries=[]
    for i in(67,168):
        assert parent.calls[i]['target']==ENTRY;n=('i',i+2)
        gd,fd=glive[n],flive[n];assert not(gd&(VOLATILE-{31})),(i,sorted(gd));assert not(fd&set(range(20))),(i,sorted(fd))
        boundaries.append(dict(site=hex(PARENT+4*i),post_call_live_GP=sorted(gd),post_call_live_FP=sorted(fd)))
    incoming=root.incoming_summary({COS:dict(reads=sorted(SAVED|{29,31}),writes=sorted(VOLATILE))})
    assert set(incoming['reads'])-set(SAVED)-{31}=={4,5,6,7},incoming
    rlive,_=fp_liveness(root,{COS:({12},{0})});assert not(rlive[root.start]&set(range(20)))
    # Enumerate uses of the incoming A3 value until any definition kills it.
    todo=[root.start];seen=set();uses=set()
    while todo:
        n=todo.pop()
        if n in seen:continue
        seen.add(n);kind,i,*_=n
        readset,defs=rw(root.words[i])if kind in('i','d')else(set(),VOLATILE)if kind=='c'else(set(),set())
        if 7 in readset:uses.add(i)
        if 7 not in defs:todo.extend(root.edges[n])
    assert uses=={2}and root.words[2]==0xafa7003c,uses
    assert not any(w>>26 in(35,49)and w>>21&31==29 and w&65535==0x3c for w in root.words)
    unreachable=[]
    for load,branch,reg,arm in((4,9,14,(11,12,13)),(14,18,15,(20,21,22))):
        w=root.words[load];assert w>>26==37 and w>>16&31==reg
        w=root.words[branch];assert w>>26==1 and w>>21&31==reg and w>>16&31==1
        assert all(reg not in rw(root.words[j])[1]for j in range(load+1,branch+1))
        assert branch+1+((w&65535)^32768)-32768==arm[-1]+1
        unreachable.extend(arm)
    structural=sorted(set(range(133))-{n[1]for n in root.edges if n[0]in('i','d')});assert structural==[82,103,131,132]
    result=dict(passed=True,ABI='void(record *, f32 *x, f32 *y, unused A3 argument)',fourth_argument_exact_type_still_pending_call_site_value_proof=True,unused_A3_only_read_word=2,unused_A3_home_from_entry_SP=12,no_semantic_incoming_FPRs=True,original_parent_words=285,current_parent_nonmatching=True,positive_original_calls=boundaries,all_volatile_GPR_and_FPR_outputs_ignored=True,alternate_helper_unknown_GP4_to7_and_FP0_to19_reads_conservative=True,no_FP_clobber_assumed_for_target_or_alternate_helper=True,parent_GPR_fixed_point_passes=gpasses,parent_FPR_fixed_point_passes=fpasses,u16_conversion_negative_arm_word_indices=unreachable,structurally_unreachable_retained_word_indices=structural,total_proven_unreachable_word_indices=sorted(unreachable+structural),original_cosine_88_words_byte_exact=True,source_installed=False,matching_credit=0,next_candidate_compiled=False,goal_status='active')
    p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
