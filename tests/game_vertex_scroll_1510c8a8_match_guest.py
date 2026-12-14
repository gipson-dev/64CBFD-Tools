"""Check both vertex runs, the original frame dispatcher and the saved offset boundary."""
from tools.tests.game_vertex_scroll_1510c8a8_match_qualify import *
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary,TrackedCode
from tools.tests.game_animation_timeline_oracle import bits,floating
from dataclasses import dataclass, replace
import itertools,math
RECORD,COUNT,VERTS,TICK,SCALE=0x800D9E60,0x800D9E64,0x800B0E10,0x800BE9E4,0x800A2CC0
A,B0,B1,V0,V1,ALT=0x30000,0x90000,0x50000,0x60000,0x70000,0x80000
CLOCK=0x800CBD4E
CALLER=0x151749F8;SIN=0x15047D60;COS=0x15047C00
CALLBACK=0x15200000
CALLER_WORDS=struct.unpack('>43I',(O/'original-caller.bin').read_bytes())
assert SYMBOLS['sinf']==SIN and SYMBOLS['cosf']==COS
assert tuple(bound_blob(*payload(B/'conker/build/src/game/generated_1A1E50.c.o','func_151749F8'),SYMBOLS))==CALLER_WORDS
SCALE_BITS=0x38c90fdb
half=lambda x:((x&0xffff)^0x8000)-0x8000
u32=lambda x:x&0xffffffff
sing=lambda x:floating(bits(x))
@dataclass(frozen=True)
class Case:
    active:int=1
    mode:int=0
    first:int=3
    second:int=2
    start0:int=1
    start1:int=4
    base:int=0xfffe
    step:int=173
    radius:int=117
    ticks:int=1
    phase:int=0
    caller:int=0
    seed:int=0
    mutation:int=0
    alias:int=0
    profile:int=0
def streams():
    return (struct.unpack('>151I',(O/'original-target.bin').read_bytes()),
        tuple(bound_blob(*payload(RAW,FN),{**SYMBOLS,'.rodata':SCALE})),
        tuple(bound_blob(*payload(O/'selected-v12-generated.o',FN),SYMBOLS)))
def home(c):return STACK+c.phase-24*c.caller
def fixture(c):
    m={STACK+c.phase+i:(i*17+165+c.seed*29)&255 for i in range(-768,192)}
    def fill(p,n):
        assert p+n<=STACK-768 or p>STACK+200
        for i in range(n):m[p+i]=(i*29+c.seed*11+(p>>15)*7)&255
    fill(A,20)
    for start,p,n,v in ((c.start0,B0,c.first,V0),(c.start1,B1,c.second,V1)):
        fill(p,4*(max(n,0)+2));fill(v,16*(start+max(n,0)+2))
    fill(ALT,16*(c.start1+max(c.second,0)+2))
    put(m,RECORD,A);m[COUNT]=c.active;put(m,VERTS,V0);put(m,VERTS+4,V1);put(m,TICK,c.ticks);put(m,SCALE,SCALE_BITS)
    put(m,A,0 if c.first<0 else B0);put(m,A+4,0 if c.second<0 else B1)
    m[A+8]=max(0,c.first);m[A+9]=max(0,c.second);m[A+10]=c.start0;m[A+11]=c.start1;m[A+12]=c.mode
    put(m,A+14,c.base,2);put(m,A+16,c.step,2);put(m,A+18,c.radius,2)
    if c.active==2:
        # Deliberately synthetic. The count byte overlaps pointer slot 1.
        extra=0x020b0000;put(m,COUNT,extra);fill(extra,20)
        put(m,extra,0);put(m,extra+4,B1);m[extra+9]=2;m[extra+11]=1;m[extra+12]=0
    if c.alias==1:put(m,VERTS+4,V0)
    if c.alias==2:put(m,A+4,V0+c.start0*16+8)
    if c.alias==3:put(m,A,V0+c.start0*16+4)
    if c.caller:
        put(m,0x800b0e00,0x12345);put(m,0x800b0e04,0x67890);put(m,0x800b0df0,0xa0000)
        m[0xa000b]=c.seed%2;put(m,0x8008cd08,CALLBACK);m[0x800be616]=c.seed&2;put(m,CLOCK,0xffdb,2)
    return m
def trig(c,t,arg):
    if c.profile:
        return bits((1.0,-1.0,-0.5,0.25,-0.0,0.75)[(c.profile+(t==COS))%6])
    return bits((math.sin if t==SIN else math.cos)(floating(arg)))
def mutation(m,c,t):
    if t==SIN and c.mutation&1:
        put(m,VERTS,V1);put(m,VERTS+4,ALT);put(m,A+18,123,2)
    if t==COS and c.mutation&2:
        put(m,A+18,321,2);put(m,A,B1);m[A+8]=1
    if t==COS and c.mutation&4:m[COUNT]=0
def reference(initial,c):
    mem=dict(initial);calls=[]
    if c.caller:calls.extend([(0x15165f70,()),(0x15195ff0,(read(initial,0x800b0e00),read(initial,0x800b0e04))),(ENTRY,())])
    if c.active and not c.mode:
        if c.first>=0:
            phase=(c.base+c.step*c.ticks)&0xffff;put(mem,A+14,phase,2)
            angle=bits(phase*floating(SCALE_BITS))
            for t in (SIN,COS):calls.append((t,(angle,)));mutation(mem,c,t)
            radius=read(mem,A+18,2)
            ds,dt=[half(int(sing(radius*floating(trig(c,t,angle))))) for t in(SIN,COS)]
        else:ds,dt=half(read(initial,home(c)-22,2)),half(read(initial,home(c)-24,2))
        for k in (0,1):
            base=V0 if not k else read(mem,VERTS+4)
            if read(mem,A+k*4):
                for j in range(mem[A+8+k]):
                    vertex=base+(mem[A+10+k]+j)*16
                    for i,offset in enumerate((ds,dt)):
                        saved=read(mem,A+k*4)
                        coord=half(read(mem,saved+4*j+2*i,2))
                        put(mem,vertex+8+2*i,(coord+offset)&65535,2)
        if c.active==2:
            for j in range(2):
                for i,offset in enumerate((ds,dt)):
                    put(mem,V1+16*(1+j)+8+i*2,(read(mem,B1+j*4+i*2,2)+offset)&65535,2)
    if c.caller:
        if c.seed%2:calls.append((CALLBACK,(0xfffffffe,)))
        if not c.seed&2:calls.extend([(0x1517de5c,()),(0x151880c0,())])
        put(mem,CLOCK,(0xffdb+(c.ticks<<6))&65535,2)
    return calls,mem
class Scroll(FactoryOracle):
    def __init__(self,w,c):
        own=dict(zip(range(ENTRY,ENTRY+604,4),w))
        super().__init__(CALLER_WORDS if c.caller else w,fixture(c),c,entry=CALLER if c.caller else ENTRY,s=SYMBOLS,arguments=(1,0xfffffffe),connected=own if c.caller else {})
        self.code=TrackedCode(self.code,self);self.initial=dict(self.memory)
    def record_call(self,t):
        if t in(SIN,COS):a=(self.f[12],)
        elif t==0x15195ff0:a=tuple(self.arguments(2))
        elif t==CALLBACK:a=tuple(self.arguments(1))
        else:assert t in(ENTRY,0x15165f70,0x1517de5c,0x151880c0),hex(t);a=()
        self.calls.append((t,a))
    def hook(self,t):
        assert t!=ENTRY
        c=self.case
        if t in(SIN,COS):mutation(self.memory,c,t)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for i in (1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.f[:20]=[0xa5000000+i for i in range(20)]
        if t in(SIN,COS):self.f[0]=trig(c,t,self.calls[-1][1][0])
        self.hi,self.lo,self.condition=0xdead1010,0xdead1011,True
def check(w,c):
    m=Scroll(w,c).run();calls,expected=reference(m.initial,c)
    assert calls==m.calls,(c,calls,m.calls)
    public=lambda m:{p:b for p,b in m.items() if not STACK+c.phase-768<=p<STACK+c.phase+192}
    assert public(m.memory)==public(expected),(c,[(hex(p),b,m.memory.get(p))for p,b in public(expected).items()if m.memory.get(p)!=b][:8])
    return m
def cases():
    for caller in (0,1):
        for seed in range(4):
            b=Case(seed=seed,phase=8*(seed%2),caller=caller)
            yield replace(b,active=0)
            for mode in (1,128,255):yield replace(b,mode=mode)
            for a,d in itertools.product((-1,0,1,3,4),repeat=2):yield replace(b,first=a,second=d)
            for j in range(8):yield replace(b,mutation=j)
            for j in (1,2,3):yield replace(b,alias=j,start1=1)
            for j,ph in enumerate((0,1,8192,16384,32768,49152,65535)):
                for ticks in (0,1,2,255,0xffffffff,0x80000000):
                    yield replace(b,base=ph,step=(0,1,173,65535)[seed],ticks=ticks,radius=(0,117,32768,65535)[seed],profile=j if seed&1 else 0)
        yield Case(caller=caller,active=2)
        yield Case(caller=caller,first=255,second=255,start0=255,start1=255,step=0xffff,radius=0xffff)
def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.calls,m.trace,m.current_pc,m.delay_of,m.condition
def main():
    dest=O/'guest-v17.json';assert not dest.exists()
    programs=streams();vec=list(cases());seen=set();cuts=0;stale=0
    for c in vec:
        ms=[check(w,c) for w in programs]
        assert state(ms[0])==state(ms[1])==state(ms[2]),c
        seen.update(ms[0].visits)
        if c.active and not c.mode and c.first<0 and c.second>0:stale+=1
    unreachable={ENTRY+i*4 for i in range(151)}-seen
    assert unreachable=={0x1510c974,0x1510c978,0x1510c97c,0x1510c9b8,0x1510c9bc,0x1510c9c0},sorted(map(hex,unreachable))
    for c in (Case(active=0),Case(active=2),Case(mode=255),Case(first=-1),Case(second=-1),Case(first=0,second=0),Case(),Case(caller=1,seed=1),Case(caller=1,seed=2,mutation=7),Case(caller=1,seed=3,first=-1)):
        for cut in range(check(programs[0],c).all_accesses):
            ms=[]
            for w in programs:
                m=Scroll(w,c);m.cut=cut
                try:m.run()
                except AccessBoundary:ms.append(m)
                else:raise AssertionError('Cut failed')
            assert state(ms[0])==state(ms[1])==state(ms[2]);cuts+=1
    row=dict(passed=True,caller_cases=sum(c.caller for c in vec),cases=len(vec),executions=len(vec)*3,guest_only_unwritten_pairs=stale,synthetic_second_pointer_cases=sum(c.active==2 for c in vec),visited=151-len(unreachable),unreachable_u16_sign_fixups=sorted(map(hex,unreachable)),cuts=cuts,cut_executions=cuts*3,providers_bounded=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(row)
if __name__=='__main__':main()
