"""All animation effect paths, with full original animation walker and bounded callbacks."""
from tools.tests.game_animation_effect_dispatch_1506de84_match_qualify import *
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary,TrackedCode
from dataclasses import dataclass
A=0x30000;ALT=0x40000;EVENT=0x50000;STATE=0x70000
PTR=0x800D154C;SEL=0x800D1580;PLY=0x800C3E78;TABLE_VA=0x80099D54
WALK=0x1506AD30;RNG=0x150ADA20;FX=0x151875E0;SOUND=0x1506BA4C;SHORT=0x1516F1C0;LONG=0x1516F2F8
SIZES={ENTRY:0,RNG:0,FX:8,SOUND:2,SHORT:4,LONG:6,0x1506E0EC:0,0x150AFE64:1,0x1506E2CC:0,0x150AFDB0:0}
X=(0x3fa00000,0x40000000,0xc0a00000);Y=(0x41000000,0xc1200000,0x80000000)
U=lambda x:x&0xffffffff
ROM=(C/'conker.us.bin').read_bytes()
WALKER=struct.unpack('>145I',ROM[0x981e0:0x98424])
SWITCH=(O/'original-switch.bin').read_bytes()
@dataclass(frozen=True)
class Case:
    sel:int
    gate:int=0
    random:int=63
    player:int=0
    phase:int=0
    swap:int=0
    caller:int=0
def fixture(c):
    m={STACK+c.phase+i:(i*17+165)&255 for i in range(-512,256)}
    for addr,data in [(TABLE_VA,SWITCH),(0x80086534,ROM[0x22aff4:0x22aff8])]:m.update({addr+i:x for i,x in enumerate(data)})
    for addr,pos in ((A,X),(ALT,Y)):
        for i,v in enumerate(pos):put(m,addr+20+4*i,v)
        put(m,addr+40,c.gate)
    put(m,SEL,c.sel if not c.caller else 0xdeadbeef);put(m,PTR,A);m[PLY]=c.player
    if c.caller:
        m[A+5]=0;put(m,A+0xb4,0);m[A+0x138]=0;put(m,A+0x1c4,EVENT);put(m,A+0x2d0,STATE)
        put(m,EVENT,0x3f800000);m[EVENT+7]=78;put(m,EVENT+8,c.sel);put(m,EVENT+12,0x447a0000)
        put(m,STATE+0x28,123);m[0x800c35ea]=0;m[0x800c365e]=0
        for p in (0x800d1874,0x800d1878,0x800d1880):put(m,p,0)
    return m
def streams():
    return (struct.unpack('>154I',(O/'original-target.bin').read_bytes()),
        tuple(bound_blob(*payload(RAW,FN),{**SYMBOLS,'.rodata':TABLE_VA})),
        tuple(bound_blob(*payload(O/'direct-v5-padded.o',FN),SYMBOLS)))
class Dispatch(FactoryOracle):
    def __init__(self,w,c):
        own=dict(zip(range(ENTRY,ENTRY+616,4),w))
        super().__init__(WALKER if c.caller else w,fixture(c),c,entry=WALK if c.caller else ENTRY,s=SYMBOLS,arguments=(A,0x40400000,0) if c.caller else (0xdead0007,),connected=own if c.caller else {})
        self.code=TrackedCode(self.code,self);self.initial=dict(self.memory)
    def record_call(self,t):
        n=SIZES[t];args=tuple(map(U,self.arguments(n))) if n else ()
        if t==FX:args=(self.f[12],self.f[14])+args[2:]
        self.calls.append((t,args,read(self.memory,SEL)))
    def hook(self,t):
        assert t!=ENTRY
        if t==RNG and self.case.swap:self.put(PTR,ALT,4)
        if t==FX and self.case.swap:self.put(SEL,0x12345678,4)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for i in (1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.f[:20]=[0xa5000000+i for i in range(20)]
        self.r[2]=self.case.random if t==RNG else 0xffffffec
        self.hi,self.lo,self.condition=0xdead1010,0xdead1011,True
def reference(c):
    s=c.sel;expected=[];new=s
    def call(t,*args):expected.append((t,args,new))
    if c.caller:call(ENTRY)
    if s==0 and c.gate&0x7fffffff==0:
        call(FX,*X,30,30,7,0x3dcccccd,0x3dcccccd)
        if c.swap:new=0x12345678
    if s==1:
        call(RNG)
        if c.random%256<64:
            call(FX,*(Y if c.swap else X),10,20,7,0x3cf5c28f,0x3ca3d70a)
            new=262;call(SOUND,300,1800)
    if s in (2,3,4):call(SHORT,c.player,16 if s==2 else 40,255,0)
    if s in (5,6,7,12):call(LONG,c.player,*{5:(30,20,2),6:(18,12,2),7:(60,120,2),12:(18,12,0)}[s],255,0)
    if s==8:call(0x1506e0ec)
    if s in (9,10):call(0x150afe64,s-9)
    if s==11:call(0x1506e2cc)
    if s==13:call(0x150afdb0)
    return expected,new
def check(w,c):
    m=Dispatch(w,c).run();expected,new=reference(c)
    assert m.calls==expected,(c,m.calls,expected)
    public=lambda data:{p:v for p,v in data.items() if not STACK+c.phase-512<=p<STACK+c.phase+256}
    other=public(m.initial);put(other,SEL,new)
    if c.sel==1 and c.swap:put(other,PTR,ALT)
    if c.caller:
        put(other,0x800d1874,c.sel);put(other,0x800d1880,1);other[A+0x138]=1
        assert m.f[0]==0
    assert other==public(m.memory),(c,[(hex(k),v,m.memory.get(k)) for k,v in other.items()if m.memory.get(k)!=v][:10])
    return m
def vectors():
    for caller in (0,1):
        for i in (*range(16),0x106,0x7fffffff,0x80000000,0xffffffff):
            for j,p in enumerate((0,1,127,128,255)):yield Case(i,0,0xffffff3f,p,8*(j%2),j%2,caller)
        for x in (0,0x80000000,0x3f800000,0xbf800000,0x7fc12345,0xff800000,0x7f800000,1,0x80000001):yield Case(0,x,caller=caller)
        for i in range(256):yield Case(1,0,0x81230000+i,255,8*(i%2),i%2,caller)
def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.calls,m.trace,m.current_pc,m.delay_of,m.condition
def main():
    dest=O/'guest-v7.json';assert not dest.exists()
    programs=streams();cases=list(vectors());seen=set();cuts=0
    for c in cases:
        ms=[check(w,c) for w in programs]
        assert state(ms[0])==state(ms[1])==state(ms[2]),c
        seen.update(ms[0].visits)
    assert all(ENTRY+i in seen for i in range(0,616,4))
    for c in [Case(i) for i in range(15)]+[Case(0,0x80000001),Case(1,random=64),Case(1,swap=1,caller=1),Case(0,caller=1)]:
        m=check(programs[0],c)
        for cut in range(m.all_accesses):
            ms=[]
            for w in programs:
                machine=Dispatch(w,c);machine.cut=cut
                try:machine.run()
                except AccessBoundary:ms.append(machine)
                else:raise AssertionError('Unreached cut')
            assert state(ms[0])==state(ms[1])==state(ms[2]);cuts+=1
    result=dict(passed=True,all_154_words_visited=True,caller_cases=sum(c.caller for c in cases),caller_entry=hex(WALK),direct_and_caller_cases=len(cases),executions=len(cases)*3,cuts=cuts,cut_executions=cuts*3,callback_contracts_only=True,new_matching_credit=0,source_installed=False)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(result)
if __name__=='__main__':main()
