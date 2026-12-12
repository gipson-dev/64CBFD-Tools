"""Literal whole-slot, fired access-prefix and private-frame alias checks."""
from tools.tests.game_plane_slope_solver_1510e388_match_model import *
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.tests.test_game_effect_position_payload import complete
def outcome(m):
    try:m.run();return('returned',)
    except(AssertionError,KeyError)as e:return(type(e).__name__,repr(e.args))
def main():
    dest=O/'literal-v22.json';assert not dest.exists()and json.loads((O/'objects-v15.json').read_bytes())['passed']
    a=original_words();b=tuple(bound_blob(*payload(O/'selected-v15-generated.o',FN),SYMBOLS));assert a==b and struct.pack('>171I',*b)==(O/'original-target.bin').read_bytes()
    vs=tuple(geometry());rows=[Case(vs[0],style=0),Case(vs[0]),Case(vs[6],style=2,phase=8),Case(vs[18],style=1,phase=8),Case(vs[42],style=3),Case(vs[54],style=2),Case(vs[12],style=2,phase=8,layout=2),Case(vs[30],style=3,alias=1)];cuts=0
    for c in rows:
        memory=fixture(c);pair=[Machine(w,memory,c).run()for w in(a,b)];assert complete(pair[0])==complete(pair[1])
        for at in range(pair[0].root_accesses):
            models=[]
            for words in(a,b):
                m=Machine(words,memory,c);m.root_fault=at
                try:m.run()
                except AccessBoundary:pass
                else:raise AssertionError(('Access cut did not fire',c,at))
                assert m.root_accesses==at;models.append(m)
            assert complete(models[0])==complete(models[1]),(c,at);cuts+=1
    aliases=0;terminations=Counter()
    for phase,which,off in itertools.product((0,8),(0,1),range(-40,28,4)):
        c=Case(vs[6],style=2,phase=phase);args=list(arguments(c));args[2+which]=STACK+phase+off;models=[Machine(w,fixture(c),c,tuple(args))for w in(a,b)];states=[outcome(m)for m in models]
        assert states[0]==states[1]and complete(models[0])==complete(models[1]),(phase,which,off,states);terminations[states[0][0]]+=1;aliases+=1
    bad=list(b);hits=[i for i,w in enumerate(bad)if w==0xD7B80010];assert len(hits)==1;bad[hits[0]]^=8;c=rows[1];good=Machine(a,fixture(c),c);wrong=Machine(tuple(bad),fixture(c),c)
    assert outcome(good)!=outcome(wrong)or complete(good)!=complete(wrong)
    row=dict(passed=True,whole171_word_slot_exact=True,body_words=171,alignment_words=0,complete_literal_runs=len(rows),fired_access_prefix_cuts=cuts,literal_private_frame_and_incoming_home_aliases=aliases,alias_termination_kinds=dict(terminations),complete_RAM_GPR_FPR_HI_LO_condition_events_calls_and_visits_equal=True,effective_saved_F24_restore_control=1,alias_and_fault_checks_are_original_vs_padded_literal_binary_only=True,source_C_private_alias_and_fault_semantics_not_claimed=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
