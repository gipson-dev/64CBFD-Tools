from tools.tests.game_animation_event_walker_1506ad30_match_static_support import *
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG,SAVED
from tools.tests.game_random_angle_dispatch_1514c858_match_static import fp_liveness
from tools.tests.game_mesh_centroid_rotation_151196d4_match_fp_support import fp_rw
class CheckedTransfer(Transfer):
    def signature(self,cut):
        result=super().signature(cut)
        # The return address is loaded before the epilogue cut, so this edge
        # must carry it into the next induction segment as well as the result.
        return result+(self.r[31],)if cut==132 else result
def prove(raw,retail,s,cut):
    a=explore(CheckedTransfer(raw,s,True,cut));b=explore(CheckedTransfer(retail,s,False,cut));assert set(a)==set(b),('Branch/cut partitions',cut)
    for key in a:assert a[key][0]==b[key][0],('Symbolic transfer',cut,key,next((j for j,(x,y)in enumerate(zip(a[key][0],b[key][0]))if x!=y),None))
    return a,b
def live_coverage(words,raw):
    cfg=CFG(words,ENTRY);old=cfg.node_rw
    cfg.node_rw=lambda n,summaries:(frozenset(SAVED|{31}),frozenset())if n[0]=='r'else old(n,summaries)
    gp,_=cfg.liveness({None:dict(reads=[29,31],writes=sorted(VOL))})
    fp={n:set()for n in cfg.edges};changed=True
    while changed:
        changed=False
        for n,nexts in reversed(list(cfg.edges.items())):
            k,i,*_=n
            uses,defs=fp_rw(words[i])if k in('i','d')else(set(),set(range(20)))if k=='c'else({0,*range(20,32)},set())if k=='r'else(set(),set())
            new=uses|(set().union(*(fp[p]for p in nexts))-defs)
            if new!=fp[n]:fp[n]=new;changed=True
    rows=[]
    for cut in sorted(CUTS):
        covered={0,26,27,28,29};floating={*range(24,32)}
        if cut==0:covered=set(range(32));floating=set(range(32))
        if cut in(63,88,96,100,106,115):
            covered|={*range(16,24),30,8 if raw else 7};floating|={20,22}
        if cut==63:covered|={2,3};floating.add(0)
        if cut in(88,96,100,106):covered|={6 if raw else 5,7 if raw else 6}
        if cut in(88,96,100):covered.add(5 if raw else 4)
        if cut==88:covered.add(4 if raw else 2)
        if cut in(88,96)and raw:covered.add(1)
        if cut==100:covered.add(25)
        if cut==115:covered.add(3 if raw else 2)
        if cut==132:covered.add(31);floating.add(0)
        livegp=set(gp[('i',cut)]);livefp=fp[('i',cut)]
        assert livegp<=covered,('Uncovered GP cut input',raw,cut,livegp-covered)
        assert livefp<=floating,('Uncovered FP cut input',raw,cut,livefp-floating)
        rows.append(dict(cut=cut,GP_live=sorted(livegp),FP_live=sorted(livefp),all_live_values_in_relation=True))
    return rows
def main():
    dest=O/'transfer-v52.json';assert not dest.exists();data,ar=payload(O/'candidate-v32-owner.o',FN);truth,br=payload(O/'original-v33.o',FN)
    paths=[];pairs=0;coverage=[set(),set()]
    for group in range(4):
        s=dict(SYMBOLS)
        if group:
            low=(0x7ffc,0x8000,0xfffc)[group-1];s.update({n:0x81000000+j*0x20000+low for j,n in enumerate(DATA)})
        raw=tuple(bound_blob(data,ar,s));retail=tuple(bound_blob(truth,br,s))
        for cut in sorted(CUTS):
            a,b=prove(raw,retail,s,cut);pairs+=len(a);paths.append(dict(binding=group,cut=cut,partitions=len(a)))
            for key in a:coverage[0]|=a[key][1].visited;coverage[1]|=b[key][1].visited
    raw=tuple(bound_blob(data,ar,SYMBOLS));retail=tuple(bound_blob(truth,br,SYMBOLS));live=[live_coverage(retail,False),live_coverage(raw,True)]
    changes=[('mode-mask',0,5,0x30D0007F),('frame',0,0,0x27BDFFA8),('payload-float-address',63,69,(raw[69]&0xffff0000)|12),
      ('payload-global-destination',63,68,(raw[68]&0xffff0000)|4),('gate-predicate',63,73,raw[73]^(1<<26)),
      ('filter-origin',63,87,0x02C02025),('filter-step',88,95,(raw[95]&0xffff0000)|2),
      ('callback-stride',96,97,raw[97]^(1<<6)),('sequence-reload',100,105,(raw[105]&0xffff0000)|0x2c),
      ('sequence-frame',106,108,(raw[108]&0xffff0000)|12),('cursor-store',106,114,(raw[114]&0xffff0000)|0x139),
      ('strict-comparison',115,128,raw[128]^2),('return-address-home',129,131,0x8FBF0048),('stack-restore',132,144,0x27BD0058)]
    controls=[]
    for name,cut,index,value in changes:
        assert raw[index]!=value;bad=list(raw);bad[index]=value
        try:prove(tuple(bad),retail,SYMBOLS,cut)
        except AssertionError as e:
            assert e.args and e.args[0][0]in('Symbolic transfer','Branch/cut partitions','Invariant constant'),(name,str(e))
            controls.append(dict(name=name,cut=cut,index=index,reason=str(e)[:240]))
        else:raise AssertionError(('Ineffective instruction control',name))
    # A copy from an adjacent word must not receive the self-copy forwarding law.
    m=CheckedTransfer(raw,SYMBOLS,True,63);p=('eventAddress',);old=m.read(p,4);wrong=m.read(add(p,4),4);m.write(SYMBOLS['D_800D1580'],wrong,4)
    assert m.read(p,4)!=old and m.read(p,4)!=wrong
    result=dict(passed=True,proof='inductive cutpoint bisimulation with independently audited live-input coverage',
      partition_pairs=pairs,binding_sets=4,cuts=sorted(CUTS),paths=paths,visited_words=list(map(len,coverage)),live_input_audits=live,
      return_address_at_epilogue_cut_included=True,effective_instruction_controls=controls,effective_control_count=len(controls)+1,
      nonself_copy_alias_rule_negative=True,arbitrary_public_aliases_with_fault_free_aligned_accesses=True,
      public_and_private_memory_calls_ordered_FP_primitives_and_ambient_FCSR_equal=True,
      ordinary_O32_private_frame_and_zero_argument_provider_contracts_explicit=True,
      arbitrary_main_and_filter_loop_iterations_covered_by_induction=True,unreachable_word_111_retained=True,
      prior_v51_replaced_by_live_coverage_and_RA_edge_hardening=True,
      complete_callers_header_dependency_images_and_production_pending=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k not in('paths','live_input_audits','effective_instruction_controls')}),flush=True)
if __name__=='__main__':main()
