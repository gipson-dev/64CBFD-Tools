"""Execute the original six-word call/return window without claiming its parent."""
from tools.tests.game_actor_emission_pair_150b0348_match_guest import *
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
import itertools
WINDOW=0x1507d7f8;END=0x1507db20
def window():
    blob=(O/'inventory-v3/func_1507D754.bin').read_bytes();assert len(blob)==252*4
    result=struct.unpack_from('>6I',blob,WINDOW-0x1507d754)
    assert result==(0x02002025,0x240500ff,0x0d42c0d2,0x24060001,0x100000c5,0x00001025)
    return result
class Caller(Machine):
    def __init__(self,root,c):
        self.c=c;self.emissions=[];self.bursts=[];self.tables=[];self.root_calls=[]
        code=dict(zip(range(ENTRY,ENTRY+4*len(root),4),root));code[END]=0
        FactoryOracle.__init__(self,window(),fixture(c),c,entry=WINDOW,s=SYMBOLS,arguments=(0,0,0),connected=code)
        self.r[16]=ACTOR;self.before[16]=ACTOR;self.before_f=self.f[:];self.initial=dict(self.memory)
        self.code=WindowCode(self.code,self);self.code.ends=(END,)
    def record_call(self,target):
        if target==ENTRY:
            a=tuple(self.arguments(3));self.root_calls.append(a);self.calls.append((target,a));self.events.append(('CALL',target,a));return
        Machine.record_call(self,target)
    def verify_window(self):
        v=reference(self.initial,self.c)
        assert self.root_calls==[(ACTOR,255,1)]and self.calls==[(ENTRY,(ACTOR,255,1))]+v['calls']
        assert self.emissions==[v['emission']]and self.bursts==[v['burst']]and self.tables==[v['tables']]
        assert self.r[2]==0 and all(self.r[r]==self.before[r]for r in(*range(16,24),28,29,30))and self.f[20:]==self.before_f[20:]
        return self
    def finish(self):
        try:self.run()
        except WindowBoundary:return self.verify_window()
        raise AssertionError('Caller boundary not reached')
def main():
    dest=O/'caller-window-v13.json';assert not dest.exists();count=0;seen=set()
    for sample,mutate,phase in itertools.product(range(6),range(4),(0,8)):
        c=Case(255,1,sample,mutate,phase);m=[Caller(w,c).finish()for w in streams()]
        assert state(m[0])==state(m[1])==state(m[2])and m[0].trace==m[2].trace
        count+=1;seen.update(m[0].visits)
    hits=sum(WINDOW+4*i in seen for i in range(6));root=sum(ENTRY+4*i in seen for i in range(177));assert(hits,root)==(6,177)
    result=dict(passed=True,cases=count,executions=count*3,actual_caller_window_words=6,caller_words_visited=hits,root_words_visited=root,
        actor_from_S0_priority255_context1_and_real_JAL_delay_executed=True,root_return_ignored_parent_status_forced0=True,
        original_raw_normalized_complete_boundary_states_equal=True,original_normalized_access_traces_equal=True,
        full252_word_parent_still_retained_GLOBAL_ASM_unconverted_and_uncredited=True,both_services_bounded_here=True,
        source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
