"""Original gated caller, effective ABI controls and explicit guest-only aliases."""
from tools.tests.game_mesh_centroid_rotation_151196d4_match_cached import g,Machine,state
from tools.tests.game_mesh_centroid_rotation_151196d4_match_abi import fp_contract,fp_rw
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG,SAVED
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
import json,struct
O=g.O;ENTRY=g.ENTRY;WINDOW=0x151199f0;END=0x15119a04;AFTER=0x15119a00;PARENT=0x15119938
class Code(WindowCode):
    def __getitem__(self,pc):
        if pc==AFTER:self.owner.r[2]=self.owner.poison
        return super().__getitem__(pc)
class Caller(Machine):
    def record_call(self,t):
        if t!=ENTRY:return super().record_call(t)
        a=tuple(self.arguments(1));assert a==(g.MESH,);self.calls.append((t,a));self.events.append(('CALL',t,a));self.observations.append(g.snapshot(self.memory,self.c))
def fp_discarded(words,contracts):
    cfg=CFG(words,PARENT);todo=[('i',(0x151199f8-PARENT)//4+2)];seen=set()
    while todo:
        n=todo.pop()
        if n in seen:continue
        seen.add(n);kind,i,*_=n
        if kind=='c':
            t=cfg.calls[i]['target']
            if t not in contracts:return False
            use,defs=contracts[t]
        elif kind in('i','d'):use,defs=fp_rw(words[i])
        else:return False
        if 0 in use:return False
        if 0 not in defs:todo.extend(cfg.edges[n])
    return True
def main():
    assert not(O/'caller-alias-v25.json').exists();programs=g.streams();parent=struct.unpack('>418I',(O/'interfaces-v4/func_15119938.bin').read_bytes());window=parent[(WINDOW-PARENT)//4:(END-PARENT)//4]
    cases=(g.Case(count=0),g.Case(code=0),g.Case(code=127,mutation=15),g.Case(pattern=7,mode=7),g.Case(pattern=2,mode=2),g.Case(count=65535,mutation=1))
    runs=0;seen=set()
    for c0 in cases:
        for gate,phase in((0,0),(0,8),(1,0),(1,8)):
            c=g.replace(c0,phase=phase);initial=g.fixture(c);g.put(initial,g.MESH+0x84,gate)
            wanted=(dict(initial),[],[])if gate else g.reference(initial,c);calls=[(ENTRY,(g.MESH,)),*wanted[1]]if not gate else[];obs=[g.snapshot(initial,c),*wanted[2]]if not gate else[];models=[]
            for words in programs:
                poisons=[]
                for poison in(0,0xffffffff,0x7fffffff,0x12345678):
                    extra=dict(zip(range(ENTRY,ENTRY+612,4),words));m=Caller(window,c,memory=initial,entry=WINDOW,extra=extra);m.poison=poison;m.r[20]=g.MESH;m.r[11]=gate;m.before=m.r[:];m.code=Code(m.code,m);m.code.ends=(END,)
                    try:m.run()
                    except WindowBoundary:pass
                    else:raise AssertionError('Missing caller boundary')
                    assert(g.public(m.memory,c),m.calls,m.observations)==(g.public(wanted[0],c),calls,obs)
                    assert m.r[2]==g.read(initial,g.MESH+0x7c)and m.r[16:24]==m.before[16:24]and m.r[26:31]==m.before[26:31]and m.f[20:]==m.saved_f
                    poisons.append(m);seen|={pc for pc in m.visits if WINDOW<=pc<END};runs+=1
                assert all(state(p)==state(poisons[0])for p in poisons);models.append(poisons[0])
            assert state(models[0])==state(models[2])
    original_mesh=g.MESH;aliases=[]
    try:
        for offset in(0x10,0x28):
            g.MESH=g.VERTS-offset
            for pattern,mutation,phase in((0,0,0),(1,15,8),(2,2,0),(3,0,8),(0,16,0),(1,18,8)):
                c=g.Case(pattern=pattern,code=2 if mutation==18 else 127,mutation=mutation,phase=phase);wanted=g.reference(g.fixture(c),c)
                ms=[Machine(w,c).run().verify(wanted)for w in programs];assert state(ms[0])==state(ms[2]);aliases.append(dict(mesh_vertex_delta=-offset,pattern=pattern,mutation=mutation,phase=phase))
    finally:g.MESH=original_mesh
    for phase in(0,8):
        c=g.Case(code=127,mutation=16,phase=phase);wanted=g.reference(g.fixture(c),c);ms=[Machine(w,c).run().verify(wanted)for w in programs];assert state(ms[0])==state(ms[2]);aliases.append(dict(disjoint_incoming_home_poison=True,phase=phase))
    cosine_words=struct.unpack('>36I',(O/'interfaces-v4/func_150489B0.bin').read_bytes());cosine=fp_contract(cosine_words,g.COS,{});sine=fp_contract(struct.unpack('>12I',(O/'interfaces-v4/func_15048A40.bin').read_bytes()),g.SINE,{g.COS:cosine});random_words=struct.unpack('>12I',(O/'original-random-v11.bin').read_bytes());contracts={0x151ef610:(set(),set()),g.COS:cosine,g.SINE:sine};assert fp_discarded(parent,contracts)
    bad=list(parent);bad[(AFTER-PARENT)//4]=0x44020000;assert not fp_discarded(bad,contracts)
    bad_rng=list(random_words);bad_rng[0]=0x44040000;rng=fp_contract(bad_rng,0x151ef610,{});assert 0 in rng[0];assert not fp_discarded(parent,dict(contracts,**{})|{0x151ef610:rng})
    bad_cos=list(cosine_words);at=next(i for i,w in enumerate(bad_cos)if w>>26==49);bad_cos[at]^=1<<16;bad_contract=fp_contract(bad_cos,g.COS,{});assert bad_contract[0]or 0 not in bad_contract[1]
    typed={ENTRY:{4},0x151ef610:set(),g.SINE:{4},g.COS:{4},0x15047d60:set(),0x1505efd0:{4}};summaries={t:dict(reads=sorted(SAVED|r|{29,31}),writes=[1,2,3,*range(4,16),24,25,31])for t,r in typed.items()};bad=list(parent);bad[(AFTER-PARENT)//4]=0x00401021;live,_=CFG(bad,PARENT).liveness(summaries);assert 2 in live[('i',(AFTER-PARENT)//4)]
    result=dict(passed=True,original_parent_window_words=len(window),window_case_configurations=len(cases)*4,window_executions=runs,return_poison_values=4,all_window_words_visited=len(seen),original_normalized_complete_states_equal=True,raw_public_caller_states_calls_and_preservation_equal=True,guest_only_alias_cases=len(aliases),guest_alias_executions=len(aliases)*3,guest_alias_details=aliases,incoming_and_outgoing_home_poison_covered=True,incompatible_typed_overlaps_excluded_from_native=True,prior_alias_fixture_rejected_for_unmapped_growth=dict(mesh_vertex_delta=-16,pattern=1,mutation=18,code=127,loop_bound_after_flag_store=639,allocated_vertices=16),effective_ABI_negatives=['parent consumes F0','random helper consumes F0','cosine needs incoming FPR','parent consumes V0'],full_parent_GPR_and_FPR_return_qualification_receipt='abi-v11.json',whole_parent_execution_claimed=False,source_installed=False,matching_credit=0)
    (O/'caller-alias-v25.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='guest_alias_details'}),flush=True)
if __name__=='__main__':main()
