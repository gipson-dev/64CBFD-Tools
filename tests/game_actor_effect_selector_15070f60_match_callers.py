"""Connect both complete retail wrapper callers to all three selector streams."""
from tools.tests.game_actor_effect_selector_15070f60_match_guest import *
PARENTS={0:(0x15071230,'func_15071230'),1:(0x15071254,'func_15071254')}


@dataclass(frozen=True)
class CallerCase(Case):
    which:int=0


def caller_corpus():
    n=0
    for which in(0,1):
        for flag in range(256):
            yield CallerCase(index=n,which=which,opcode=U(n*0x80000001),flags=flag,matrix=(flag//2)%2,mutation=n%512,outcome=n%2,phase=(n&1)*8,seed=n);n+=1
        for mutation in range(512):
            yield CallerCase(index=n,which=which,opcode=U(0xabcdef00+n*0x80000001),mutation=mutation,outcome=(mutation//3)%2,phase=(n&1)*8,seed=n);n+=1


class CallerMachine(Machine):
    def __init__(self,root,c):
        entry,name=PARENTS[c.which];parent=struct.unpack('>9I',(O/(name+'-original-v18.bin')).read_bytes());assert parent[:3]==(0x27bdffe8,0xafbf0014,0xafa40018);self.root_start=None
        code=dict(zip(range(ENTRY,ENTRY+720,4),root));super().__init__(parent,c,entry=entry,args=(c.opcode,),connected=code)
    def record_call(self,t):
        if t!=ENTRY:return super().record_call(t)
        a=tuple(map(U,self.arguments(1)));assert a==(self.case.which,);self.calls.append((t,a));self.events.append(('CALL',t,a));self.root_start=len(self.calls)
    def hook(self,t):
        assert self.root_start is not None;old=self.calls;self.calls=old[self.root_start:]
        try:super().hook(t)
        finally:self.calls=old


def caller_reference(c,before):
    m=fixture(c);home=STACK+c.phase-24;put(m,home+20,before[31]);put(m,home+24,c.opcode);entry,_=PARENTS[c.which]
    child_before=list(before);child_before[31]=entry+20
    m,calls,obs=reference(replace(c,opcode=c.which),m,child_before,home=home-152)
    return m,[(ENTRY,(c.which,)),*calls],obs


def main():
    dest=O/'callers-v21.json';assert not dest.exists()and json.loads((O/'guest-v20.json').read_bytes())['passed'];ws=variants();seen=set();count=0
    for c in caller_corpus():
        ms=[CallerMachine(w,c)for w in ws];expected,calls,obs=caller_reference(c,ms[0].before)
        for n,m in enumerate(ms):
            m.run();assert m.memory==expected,(c,'memory',n,next(((hex(a),expected.get(a),m.memory.get(a))for a in set(expected)|set(m.memory)if expected.get(a)!=m.memory.get(a)),None))
            assert m.calls==calls and m.observations==obs,(c,'call or observations',n);assert m.f[20:]==m.saved_f
        assert full(ms[0])==full(ms[2]);assert ms[0].r==ms[1].r and ms[0].f==ms[1].f and(ms[0].hi,ms[0].lo)==(ms[1].hi,ms[1].lo);seen.update(ms[0].visits);count+=1
    addresses={p+4*i for p,_ in PARENTS.values()for i in range(9)};assert addresses<=seen
    cuts=0
    for c in(CallerCase(which=0,mutation=511),CallerCase(which=1,mutation=511,phase=8),CallerCase(which=0,matrix=0)):
        good=CallerMachine(ws[0],c).run()
        for at in range(good.all_accesses):
            pair=[]
            for w in(ws[0],ws[2]):
                m=CallerMachine(w,c);m.cut=at
                try:m.run()
                except AccessBoundary:pass
                else:raise AssertionError('Access cut did not fire')
                assert m.all_accesses==at;pair.append(m)
            assert full(pair[0])==full(pair[1]);cuts+=1
    result=dict(passed=True,complete_original_callers={'func_15071230':9,'func_15071254':9},all18_caller_words_visited=True,cases=count,executions=count*3,constant_byte_choices0_and1_and_ignored_fullword_callback_arguments=True,actual_table_slots77_and78=True,all256_flag_bytes_and512_provider_mutation_combinations=True,all12_child_calls_opaque_mutations_and_complete_memory_equal=True,original_raw_padded_final_GPR_FPR_HI_LO_equal=True,original_padded_access_cut_pairs=cuts,source_SHA256=sha(SELECTED),source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)


if __name__=='__main__':main()
