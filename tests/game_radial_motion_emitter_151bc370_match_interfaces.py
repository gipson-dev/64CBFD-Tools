"""Qualify a full-width integer result instead of assuming a void callback."""
from tools.experiments.game_radial_motion_emitter_151bc370_match import *
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG,rw
from tools.tests.game_random_angle_dispatch_1514c858_match_static import fp_liveness

VOL={1,2,3,*range(4,16),24,25,31}
def writers(cfg,reg):
    incoming={n:set()for n in cfg.edges};outgoing={n:set()for n in cfg.edges};changed=True
    while changed:
        changed=False
        for n in cfg.edges:
            value=set().union(*(outgoing[p]for p in cfg.predecessors[n]))if cfg.predecessors[n]else set()
            if n==cfg.start:value.add(('incoming',-1))
            k,i,*_=n;defs=rw(cfg.words[i])[1]if k in('i','d')else VOL if k=='c'else set()
            result={(k,i)}if reg in defs else value
            if incoming[n]!=value or outgoing[n]!=result:incoming[n]=value;outgoing[n]=result;changed=True
    return incoming

def main():
    dest=O/'interfaces-v15.json';assert not dest.exists()
    root=struct.unpack('>132I',(O/'original-target.bin').read_bytes());cfg=CFG(root,0x151BC370)
    arguments={0x150ADA20:[],0x150ADA68:[],0x15143794:[4,5,6,7],0x151A26EC:[4,5,6,7,29]}
    contracts={p:dict(reads=v,writes=sorted(VOL))for p,v in arguments.items()};summary=cfg.incoming_summary(contracts)
    assert set(summary['reads'])=={6,7,29,31},summary
    fp,_=fp_liveness(cfg,{p:(set(),set(range(20)))for p in arguments});assert fp[cfg.start]=={12,14},fp[cfg.start]
    reaching=writers(cfg,2);assert len(cfg.returns)==1 and reaching[cfg.returns[0]]=={('c',126)}
    assert cfg.calls[126]['target']==0x151A26EC
    emission=struct.unpack('>157I',(O/'inventory-v2/func_151A26EC.bin').read_bytes());ecfg=CFG(emission,0x151A26EC);er=writers(ecfg,2)
    assert emission[152]==0x00001025 and all(er[n]=={('i',152)}for n in ecfg.returns)
    # Calls can return arbitrary GPR bits in the transformation/oracle model;
    # returning the provider result preserves them even though retail returns0.
    root_result=dict(recovered_type='s32',source_form='return func_151A26EC(...);',all_root_return_GP2_definitions_from_final_call=sorted(reaching[cfg.returns[0]]),
      final_provider_retail_GP2_zero_at_word=152,all_provider_return_paths_dominated_by_explicit_zero=True,
      arbitrary_injected_provider_results_will_be_preserved=True,void_return_not_assumed=True,parent_GP2_forwarding_cannot_lose_root_result=True)
    # The exact outgoing integer words are retained. A byte/halfword load in
    # the assembly provider alone does not establish its original C formal.
    outgoing=[dict(index=i,offset=hex(16+(i-4)*4),contract=t)for i,t in enumerate([
      'float pattern A','float pattern B','word 20..35; provider reads signed low16','word 55..255; provider reads unsigned low8',
      'word15; provider reads signed low16','word15; provider reads signed low16','word0; provider reads signed low16',
      'wordFFFFFFFF; provider reads signed low8','word203; provider reads unsigned low8','word0; provider reads unsigned low8',
      'word0; provider reads unsigned low8','word0..255 from descriptor+0C; provider reads unsigned low8',
      'word0..255 from descriptor+01; provider reads full32'],start=4)]
    result=dict(passed=True,recovered_root_interface='s32(f32,f32,f32,f32,f32,f32,u8 *)',incoming_GP=summary['reads'],incoming_FP=sorted(fp[cfg.start]),
      root_full_word_argument_homes=[dict(index=2,word=hex(root[2]),offset='SP+0x98'),dict(index=3,word=hex(root[3]),offset='SP+0x9C')],
      original_registered_caller='func_151349D0',root_table_index=4,root_result=root_result,
      RNG_integer_SDK='s32 func_150ADA20(void)',RNG_float_SDK='f32 func_150ADA68(void)',polar_actual_C='void func_15143794(s16,s16,f32,vertex *)',
      emitter_contract='s32(vertex *,vertex *,vertex *,f32,f32,f32,eleven s32 words)',outgoing_stack_words=outgoing,
      narrow_provider_formals_not_inferred_from_loads=True,caller_full_execution_and_native_widths_still_pending=True,
      candidate_compiles=0,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='outgoing_stack_words'}),flush=True)
if __name__=='__main__':main()
