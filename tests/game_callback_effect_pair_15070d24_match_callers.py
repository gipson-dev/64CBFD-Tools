"""Connect both complete real callback dispatchers to every root stream."""
from tools.tests.game_callback_effect_pair_15070d24_match_guest import *
DISPATCH,BRIDGE,TABLE,COMMAND,BYTE_COMMAND,PAGE=0x15071d38,0x1507b884,0x80086150,0x800d1580,0x800d1890,0x800c3e78
OTHER_CALLBACK=0x1506efc8
TABLE_WORDS=struct.unpack('>171I',(O/'callback-table-original-v17.bin').read_bytes())
PARENTS={0:(DISPATCH,'func_15071D38',24),1:(BRIDGE,'func_1507B884',32)}
@dataclass(frozen=True)
class CallerCase(Case):
    which:int=0
    command:int=76
    page:int=0xa5

def caller_fixture(c):
    m=fixture(c);put(m,COMMAND,c.command);m[BYTE_COMMAND]=c.command;m[PAGE]=c.page
    for i,v in enumerate(TABLE_WORDS):put(m,TABLE+4*i,v)
    return m

class CallerMachine(Machine):
    def __init__(self,root,c):
        entry,name,frame=PARENTS[c.which];parent=struct.unpack('>%dI'%(16 if c.which==0 else 28),(O/(name+'-original-v17.bin')).read_bytes());assert parent[0]==(0x27bd0000|(65536-frame));self.root_start=None
        code=dict(zip(range(ENTRY,ENTRY+572,4),root));super().__init__(parent,c,caller_fixture(c),entry=entry,args=(c.opcode,),connected=code)
    def record_call(self,t):
        if t in COUNTS:return super().record_call(t)
        a=tuple(map(U,self.arguments(1)));assert a==(self.case.command,),(t,a,self.case.command);self.calls.append((t,a));self.events.append(('CALL',t,a))
        if t==ENTRY:self.root_start=len(self.calls)
        else:assert t==OTHER_CALLBACK,hex(t)
    def hook(self,t):
        if t==OTHER_CALLBACK:
            put(self.memory,CURRENT,OTHER);self.memory[PAGE]=0xe3;put(self.memory,OUTPUT+24,0x13570000|self.case.command)
            for i in range(4):put(self.memory,self.r[29]+4*i,0xb5000000+i)
            for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
            self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=0xdeadbeef;return
        assert self.root_start is not None;old=self.calls;self.calls=old[self.root_start:]
        try:super().hook(t)
        finally:self.calls=old
        if t==BURST and self.case.mutation&2:self.memory[PAGE]=0x95

def public(m):return{a:v for a,v in m.items()if not STACK-512<=a<STACK+256}
def caller_reference(c,initial,machine):
    m=dict(initial);target=TABLE_WORDS[c.command];calls=[];obs=[];oldactor=read(m,CURRENT);oldpage=m[PAGE]
    if target:
        calls.append((target,(c.command,)))
        if target==ENTRY:
            child=replace(c,opcode=c.command,phase=c.phase-PARENTS[c.which][2]);m,more,obs=reference(child,m,machine.before);calls+=more
            if any(t==BURST for t,a in more)and c.mutation&2:m[PAGE]=0x95
        else:
            assert target==OTHER_CALLBACK;put(m,CURRENT,OTHER);m[PAGE]=0xe3;put(m,OUTPUT+24,0x13570000|c.command)
        if c.which:put(m,CURRENT,oldactor);m[PAGE]=oldpage
    return public(m),calls,obs

def corpus_callers():
    n=0
    for which,page,command in itertools.product((0,1),range(256),(0,2,76)):
        yield CallerCase(index=n,which=which,page=page,command=command,phase=8*(n%2),seed=n,mutation=n%4);n+=1
    for which,mutation,flags,matrix in itertools.product((0,1),range(64),(0,15),(0,1)):
        yield CallerCase(index=n,which=which,mutation=mutation,flags=flags,matrix=matrix,phase=8*(n%2),seed=n,page=n&255);n+=1

def main():
    dest=O/'callers-v22.json';assert not dest.exists()and json.loads((O/'guest-v20.json').read_bytes())['passed'];ws=variants();seen={0:set(),1:set()};count=0
    for c in corpus_callers():
        ms=[CallerMachine(w,c)for w in ws];want,calls,obs=caller_reference(c,caller_fixture(c),ms[0]);home=STACK+c.phase-PARENTS[c.which][2]-144
        for m in ms:
            m.run();assert public(m.memory)==want,(c,'public memory');assert m.calls==calls and m.observations==obs,(c,'calls or observations',m.calls,calls,m.observations,obs);assert m.f[20:]==m.saved_f
        assert full(ms[0])==full(ms[2]);assert comparable_memory(ms[0].memory,home)==comparable_memory(ms[1].memory,home);assert ms[0].r==ms[1].r and ms[0].f==ms[1].f
        seen[c.which].update(ms[0].visits);count+=1
    for which,(entry,name,frame)in PARENTS.items():assert len(seen[which]&set(range(entry,entry+(64 if which==0 else 112),4)))==(16 if which==0 else 28)
    cuts=0
    for c in(CallerCase(mutation=63),CallerCase(which=1,mutation=63,phase=8),CallerCase(which=1,command=2)):
        good=CallerMachine(ws[0],c).run()
        for at in range(good.all_accesses):
            pair=[]
            for w in(ws[0],ws[2]):
                m=CallerMachine(w,c);m.cut=at
                try:m.run()
                except AccessBoundary:pass
                else:raise AssertionError('Caller access cut did not fire')
                assert m.all_accesses==at;pair.append(m)
            assert full(pair[0])==full(pair[1]);cuts+=1
    result=dict(passed=True,complete_callers={'func_15071D38':16,'func_1507B884':28},all44_caller_words_reached=True,cases=count,executions=count*3,real171entry_table_root_slot76_null_slot2_and_other_slot0=True,all256_page_bytes=True,root_full_mutations_connected=True,bridge_restores_actor_and_page=True,generic_dispatcher_preserves_callback_global_changes=True,raw_memory_equal_except8_unused_child_RNG_bytes=True,original_padded_complete_states_equal=True,original_padded_fired_access_cut_pairs=cuts,other_callback_and_root_helpers_are_explicit_observers=True,source_SHA256=sha(SELECTED),source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
