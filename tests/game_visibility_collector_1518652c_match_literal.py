"""Actual padded retail code: complete machine states, every access cut and private aliases."""
from tools.tests.game_visibility_collector_1518652c_match_model import *
def normalized_words():return tuple(bound_blob(*payload(O/'selected-v31-generated.o',FN),SYMBOLS))
class AliasMachine(Machine):
    def __init__(self,words,c,offset):self.alias_offset=offset;super().__init__(words,c)
    def hook(self,target):
        super().hook(target)
        if target==COLLECT:
            frame=self.root_home-880;self.leafs=[frame+self.alias_offset-14]
            put(self.memory,frame+0x330,self.leafs[0])
def main():
    dest=O/'literal-v35.json';assert not dest.exists()and json.loads((O/'objects-v31.json').read_bytes())['passed']
    original,normal=original_words(),normalized_words();assert normal==original;cases=(Case(0,0,0,0,0,0),Case(1,1,0,0,8,1),Case(3,4,255,7,0,2),Case(5,16,1,6,8,3));cuts=0
    for c in cases:
        a,b=Machine(original,c),Machine(normal,c);a.run();b.run();assert full_state(a)==full_state(b)and preserved(a)and preserved(b)
        for cut in range(a.all_accesses):
            pair=[Machine(w,c)for w in(original,normal)]
            for m in pair:
                m.cut=cut
                try:m.run()
                except AccessBoundary:pass
                else:raise AssertionError(('Unfired access cut',c,cut))
            assert full_state(pair[0])==full_state(pair[1]),(c,cut);cuts+=1
    aliases=0
    for offset in(24,28,52,56,60,64,68,800,808,812,816,880):
        c=Case(2,1,0,0,0,1);pair=[AliasMachine(w,c,offset)for w in(original,normal)]
        for m in pair:m.run();assert preserved(m)
        assert full_state(pair[0])==full_state(pair[1]);aliases+=1
    c=Case(1,1,0,0,0,0);a=Machine(original,c);a.run();bad=list(normal);assert bad[2]==0xafb00018;bad[2]=0xafb00014;b=Machine(bad,c)
    try:b.run()
    except AssertionError as e:assert 'saved register'in str(e),e
    else:raise AssertionError('Saved-register control did not reject')
    assert public_state(a)==public_state(b)and not preserved(b)
    result=dict(passed=True,actual_generated_padder_target_words_equal_all154_original_words=True,fresh_complete_CPU_RAM_GPR_FPR_HI_LO_trace_cases=len(cases),complete_access_prefix_cuts=cuts,literal_private_alias_cases=aliases,alias_offsets=[24,28,52,56,60,64,68,800,808,812,816,880],effective_publicly_invisible_saved_register_control=1,all1280_ordinary_raw_C_semantic_cases_explicitly_reused_under_identical_payload=True,raw_C_and_native_literal_private_alias_semantics_not_claimed=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
