"""Both actual call windows, gate, delay-angle store and return lifetime controls."""
from tools.tests.game_text_coordinate_clamp_1516d0cc_match_guest import *
from tools.tests.game_text_coordinate_clamp_1516d0cc_match_abi import fp_liveness,SAVED,VOLATILE
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
PARENT=0x1516cc58;STOP=0x1516cf04;DESCRIPTOR=0x88000
WINDOWS=((0x1516cd54,0x1516cd6c),(0x1516ced0,0x1516cf00))
class WrongArguments(Exception):pass
class Code(WindowCode):
    def __getitem__(self,pc):
        if pc==self.owner.after and self.owner.poison is not None:
            for r in(1,2,3,*range(4,16),24,25):self.owner.r[r]=U(self.owner.poison+0x10001*r)
            self.owner.f[:20]=[U(self.owner.poison+0x10001*i)for i in range(20)]
        return super().__getitem__(pc)
class Caller(Machine):
    def record_call(self,t):
        if t!=ENTRY:return super().record_call(t)
        args=tuple(map(U,self.arguments(4)))
        if args!=(actor(self.c),actor(self.c)+0x5c,actor(self.c)+0x60,actor(self.c)+0x58):raise WrongArguments(args)
        self.calls.append((t,args));self.events.append(('CALL',t,args));self.observations.append(snapshot(self.memory,self.c))
def main():
    assert not(O/'caller-v19.json').exists();programs=streams();parent=struct.unpack('>285I',(O/'interfaces-v2/func_1516CC58.bin').read_bytes())
    image=(B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(image,0x800a6dd0,4);pool=image[at:at+4];p=O/'caller-pool-v19.bin';assert not p.exists();p.write_bytes(pool);coefficient=floating(int.from_bytes(pool,'big'))
    seen=set();runs=0
    cases=(Case(),Case(width=bits(1920.),bounds=1),Case(mutation=31),Case(real=1),Case(real=1,angle=bits(-7.)),Case(x=bits(201.),y=bits(-1.)))
    def run(words,c,initial,index,ratio,poison,override=None):
        window,after=WINDOWS[index];end=window+32 if index==0 else STOP
        body=parent[(window-PARENT)//4:(end-PARENT)//4]if override is None else override
        extra=dict(zip(range(ENTRY,ENTRY+len(words)*4,4),words));extra[STOP]=0
        m=Caller(body,c,memory=initial,entry=window,extra=extra);m.after=after;m.poison=poison;m.r[16]=actor(c);m.r[2]=DESCRIPTOR
        m.r[4:7]=[actor(c),actor(c)+0x5c,actor(c)+0x60]
        m.f[4]=bits(55.);m.f[6]=bits(ratio);m.f[8]=bits(.5);m.f[10]=bits(70.)
        m.before=m.r[:];m.code=Code(m.code,m);m.code.ends=(STOP,)
        try:m.run()
        except WindowBoundary:return m
        raise AssertionError('Missing original caller boundary')
    configurations=0
    for c0,phase in itertools.product(cases,(0,8)):
        c=replace(c0,phase=phase,alias=0)
        for index,parameter in((0,0),(0,1),(1,-1.),(1,0.),(1,1.)):
            initial=fixture(c);put(initial,DESCRIPTOR,0x10000 if parameter else 0);put(initial,0x800a6dd0,int.from_bytes(pool,'big'))
            entered=index==1 or bool(parameter);entry_memory=dict(initial)
            if index==1:put(entry_memory,actor(c)+0x58,bits(mul(add(mul(70.,add(f32(parameter),.5)),55.),coefficient)))
            wanted=reference(entry_memory,c)if entered else(dict(initial),[],[])
            calls=[(ENTRY,(actor(c),actor(c)+0x5c,actor(c)+0x60,actor(c)+0x58)),*wanted[1]]if entered else[]
            obs=[snapshot(entry_memory,c),*wanted[2]]if entered else[]
            for words in programs:
                for poison in(0,0xffffffff,0x7fffffff,0x12345678):
                    m=run(words,c,initial,index,parameter,poison)
                    assert(public(m.memory,c),m.calls,m.observations)==(public(wanted[0],c),calls,obs)
                    assert m.f[8]==read(wanted[0],actor(c)+0x5c)
                    assert m.r[16:24]==m.before[16:24]and m.r[26:31]==m.before[26:31]and m.f[20:]==m.saved_f
                    assert m.r[31]==(WINDOWS[index][1]if entered else m.before[31]);seen|={pc for pc in m.visits if WINDOWS[index][0]<=pc<(WINDOWS[index][0]+32 if index==0 else STOP)};runs+=1
            configurations+=1
    c=Case();initial=fixture(c);put(initial,DESCRIPTOR,0x10000);put(initial,0x800a6dd0,int.from_bytes(pool,'big'));controls=[]
    for index,word_index,word,label in((0,5,0x00003825,'first wrong angle pointer'),(1,4,0x00003825,'second wrong angle pointer'),(1,2,0x26050060,'wrong X output pointer')):
        start,_=WINDOWS[index];end=start+32 if index==0 else STOP;bad=list(parent[(start-PARENT)//4:(end-PARENT)//4]);bad[word_index]=word
        try:run(programs[0],c,initial,index,1.,0,bad)
        except WrongArguments:controls.append(label)
        else:raise AssertionError(label)
    start,_=WINDOWS[1];bad=list(parent[(start-PARENT)//4:(STOP-PARENT)//4]);assert bad[11]==0xe6000058;bad[11]=0
    m=run(programs[0],c,initial,1,1.,0,bad);expected_angle=bits(mul(add(mul(70.,1.5),55.),coefficient));assert m.calls[1][1]!=(bits(add(floating(expected_angle),floating(CONSTANTS[0]))),);controls.append('missing real angle delay store')
    args={ENTRY:{4,5,6,7},COS:set(),0x15047d60:set(),0x1501a764:{4,5,6,7}}
    summaries={t:dict(reads=sorted(SAVED|a|{29,31}),writes=sorted(VOLATILE))for t,a in args.items()};fp={ENTRY:(set(),set()),COS:({12},{0}),0x15047d60:({12},{0}),0x1501a764:(set(range(20)),set())}
    for after in(0x1516cd6c,0x1516cf00):
        for label,word in(('V0',0x00401021),('F0',0x44020000)):
            bad=list(parent);site=after+4 if after==0x1516cd6c else after;bad[(site-PARENT)//4]=word;cfg=CFG(bad,PARENT)
            if label=='V0':live,_=cfg.liveness(summaries);assert 2 in live[('i',(after-PARENT)//4)]
            else:live,_=fp_liveness(cfg,fp);assert 0 in live[('i',(after-PARENT)//4)]
            controls.append(hex(after)+' consumes '+label)
    result=dict(passed=True,original_call_windows=2,window_words=[8,13],all_window_words_visited=len(seen),configurations=configurations,executions=runs,first_gate_and_both_stack_phases=True,second_real_delay_angle_store=True,all_four_actual_pointer_arguments_qualified=True,all_volatile_GP_and_FP_returns_poisoned=True,reloaded_caller_X_float_invariant_to_return_poison=True,source_parent_nonmatching=True,full_parent_static_words=285,complete_parent_runtime_claimed=False,effective_controls=controls,source_installed=False,matching_credit=0)
    assert len(seen)==21
    (O/'caller-v19.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
