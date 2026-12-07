"""Original table dispatch, gate and hostile callback return values."""
from tools.tests.game_linked_actor_position_150b17dc_match_guest import *
from tools.tests.game_linked_actor_position_150b17dc_match_abi import fp_liveness
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import SAVED,CFG
WINDOW=0x1504ab00;AFTER=0x1504ab34;STOP=0x1504ab38;PARENT=0x1504a730;TABLE=0x80086014
class WrongArguments(Exception):pass
class Code(WindowCode):
    def __getitem__(self,pc):
        if pc==AFTER:
            for r in(1,2,3,*range(4,16),24,25):self.owner.r[r]=U(self.owner.poison+0x10001*r)
            self.owner.f[:20]=[U(self.owner.poison+0x10001*i)for i in range(20)]
        return super().__getitem__(pc)
class Caller(Machine):
    def record_call(self,t):
        if t!=ENTRY:return super().record_call(t)
        args=tuple(map(U,self.arguments(1)))
        if args!=(actor(self.c),):raise WrongArguments(args)
        self.calls.append((t,args));self.events.append(('CALL',t,args));self.observations.append(snapshot(self.memory,self.c))
def live_cfg(words):
    cfg=CFG(words,PARENT)
    for i,t in((242,0x1000000),(255,ENTRY),(336,0x1000004)):assert cfg.calls[i]['target']is None;cfg.calls[i]['target']=t
    return cfg
def main():
    assert not(O/'caller-v15.json').exists();programs=streams();parent=struct.unpack('>424I',(O/'entry-packet-v4/func_1504A730.bin').read_bytes());window=parent[(WINDOW-PARENT)//4:(STOP-PARENT)//4];assert len(window)==14
    table=(O/'entry-packet-v4/callback-table.bin').read_bytes();assert len(table)==172 and read(dict(enumerate(table)),44)==ENTRY
    null=next(i for i,w in enumerate(struct.unpack('>43I',table))if w==0);runs=0;seen=set()
    cases=(Case(),Case(mode=2,counter=65535),Case(mode=255,tick=255,step=255),Case(mutation=127,seed=11),Case(real_selector=1,hit=0),Case(real_selector=1,hit=25,realm=2,geometry=2))
    def run(words,c,initial,body,poison):
        extra=dict(zip(range(ENTRY,ENTRY+len(words)*4,4),words));m=Caller(body,c,memory=initial,entry=WINDOW,extra=extra);m.poison=poison;m.r[16]=actor(c);m.before=m.r[:];m.code=Code(m.code,m);m.code.ends=(STOP,)
        try:m.run()
        except WindowBoundary:return m
        raise AssertionError('Missing caller boundary')
    for c0,gate,phase in itertools.product(cases,(0,1,2),(0,8)):
        c=replace(c0,phase=phase);initial=fixture(c)
        for i,b in enumerate(table):initial[TABLE+i]=b
        put(initial,actor(c),null if gate==2 else 11);put(initial,actor(c)+0x25c,0x200 if gate==1 else 0)
        wanted=(dict(initial),[],[])if gate else reference(initial,c)
        calls=[(ENTRY,(actor(c),)),*wanted[1]]if not gate else[];obs=[snapshot(initial,c),*wanted[2]]if not gate else[];models=[]
        for words in programs:
            for poison in(0,0xffffffff,0x7fffffff,0x12345678):
                m=run(words,c,initial,window,poison)
                assert(public(m.memory,c),m.calls,m.observations)==(public(wanted[0],c),calls,obs)
                assert m.r[15]==read(wanted[0],actor(c))
                assert m.r[16:24]==m.before[16:24]and m.r[26:31]==m.before[26:31]and m.f[20:]==m.saved_f
                assert m.r[31]==(AFTER if not gate else m.before[31]);seen|={p for p in m.visits if WINDOW<=p<STOP};runs+=1
    c=Case();initial=fixture(c)
    for i,b in enumerate(table):initial[TABLE+i]=b
    put(initial,actor(c),11);put(initial,actor(c)+0x25c,0)
    bad=list(window);assert bad[12]==0x02002025;bad[12]=0x00002025
    try:run(programs[0],c,initial,bad,0)
    except WrongArguments:pass
    else:raise AssertionError('Wrong owner accepted')
    args={0x1508295c:{4,5,6},0x15060f28:{4,5},0x1507d4f8:{4},0x1504c8bc:{4},0x100226f0:{4,5},0x150a11c4:{4},0x150a278c:{4},0x1000000:{4},ENTRY:{4},0x1507e73c:{4},0x1504af10:{4,5,6},0x15085710:{4,5,6},0x1000004:{4},0x15061b4c:set(),0x15080c64:set()}
    volatile={1,2,3,*range(4,16),24,25,31};summaries={t:dict(reads=sorted(SAVED|a|{29,31}),writes=sorted(volatile))for t,a in args.items()}
    bad=list(parent);bad[(AFTER-PARENT)//4]=0x00401021;live,_=live_cfg(bad).liveness(summaries);assert 2 in live[('i',257)]
    bad=list(parent);bad[(AFTER-PARENT)//4]=0x44020000;live,_=fp_liveness(live_cfg(bad),{t:(set(),set())for t in args});assert 0 in live[('i',257)]
    result=dict(passed=True,original_callback_window_words=14,executions=runs,case_configurations=len(cases)*6,all_window_words_visited=len(seen),actual_D_80086014_slot_11=True,actual_A0_actor=True,gate_0x200_and_null_dispatch_and_stack_phases=True,all_volatile_GP_and_FP_returns_poisoned=True,caller_observable_memory_calls_snapshots_and_reloaded_actor_state_unchanged=True,original_parent_complete_static_liveness='abi-v5.json',effective_controls=['wrong owner','parent reads V0','parent reads F0'],current_parent_nonmatching=True,whole_parent_runtime_claimed=False,source_installed=False,matching_credit=0)
    assert len(seen)==14
    (O/'caller-v15.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
