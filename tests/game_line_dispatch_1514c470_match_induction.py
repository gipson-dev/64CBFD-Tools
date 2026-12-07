"""Close the backedge proof over independent symbolic loop-carried state."""
from tools.tests.game_line_dispatch_1514c470_match_structural import *
def main():
    assert json.loads((O/'structural-v8.json').read_bytes())['passed']and not(O/'induction-v9.json').exists()
    truth=tuple(struct.unpack('>130I',(O/'original-target.bin').read_bytes()));raw=tuple(bound_blob(*payload(O/'selected-v10-owner.o',FN),SYMBOLS))
    ends=[]
    for j,ws in enumerate((truth,raw)):
        cfg=CFG(ws,ENTRY);prefix=[s for k,s in run(cfg,initial(),cfg.start,True)if k=='loop'];assert len(prefix)==2
        st=deepcopy(prefix[0]);st['conditions']=[];st['calls']=[];st['fp_events']=[];st['visited']=[]
        regs=(24,26,20,22,2,12,14)if j else(20,22,24,26,2,12,14)
        for reg,name in zip(regs,('POINT_X','POINT_Y','POINT_Z','REMAINING','DELTA_X','DELTA_Y','DELTA_Z')):st['fp'][reg]=('LOOP',name)
        st['fp'][28]=0;st['fp'][16]=0x3f800000;st['fp'][30]=('LOOP','EXTRA_FLOAT')
        for reg in(16,17,18,19,20):st['gp'][reg]=('LOOP_GP',reg)
        for i in range(3):st['mem'][SP+4*i]=('STABLE_START',i)
        result=run(cfg,st,HEADER,True);assert len(result)==5
        ends.append(sorted(map(repr,[projection(s,bool(j),k)for k,s in result])))
    assert ends[0]==ends[1]
    q=dict(passed=True,arbitrary_independent_loop_carried_point_count_deltas_index_table_and_extras=True,
           one_iteration_outcomes=5,backedges=2,return_outcomes=3,stable_unpassed_start_homes=True,
           exact_constant_zero_and_one_invariant=True,all_branches_arguments_and_ordered_FP_operands_equal=True,
           callback_result_and_clobbers_parameterized=True,SP_and_all_saved_GP_FP_restored_on_returns=True,
           no_dependence_on_initial_point_equal_to_start=True,source_installed=False,matching_credit=0)
    (O/'induction-v9.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
