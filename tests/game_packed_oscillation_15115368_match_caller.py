"""Real installer, both actual callback windows and complete original parent."""
from tools.tests.game_packed_oscillation_15115368_match_guest import *
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
PARENT=0x15113e54
class Code(WindowCode):
    def __getitem__(self,pc):
        if pc in self.owner.poison_sites:self.owner.r[2]=self.owner.poison
        return super().__getitem__(pc)
class Caller(Machine):
    def __init__(self,body,initial,c,entry,connected,poison=0):
        self.c=c;self.ordinal=0;self.observations=[];self.poison=poison;self.poison_sites=()
        FactoryOracle.__init__(self,body,initial,c,entry=entry,s={},arguments=(0,),connected=connected)
        self.saved_f=self.f[20:].copy()
    def record_call(self,t):
        if t!=ENTRY:return super().record_call(t)
        self.ordinal=0;a=tuple(self.arguments(1));assert a==(STATE,);self.calls.append((t,a));self.events.append(('CALL',t,a))
def run_window(m,stop,registers,sites=()):
    m.code=Code(m.code,m);m.code.ends=(stop,);m.poison_sites=sites
    for k,v in registers.items():m.r[k]=U(v)
    m.before=m.r[:]
    try:m.run()
    except WindowBoundary:pass
    else:raise AssertionError('window did not reach its declared boundary')
    return m
def state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.calls,m.condition)
def main():
    assert not(O/'caller-v35.json').exists();rom=(R/'conker/conker.us.bin').read_bytes();delta=0x15000000-0x2d4b0
    c=Case();initial=fixture(c);script=0x260000;table=0x80088c90;put(initial,script+8,7)
    row=(O/'interfaces-v7/registry.bin').read_bytes()[84:96];assert struct.unpack('>3I',row)==(ENTRY,0,0)
    initial.update({table+84+i:v for i,v in enumerate(row)})
    expected=dict(initial);put(expected,STATE+0x38,ENTRY);put(expected,STATE+0x78,0);expected[STATE+0x92]=0
    body=struct.unpack('>22I',(O/'interfaces-v7/installer-window.bin').read_bytes())
    m=run_window(Caller(body,initial,c,0x1509ebbc,{}),0x1509ed5c,{16:script,2:STATE})
    assert public(m.memory,c)==public(expected,c)and m.r[2]==STATE
    assert all(0x1509ebbc+4*i in m.visits for i in range(22))
    programs=streams();cases=executions=0
    for lane in (0,1):
        start,stop,after=(0x15113ed4,0x15113f08,0x15113ef0)if lane==0 else(0x15113f94,0x1511400c,0x15113fc8)
        body=struct.unpack_from('>'+str((stop-start)//4)+'I',rom,start-delta)
        for gate,iteration,mode,mutation,phase in itertools.product((0,1),(0,)if lane==0 else(0,1),(0,1),(0,7),(0,8)):
            c=Case(mode=mode,mutation=mutation,phase=phase,seed=3);initial=fixture(c);initial[STATE+0x6e]=gate
            put(initial,0x80087380,0x87654321);put(initial,0x800d23c0,0x270000);put(initial,0x270002,iteration+1,2)
            prepared=dict(initial)
            if lane and iteration and not gate:
                for off,val in((0x5a,111),(0x5c,222),(0x5e,333)):put(prepared,STATE+off,val,2)
                put(prepared,STATE+0x80,0x11223344)
            want,calls,_=(prepared,[],[])if gate else reference(prepared,c)
            if not gate:calls=[(ENTRY,(STATE,)),*calls]
            models=[]
            for words in programs:
                poisons=[]
                for poison in(0,0xffffffff,0x7fffffff,0x12345678):
                    code=dict(zip(range(ENTRY,ENTRY+4*len(words),4),words))
                    m=Caller(body,initial,c,start,code,poison)
                    registers={4:iteration+1,16:STATE,17:iteration,18:1 if not lane else 0,19:111,20:222,21:333,22:0x11223344,23:0,30:0}
                    run_window(m,stop,registers,(after,));assert(public(m.memory,c),m.calls)==(public(want,c),calls)
                    assert m.r[2]==0x87654321 and m.r[29]==STACK+phase;poisons.append(m);executions+=1
                assert all(state(x)==state(poisons[0])for x in poisons);models.append(poisons[0])
            assert state(models[0])==state(models[2]);cases+=1
    parent=struct.unpack('>127I',(O/'interfaces-v7/func_15113E54.bin').read_bytes());full_cases=full_exec=0;seen=set()
    for linear,groups,members,gate,active,mode,phase in itertools.product((0,1),(0,1),(1,2),(0,1),(0,0x40),(0,1),(0,8)):
        c=Case(mode=mode,phase=phase,seed=17);initial=fixture(c);initial[STATE+0x6e]=gate;initial[STATE+0x6f]=active
        for a,v in((0x800dbef0,linear),(0x800dbf98,0),(0x800dbef4,STATE),(0x80087380,groups),(0x800d23c0,0x270000)):put(initial,a,v)
        for i in range(32):initial[0x270000+i]=0
        put(initial,0x270002,members,2)
        for i in range(members):put(initial,0x270008+2*i,0x2000,2)
        wanted=dict(initial);calls=[]
        def callback():
            nonlocal wanted
            wanted,cc,_=reference(wanted,c);calls.extend([(ENTRY,(STATE,)),*cc])
        if linear and active and not gate:callback()
        if groups:
            for member in range(members):
                if active and not gate:
                    if member:
                        for off,v in saved:put(wanted,STATE+off,v,2 if off!=0x80 else 4)
                    callback()
                if not member:saved=[(off,read(wanted,STATE+off,2 if off!=0x80 else 4))for off in(0x5a,0x5c,0x5e,0x80)]
        models=[]
        for words in programs:
            code=dict(zip(range(ENTRY,ENTRY+4*len(words),4),words));m=Caller(parent,initial,c,PARENT,code).run()
            assert(public(m.memory,c),m.calls)==(public(wanted,c),calls),(linear,groups,members,gate,active,mode,phase)
            assert m.r[16:24]==m.before[16:24]and m.r[26:]==m.before[26:]and m.f[20:]==m.saved_f
            models.append(m);seen|={pc for pc in m.visits if PARENT<=pc<PARENT+508};full_exec+=1
        assert state(models[0])==state(models[2]);full_cases+=1
    result=dict(passed=True,original_installer_words=22,installer_words_visited=22,registry_row=7,parent_words=127,parent_words_visited=len(seen),window_cases=cases,window_executions=executions,root_bodies=3,return_poison_values=4,return_ignored_proven=True,full_parent_cases=full_cases,full_parent_executions=full_exec,full_parent_linear_and_group_routes=True,multi_member_shared_field_copy=True,source_installed=False,matching_credit=0)
    (O/'caller-v35.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
