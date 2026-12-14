"""Connect the complete original17-word dispatcher and actual slot15 table entry."""
from tools.tests.game_actor_water_script_flags_15103430_match_guest import *
class Caller(Machine):
    def __init__(self,w,c,body):
        self.outer=[];self.root_initial=None;self.root_home=None;super().__init__(body,c,entry=CALLER,arguments=(ACTOR,U(c.category)),connected=dict(zip(range(ENTRY,ENTRY+596,4),w)))
    def record_call(self,t):
        if t==ENTRY:
            self.h=self.r[29];self.root_home=self.h;self.root_initial=dict(self.memory);a=tuple(map(U,self.arguments(1)));self.outer.append((t,a));self.events.append(('CALL',t,a));return
        super().record_call(t)
def main():
    dest=O/'caller-v15.json';assert not dest.exists();body=struct.unpack('>17I',(O/'original-caller-v11.bin').read_bytes());seen=set();rows=[Case(mode=mode,category=cat,returns=values,mutation=e,connected=connected,phase=phase,seed=17)for mode,cat,values,e,connected,phase in itertools.product((0,15),(0,0x34,0x30,0x2d),((0,)*6,(1,)*6,(0,0,0,0,0,1),(0,1,0,0,1,0)),(0,15),(0,1),(0,8))]
    for c in rows:
        ms=[]
        for w in streams():
            m=Caller(w,c,body).run()
            if c.mode:
                assert m.outer==[(ENTRY,(ACTOR,))]and m.root_home==STACK+c.phase-24;r=Reference(m.root_initial,c,home=m.root_home).run();assert observation(m)==(public(r.m,c),r.calls,r.snaps)
            else:assert not m.outer and not m.calls and public(m.memory,c)==public(m.initial,c)
            assert m.r[29]==STACK+c.phase and all(m.r[i]==m.before[i]for i in(*range(16,24),28,29,30,31));ms.append(m);seen|=set(m.visits)
        assert state(ms[0])==state(ms[1])==state(ms[2])and ms[0].outer==ms[1].outer==ms[2].outer
    assert set(range(CALLER,CALLER+68,4))<=seen
    row=dict(passed=True,cases=len(rows),executions=len(rows)*3,actual_original_dispatcher_words=17,all17_words_visited=True,original_slot15_table_entry_loaded=True,mode0_skips_callback=True,word_address_argument_and_void_result_ignored=True,complete_original_raw_padded_machine_states_equal=True,other_callback_slots_and_full_gameplay_not_claimed=True,no_caller_source_change=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
