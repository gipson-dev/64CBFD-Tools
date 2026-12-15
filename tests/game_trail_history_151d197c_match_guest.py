"""Exercise the original callback and both compiler stages with the linked dispatcher."""
from tools.tests.game_trail_history_151d197c_match_proof import *
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.tests.game_owner_float_payload_oracle import FactoryOracle,Case,data
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read

import math
A,S,T,L,H,ENTRY=0x32000,0x42000,0x52000,0x62000,0x72000,0x151d197c
def cases():
    cycles=[(4,0,0),(4,1,3),(4,2,0),(5,3,1),(8,7,7),(8,8,4),(8,6,2),(25,25,0)]
    for k,(cap,num,first) in enumerate(cycles):
        for i,limit in enumerate([0.,1.,2.,3.75,8.,1000.]):
            for j in range(4):
                yield cap,num,first,limit,k,i,j
    for k in range(8,14):
        for j in range(4):
            yield 8,(-128,-1,5,5,6,7)[k-8],5,(-1.,0.,1.,100.,400.,1000.)[k-8],k,0,j

    # Degenerate ring and zero-length crossing cases.
    for j in range(4):
        yield 1,2,0,0.0,0,0,j
        yield 4,3,3,-1.0,1,0,j

def fixture(row):
    cap,num,first,limit,k,i,j=row
    m={STACK+t:(t*37+21*k+7)&255 for t in range(-256,128)}
    for p,n in ((A,160),(S,32),(T,40*cap),(L,48),(H,352)):
        m.update({p+a:(a*53+17*i+9)&255 for a in range(-4,n+4)})
    put(m,A+0x98,S);put(m,A+0x94,T)
    m[A+0x25]=cap;m[A+0x2c]=num&255;m[A+0x2d]=first;m[A+0x2e]=(first+max(0,num))%cap
    def short(at,v):m[at]=v>>8&255;m[at+1]=v&255
    short(A+0x1c,[-32768,7,0,32767][j]);short(A+0x1e,[0,1,8,9][j])
    put(m,S,L if j&1 else 0);put(m,L+40,H);put(m,H+332,bits(1.25))
    for at,x in enumerate((limit,12.25,-3.5,[180.,255.,0.,38.25][j],0.625)):put(m,S+12+4*at,bits(x))
    for a in range(cap):
        for u in range(3):put(m,T+a*40+u*4,bits((a*3+u-6)*[.25,-1.375,.75][u]))
        put(m,T+a*40+12,bits(0. if j==2 else [0.,1.,3.5,.625,4.,1.5][(a+k)%6]))
    if k>=10:put(m,S+24,bits((-1024.,-0.25,2147483904.,4294967296.)[k-10]))
    return m
class Probe(FactoryOracle):
    def __init__(self,ws,x):
        super().__init__(ws,fixture(x),Case(phase=(x[-1]&1)*8),entry=ENTRY,arguments=(A,))
        self.rr=self.r[:];self.ff=self.f[:];self.fcsr=0x04
    def execute(self,w):
        op,rs,rt,rd,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and rs in (2,6)and rd==31:
            if rs==2:self.r[rt]=self.fcsr
            else:self.fcsr=self.r[rt]
            return
        if op==17 and rs==16 and fn==36:
            assert self.fcsr&3==1
            v=floating(self.f[rd])
            if not math.isfinite(v) or not -2**31<=int(v)<2**31:self.fcsr|=0x40;self.f[fd]=0x80000000
            else:self.f[fd]=int(v)&0xffffffff
            return
        super().execute(w)

PARENT,RETIRE,CLOCK=0x15147740,0x1516972c,0x800be9e4
ELF=(B/'conker/build/conker.us.elf').read_bytes()
def image(va,size):
    i=elf_slot_offset(ELF,va,size)
    return ELF[i:i+size]
P=struct.unpack('>100I',image(PARENT,400))
TABLE=image(0x8008a284,32);assert int.from_bytes(TABLE[24:28],'big')==ENTRY
class Via(Probe):
    def __init__(self,ws,x,mode):
        memory=fixture(x)
        memory[A+0x2f]=memory[A+0x30]=0
        memory[A+0x24]=6 if mode!=3 else 255
        memory[A+0x1f]|=0x10 if mode!=2 else 0
        put(memory,A+0x1c,0 if mode==1 else 99,2)
        if mode==1:memory[A+0x1f]|=1
        put(memory,CLOCK,1)
        memory.update({0x8008a284+i:b for i,b in enumerate(TABLE)})
        link=dict(zip(range(ENTRY,ENTRY+4*len(ws),4),ws))
        FactoryOracle.__init__(self,P,memory,Case(phase=(x[-1]&1)*8),entry=PARENT,arguments=(A,),connected=link)
        self.rr=self.r[:];self.ff=self.f[:];self.fcsr=0x04
    def record_call(self,t):
        assert t in (RETIRE,ENTRY) and self.r[4]==A,(hex(t),self.r[4])
        self.calls.append((t,(A,)))
    def hook(self,t):
        assert t==RETIRE
        self.r[2]=0xdeadbeef
def visible(q,x):
    assert q.rr[16:24]==q.r[16:24] and q.rr[28:]==q.r[28:] and q.ff[20:]==q.f[20:] and q.fcsr==0x04
    return tuple(data(q.memory,p-4,n+8)for p,n in ((A,160),(S,32),(T,40*x[0]),(L,48),(H,352)))

F=lambda x:floating(bits(x))
def model(x):
    m=fixture(x)
    def f(p):return floating(int.from_bytes(data(m,p,4),'big'))
    def write(p,v):put(m,p,bits(F(v)))
    cap,n,first,limit,k,i,j=x
    if j&1:write(S+28,1.25)
    points=[T+40*((first+t)%cap) for t in range(min(cap,n))][::-1]
    if n>1:
        total=0.
        for h,(new,old)in enumerate(zip(points,points[1:])):
            step=f(new+12)
            total=F(total+step)
            if total>limit:
                if step!=0.:
                    frac=F(F(total-limit)/step)
                    for dim in [0,4,8]:
                        a,b=f(old+dim),f(new+dim)
                        write(old+dim,a-F(F(a-b)*frac))
                    write(new+12,step*F(1.-frac))
                total=limit
                points=points[:h+2]
                m[A+0x2c]=len(points);m[A+0x2d]=(old-T)//40
                break
        inv=F(1./total)if total!=0. else 0.
        width=F(f(S+16)*f(S+28))
        scale=F(F(f(S+20)*f(S+28))*inv)
        fade=F(f(S+24)*inv)
        for at in points:
            write(at+28,width+F(total*scale));level=int(F(total*fade))
            m[at+20]=level&255 if 0<=level<=0xffffffff else 255
            total=F(total-f(at+12))
    if j==3:m[S+8]=(32767*6)&255
    return tuple(data(m,p-4,n+8)for p,n in ((A,160),(S,32),(T,40*x[0]),(L,48),(H,352)))

def states(q):
    return q.r,q.f,q.hi,q.lo,q.memory,q.trace,q.calls,q.fcsr,q.condition,q.current_pc,q.delay_of,q.all_accesses
def check(streams,x,mode,cut=None):
    ref=None
    for ws in streams:
        q=Probe(ws,x) if mode<0 else Via(ws,x,mode)
        q.cut=cut
        try:q.run()
        except AccessBoundary:
            assert cut is not None and q.all_accesses==cut
        else:
            assert cut is None
            result=visible(q,x)
            if mode<0:
                assert q.r[2]==1 and result==model(x),(x,q.r[2])
            else:
                assert q.calls==([((ENTRY,RETIRE)[mode],(A,))] if mode<2 else []),q.calls
        if ref is None:ref=q
        else:assert states(ref)==states(q),(x,mode,cut)
    return ref
def main():
    dest=O/'guest-v17.json';assert not dest.exists()
    assert json.loads((O/'proof-v8.json').read_bytes())['passed']
    original=struct.unpack('>199I',(O/'original-target.bin').read_bytes())
    streams=[original]+[struct.unpack('>199I',payload(p,FN)[0])for p in (RAW,O/'selected-v31-generated.o')]
    rows=list(cases())
    tests=[(x,m)for x in rows for m in (-1,0)]+[(x,m)for x in rows[:216:12]for m in (1,2,3)]
    seen=set();parent=set();all_cuts=0
    for x,m in tests:
        ref=check(streams,x,m)
        if m<0:seen.update(ref.visits)
        else:parent.update(ref.visits)
        if (x,m)in ((rows[0],-1),(rows[99],0),(rows[161],-1),(rows[-3],0),(rows[-1],-1),(rows[3],-1),(rows[0],1)):
            for i in range(ref.all_accesses):
                check(streams,x,m,i);all_cuts+=len(streams)
    effects=[]
    for i in [14,71,72,75,78,92,141,174,189]:
        assert original[i]>>26 in (0x28,0x39)
        wrong=list(original);wrong[i]=0
        for x in rows:
            q=Probe(wrong,x);q.run()
            if visible(q,x)!=model(x):effects.append(i);break
        else:raise AssertionError(i)
    # The two filler copies after unconditional branches are unreachable.
    missing=sorted(set(range(199))-{(pc-ENTRY)//4 for pc in seen})
    assert missing==[107,168],missing
    for i in missing:
        assert original[i-2]>>16==0x1000 and (original[i-2]&65535)>1
    result=dict(passed=True,unreachable_copies=missing,streams=3,profiles=len(tests),executions=3*len(tests),direct_cases=len(rows),through_callback=len(rows),dispatcher_profiles=len(tests)-len(rows),controlled_retirements=18,disabled_action_cases=18,skipped_actions=18,instruction_count_visited=len(seen),parent_visit_keys=len(parent),interrupted_prefix_runs=all_cuts,mutations=effects,independent_visible_oracle=True,FCSR_unsigned_conversion_paths=True,full_hardware_claim=False,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(result,flush=True)
if __name__=='__main__':main()
