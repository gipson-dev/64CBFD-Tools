"""Original callback JALR window, byte setter, and settled predecessor transition."""
from tools.tests.game_timed_billboard_15149838_match_model import *
from tools.tests import game_timed_billboard_15149838_match_model as model
from unittest.mock import patch
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
WINDOW=0x1513D070;END=0x1513D0A8;TABLE=0x80089D60;PREDECESSOR=0x15149A94
old_effect=effect
def real_effect(m,c,t,n,args=()):
    if t!=TRANSITION:return old_effect(m,c,t,n,args)
    a=actor(c)
    for off,v in zip((0x70,0x71,0x72,0x73),args[1:]):m[a+off]=v&255
class Connected(Machine):
    def record_call(self,t):
        if t in(ENTRY,PREDECESSOR):self.root_calls.append((t,tuple(map(U,self.arguments(1)))));return
        super().record_call(t)
def original(name):
    data=(O/('original-'+name+'.bin')).read_bytes();return tuple(struct.unpack('>%dI'%(len(data)//4),data))
def window_machine(body,c,memory,index=13,stop=0):
    connected=dict(json.loads((O/'original-caller-window-v17.json').read_bytes()));connected.update({ENTRY+4*i:w for i,w in enumerate(body)});connected.update({TRANSITION+4*i:w for i,w in enumerate(original('func_1513F680'))});connected.update({PREDECESSOR+4*i:w for i,w in enumerate(original('func_15149A94'))})
    m=Connected(tuple(connected[WINDOW+4*i]for i in range(14)),c,memory,entry=WINDOW,args=(actor(c),),connected=connected);m.root_calls=[];m.r[7]=stop;m.code=WindowCode(m.code,m);m.code.ends={END}
    try:m.run()
    except WindowBoundary:pass
    else:raise AssertionError('Missed the named caller continuation')
    assert m.r[29]==m.before[29]and m.r[16:24]==m.before[16:24]and m.f[20:]==m.before_f[20:]
    return m
def memory(c,index=13):
    m=fixture(c);a=actor(c);m[a+0x71]=index
    for i,v in enumerate((O/'original-callback-table-v17.bin').read_bytes()):m[TABLE+i]=v
    return m
def main():
    dest=O/'connected-v17.json';assert not dest.exists();assert json.loads((O/'caller-preparation-v17.json').read_bytes())['passed'];n=runs=setter_runs=controls=0;window_visits=set();setter_visits=set()
    with patch.object(model,'effect',real_effect):
        for seed,expiry,stop in itertools.product(range(8),range(8),(0,1)):
            c=Case(seed=seed,expiry=expiry,mode=seed&3,life=4 if seed&1 else 5,fcsr=(seed&3)|0x54,phase=(seed&1)*8);initial=memory(c);expected,calls,observations,fcsr,_=reference(initial,c);mm=[]
            for body in programs():
                m=window_machine(body,c,initial,stop=stop);assert m.root_calls==[(ENTRY,(actor(c),))]and m.calls==calls and m.observations==observations
                assert public(m.memory)==public(expected)and m.fcsr==fcsr and m.r[2]==1 and m.r[7]==stop
                mm.append(m);runs+=1;window_visits.update(pc for pc in m.visits if WINDOW<=pc<END);setter_visits.update(pc for pc in m.visits if TRANSITION<=pc<TRANSITION+64)
            assert state(mm[0])==state(mm[1])==state(mm[2]);n+=1
        for c in(Case(expiry=0,life=5),Case(expiry=7,mode=3,life=4)):
            broken=list(programs()[0]);assert broken[145]==0x24020001;broken[145]=0x24020000;m=window_machine(broken,c,memory(c),stop=0);assert m.r[2]==0 and m.r[7]==1;controls+=1
        transition_cases=0
        for seed in range(16):
            c=Case(seed=seed,mode=seed&3,life=8,fcsr=seed&3);initial=memory(c,14);initial[actor(c)+0x74]=0xA
            first=window_machine(programs()[0],c,initial,index=14)
            assert first.root_calls==[(PREDECESSOR,(actor(c),))]and first.calls==[(TRANSITION,(actor(c),seed,13,255-seed,seed^0xA5))]
            expected=dict(initial);expected[actor(c)+0x71]=13;assert public(first.memory)==public(expected)and first.r[2]==1
            after,calls,observations,fcsr,_=reference(first.memory,c)
            mm=[]
            for body in programs():
                second=window_machine(body,c,first.memory);assert second.root_calls==[(ENTRY,(actor(c),))]and second.calls==calls and second.observations==observations
                assert public(second.memory)==public(after)and second.fcsr==fcsr;mm.append(second);setter_runs+=1
            assert state(mm[0])==state(mm[1])==state(mm[2]);transition_cases+=1
    assert len(setter_visits)==16
    report=dict(passed=True,callback_cases=n,callback_runs=runs,original_callback_window_words=14,visited_window_words=len(window_visits),complete_parent_pinned_but_only_named_window_executed=True,original_callback_table_and_JALR=True,all16original_state_setter_words_visited=True,helper_FCSR_and_complete_actor_memory_checked=True,effective_callback_return_controls=controls,original_predecessor_transition_cases=transition_cases,subsequent_root_runs=setter_runs,settled_predecessor_selects13_before_root_entry=True,predecessor_only_settled_path_acceptance=True,original_RNGs_remain_bounded_contracts=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
