"""Original table-dispatched callback and effective argument/return controls."""
import tools.tests.game_ring_player_reaction_150c9bdc_match_guest as g
from tools.tests.game_ring_player_reaction_150c9bdc_match_guest import *
from tools.tests.game_ring_player_reaction_150c9bdc_match_abi import fp_liveness
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
WINDOW=0x150c8d04;AFTER=0x150c8d30;STOP=0x150c8d34;PARENT=0x150c8a68
class WrongArguments(Exception):pass
class Code(WindowCode):
    def __getitem__(self,pc):
        if pc==AFTER:
            self.owner.r[2]=self.owner.poison
            self.owner.f[:20]=[U(self.owner.poison+0x10001*i)for i in range(20)]
        return super().__getitem__(pc)
class Caller(Machine):
    def record_call(self,t):
        if t!=ENTRY:return super().record_call(t)
        args=tuple(map(U,self.arguments(2)))
        if args!=(owner(self.c),self.c.previous):raise WrongArguments(args)
        self.calls.append((t,args));self.events.append(('CALL',t,args));self.observations.append(snapshot(self.memory,self.c))
def live_cfg(words):
    cfg=CFG(words,PARENT)
    for i,t in{157:0x01000000,176:ENTRY,186:0x01000004}.items():assert cfg.calls[i]['target']is None;cfg.calls[i]['target']=t
    return cfg
def main():
    assert not(O/'caller-v18.json').exists();programs=streams();parent=struct.unpack('>212I',(O/'interfaces-v2/func_150C8A68.bin').read_bytes());window=parent[(WINDOW-PARENT)//4:(STOP-PARENT)//4];assert len(window)==12
    table=(O/'interfaces-v2/callback-tables.bin').read_bytes();assert len(table)==24;runs=0;seen=set()
    cases=(Case(active=0),Case(),Case(kind=83,peer=25,peerflag=1),Case(active=2,mutation=15,peer=24),Case(real=1,slot=24),Case(active=2,real=1,mutation=3,peer=24))
    def run(words,c,initial,body,poison):
        extra=dict(zip(range(ENTRY,ENTRY+len(words)*4,4),words));m=Caller(body,c,memory=initial,entry=WINDOW,extra=extra);m.poison=poison;m.r[16]=owner(c);m.before=m.r[:];m.code=Code(m.code,m);m.code.ends=(STOP,)
        try:m.run()
        except WindowBoundary:return m
        raise AssertionError('Missing caller boundary')
    for c0 in cases:
        for gate,phase in((0,0),(0,8),(-1,0),(-1,8)):
            c=replace(c0,phase=phase,previous=0x7fc12345 if phase else 0xbf000000);initial=fixture(c)
            for i,b in enumerate(table):initial[0x80088858+i]=b
            initial[owner(c)+0x3d]=gate&255;initial[owner(c)+0x1d]=0x80 if phase else 0x7f;put(initial,STACK+c.phase+0x8c,c.previous)
            wanted=(dict(initial),[],[])if gate==-1 else reference(initial,c)
            calls=[(ENTRY,(owner(c),c.previous)),*wanted[1]]if gate!=-1 else[];obs=[snapshot(initial,c),*wanted[2]]if gate!=-1 else[];models=[]
            for words in programs:
                poisons=[]
                for poison in(0,0xffffffff,0x7fffffff,0x12345678):
                    m=run(words,c,initial,window,poison)
                    assert(public(m.memory,c),m.calls,m.observations)==(public(wanted[0],c),calls,obs)
                    assert m.r[2]==U(((initial[owner(c)+0x1d]^128)-128))
                    assert m.r[16:24]==m.before[16:24]and m.r[26:31]==m.before[26:31]and m.f[20:]==m.saved_f
                    assert m.r[31]==(AFTER if gate!=-1 else m.before[31])
                    seen|={p for p in m.visits if WINDOW<=p<STOP};poisons.append(m);runs+=1
                assert all((p.memory,p.r,p.calls,p.observations,p.f[20:])==(poisons[0].memory,poisons[0].r,poisons[0].calls,poisons[0].observations,poisons[0].f[20:])for p in poisons)
                models.append(poisons[0])
            assert state(models[0])==state(models[2])
    # Negative dispatch controls stop at the actual entry contract.
    c=Case(previous=0x3f123456);initial=fixture(c)
    for i,b in enumerate(table):initial[0x80088858+i]=b
    initial[owner(c)+0x3d]=0;put(initial,STACK+c.phase+0x8c,c.previous)
    for label,index,word in(('wrong-owner',7,0x00002025),('wrong-previous-radius-home',8,0x8fa50090)):
        bad=list(window);bad[index]=word
        try:run(programs[0],c,initial,bad,0)
        except WrongArguments:pass
        else:raise AssertionError(label)
    from tools.tests.game_staged_coordinate_transition_1511f4d0_static import SAVED
    volatile={1,2,3,*range(4,16),24,25,31};args={0x1516972c:{4},0x150ada20:set(),0x151423d8:{4},0x01000000:{4,5,6,7},ENTRY:{4,5},0x01000004:{4}}
    summaries={t:dict(reads=sorted(SAVED|a|{29,31}),writes=sorted(volatile))for t,a in args.items()};fp={t:(set(),{0}if t==0x151423d8 else set())for t in args}
    bad=list(parent);bad[(AFTER-PARENT)//4]=0x00401021;live,_=live_cfg(bad).liveness(summaries);assert 2 in live[('i',178)]
    bad=list(parent);bad[(AFTER-PARENT)//4]=0x44020000;live,_=fp_liveness(live_cfg(bad),fp);assert 0 in live[('i',178)]
    report=dict(passed=True,original_callback_window_words=len(window),window_case_configurations=len(cases)*4,executions=runs,all_window_words_visited=len(seen),four_independent_GPR_and_all_20_volatile_FPR_return_poisons=True,caller_observable_states_invariant_to_return_poison=True,original_normalized_complete_states_equal=True,raw_public_memory_calls_snapshots_and_preservation_equal=True,actual_A0_owner_and_A1_previous_radius_bits=True,callback_gate_and_both_stack_phases=True,effective_controls=['wrong owner','wrong previous-radius home','parent reads V0','parent reads F0'],full_parent_static_ABI_receipt='abi-v4.json',whole_parent_runtime_claimed=False,source_installed=False,matching_credit=0)
    assert len(seen)==12
    (O/'caller-v18.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
