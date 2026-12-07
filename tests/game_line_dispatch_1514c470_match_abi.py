"""Qualify all original caller boundaries and the leading-float/stack/context API."""
from tools.tests.game_line_dispatch_1514c470_match_interfaces import *
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import SAVED,rw
from tools.tests.game_mesh_centroid_rotation_151196d4_match_fp_support import fp_rw
VOLATILE={1,2,3,*range(4,16),24,25,31};CALLBACK=0x19010000;RNG=0x150ada68;TRANSFORM=0x15143134
def fp_liveness(cfg,contracts):
    live={n:set()for n in cfg.edges};changed=True;passes=0
    while changed:
        changed=False;passes+=1
        for n,nexts in reversed(list(cfg.edges.items())):
            k,i,*_=n;use,defs=fp_rw(cfg.words[i])if k in('i','d')else contracts[cfg.calls[i]['target']]if k=='c'else(set(),set())
            new=use|(set().union(*(live[v]for v in nexts))-defs)
            if new!=live[n]:live[n]=new;changed=True
    return live,passes
def last_defs(cfg,node,reg,fp=False):
    todo=list(cfg.predecessors[node]);seen=set();out=set()
    while todo:
        n=todo.pop()
        if n in seen:continue
        seen.add(n);k,i,*_=n
        if k in('i','d')and reg in(fp_rw(cfg.words[i])[1]if fp else rw(cfg.words[i])[1]):out.add(i)
        elif k=='c':out.add('call:'+str(i))
        else:todo.extend(cfg.predecessors[n])
    return sorted(out,key=str)
def main():
    p=O/'abi-v4.json';assert not p.exists()and json.loads((O/'interfaces-v2.json').read_bytes())['passed']
    rootwords=struct.unpack('>130I',(O/'original-target.bin').read_bytes());root=CFG(rootwords,ENTRY)
    assert set(root.calls)=={99}and root.calls[99]['target']is None;root.calls[99]['target']=CALLBACK
    rsummary=root.incoming_summary({CALLBACK:dict(reads=sorted(SAVED|{4,5,6,7,29,31}),writes=sorted(VOLATILE))})
    assert set(rsummary['reads'])-set(SAVED)-{31}=={6,7},rsummary
    rf,_=fp_liveness(root,{CALLBACK:(set(),set())});assert rf[root.start]&set(range(20))=={12,14},rf[root.start]
    parents=[];boundaries=[];arguments={ENTRY:{6,7},RNG:set(),TRANSFORM:{4,5,6}}
    gp={t:dict(reads=sorted(SAVED|args|{29,31}),writes=sorted(VOLATILE))for t,args in arguments.items()}
    fp={ENTRY:({12,14},set()),RNG:(set(),{0}),TRANSFORM:(set(),set())}
    for name,count,entry,sites in(('func_150BD740',133,0x150bd740,(82,120)),('func_150C2424',62,0x150c2424,(27,56))):
        ws=struct.unpack('>'+str(count)+'I',(O/'interfaces-v2'/(name+'.bin')).read_bytes());cfg=CFG(ws,entry)
        assert {i for i,c in cfg.calls.items()if c['target']==ENTRY}==set(sites)
        assert {c['target']for c in cfg.calls.values()}<=set(arguments)
        gl,gpasses=cfg.liveness(gp);fl,fpasses=fp_liveness(cfg,fp)
        for i in sites:
            n=('i',i+2);assert not(gl[n]&(VOLATILE-{31})),(name,i,gl[n]);assert not(fl[n]&set(range(20))),(name,i,fl[n])
            # Include the real JAL delay slot when finding each outgoing input.
            callnode=('c',i)
            defs={('F'if isfp else'R')+str(reg):last_defs(cfg,callnode,reg,isfp)for isfp,regs in((False,(6,7)),(True,(12,14)))for reg in regs}
            boundaries.append(dict(parent=name,site=hex(entry+4*i),post_GP_live=sorted(gl[n]),post_FP_live=sorted(fl[n]),argument_last_definitions=defs))
        parents.append(dict(function=name,words=count,GPR_fixed_point_passes=gpasses,FPR_fixed_point_passes=fpasses))
    source=(B/'conker/src/game_EF410.c').read_text();prototype='void func_1514C470(f32, f32, f32, f32, f32, f32, f32, s32, s32, f32, void *, u8);';assert prototype in source
    source=(B/'conker/src/game/generated_176A00.c').read_text();assert 'typedef s32 (*RadialCallback176A00)(s32, s16, f32, f32, f32, f32, f32, f32, u8, u8, f32, s32, f32, s32, u8);'in source
    # Both duplicated parity paths compute the same denominator and FP DAG.
    assert rootwords[41]==0x4610d201 and rootwords[56]==0x4610d101
    assert rootwords[43]==0x46088003 and rootwords[58]==0x46048003
    assert rootwords[29]==0x3c013f80 and rootwords[35]==0x44818000 and rootwords[36]==0x3c013f80 and rootwords[37]==0x44818000
    # Both real non-null contexts are addresses of the parent's live three-float vectors.
    parent=struct.unpack('>133I',(O/'interfaces-v2/func_150BD740.bin').read_bytes())
    assert parent[71]==0x27b8008c and parent[72]==0xafb80028 and parent[109]==0x27a90098 and parent[110]==0xafa90028
    q=dict(passed=True,API=prototype,root_GP_register_arguments=[6,7],root_FP_register_arguments=[12,14],root_stack_words=8,
        selector_formal_preserves_existing_s32_C_prototype_with_explicit_low_u8_index=True,context_preserves_existing_void_pointer_C_prototype=True,
        constructor_context_uses_explicit_SDK32_signed_word_bridge=True,constructor_argument_words=15,constructor_returns_s32_used_for_early_stop=True,
        original_parents=parents,all_four_original_calls=boundaries,all_volatile_GP_and_FP_outputs_ignored=True,
        RNG_guaranteed_F0_result_only_assumed_FP_definition=True,other_FP_clobbers_not_assumed=True,
        both_parity_paths_denominator='count - 1.0f',parity_cast_and_two_FP_schedules_retained_in_reference=True,
        actual_non_null_context_vectors=dict(parent='func_150BD740',entry_SP_offsets=[0x8c,0x98],bytes_each=12),
        stable_unpassed_incoming_and_private_homes_required=True,only_source_game_EF410_parent_currently_byte_exact=True,
        source_installed=False,matching_credit=0,next_candidate_compiled=False,goal_status='active')
    p.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
