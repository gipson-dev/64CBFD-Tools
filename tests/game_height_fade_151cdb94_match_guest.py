"""Exercise the original callback and both compiler stages with the linked dispatcher."""
from tools.tests.game_height_fade_151cdb94_match_proof import *
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.tests.game_owner_float_payload_oracle import FactoryOracle,Case,data
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read

import math
A,S,T,L,H,ENTRY=0x32000,0x42000,0x52000,0x62000,0x72000,0x151cdb94
def cases():
    rings=[(4,-128,0),(4,-1,1),(1,0,0),(3,1,2),(4,2,3),(5,3,0),(8,5,7),(8,8,4),(8,7,2),(25,25,0),(25,20,14)]
    for cap,num,first in rings:
        for i in range(16):
            for j in range(2):
                yield cap,num,first,i,j
def fixture(row):
    cap,num,first,i,j=row
    m={STACK+t:(t*37+21*j+7)&255 for t in range(-256,128)}
    for p,n in ((A,160),(T,28*cap)):
        m.update({p+a:(a*53+17*i+9)&255 for a in range(-4,n+4)})
    put(m,A+0x94,T)
    m[A+0x25]=cap;m[A+0x2c]=num&255;m[A+0x2d]=first;m[A+0x2e]=(first+max(0,num))%cap
    put(m,A+28,99,2);put(m,A+30,0,2)
    for hi,lo,pos,name,val in HEIGHT_LITERALS:put(m,SYMBOLS[name],val)
    start=(-3.5,0.0,128.,-18.)[i%4]
    distance=(0.,1.,-3.,32.,256.,1000.,0.125,1e-4,1.,128.,16.,-1.,2.,0.,1.,5.)[i]
    for h in range(cap):
        at=T+((first+h)%cap)*28
        fraction=(0.0,0.05,0.19699999,0.1970000118,0.19701,0.3,0.55,0.89,0.9,0.900001,0.95,1.,1.125,-.001,-.35,-4.e7,1e8)[(h+i+j)%17]
        if h==0:fraction=0.
        elif h==num-1:fraction=1.
        put(m,at+4,bits(start+distance*fraction))
    return m
class Probe(FactoryOracle):
    def __init__(self,ws,x):
        super().__init__(ws,fixture(x),Case(phase=(x[-1]&1)*8),entry=ENTRY,arguments=(A,))
        self.rr=self.r[:];self.ff=self.f[:];self.fcsr=0x04
    def execute(self,w):
        op,rs,rt,rd,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and rs==16 and fn==5:
            self.f[fd]=self.f[rd]&0x7fffffff
            return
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
TABLE=image(0x8008a284,32);assert int.from_bytes(TABLE[28:32],'big')==ENTRY
class Via(Probe):
    def __init__(self,ws,x,mode):
        memory=fixture(x)
        memory[A+0x2f]=memory[A+0x30]=0
        memory[A+0x24]=7 if mode!=3 else 255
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
    for _,_,_,name,value in HEIGHT_LITERALS:assert data(q.memory,SYMBOLS[name],4)==value.to_bytes(4,'big')
    return tuple(data(q.memory,p-4,n+8)for p,n in ((A,160),(T,28*x[0])))
F=lambda x:floating(bits(x))
def model(x):
    m=fixture(x)
    cap,n,first,i,j=x
    points=[T+28*((first+t)%cap)for t in range(n)]
    if points:
        heights=[floating(int.from_bytes(data(m,at+4,4),'big')) for at in points]
        span=abs(F(heights[-1]-heights[0]))
        if span:
            inv=F(1./span)
            low=F(span*floating(0x3e49ba5f))
            high=F(span-F(span*floating(0x3dcccccd)))
            for at,y in zip(points,heights):
                delta=F(y-heights[0])
                level=255
                if delta<low:level=int(F(F(delta*F(inv*floating(0x40a26fc1)))*255.))
                elif delta>high:level=int(F(F(F(span-delta)*F(inv*10.))*255.))
                put(m,at+20,(level&255)if 0<=level<=0xffffffff else 255,2)
    return tuple(data(m,p-4,n+8)for p,n in ((A,160),(T,28*x[0])))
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
    original=struct.unpack('>163I',(O/'original-target.bin').read_bytes())
    streams=[original,height_words(*payload(RAW,FN)),bound_blob(*payload(O/'selected-v31-generated.o',FN),SYMBOLS)]
    assert list(streams[2])==list(original) and [i for i,(a,b)in enumerate(zip(original,streams[1]))if a!=b]==[67]
    rows=list(cases())
    tests=[(x,m)for x in rows for m in (-1,0)]+[(x,m)for x in rows[:216:12]for m in (1,2,3)]
    seen=set();parent=set();all_cuts=0
    for x,m in tests:
        ref=check(streams,x,m)
        if m<0:seen.update(ref.visits)
        else:parent.update(ref.visits)
        if (x,m)in ((rows[0],-1),(rows[238],0),(rows[306],-1),(rows[-3],0),(rows[-1],-1),(rows[3],-1),(rows[0],1)):
            for i in range(ref.all_accesses):
                check(streams,x,m,i);all_cuts+=len(streams)
    effects=[]
    for i in [k for k,w in enumerate(original) if w>>26==0x29]:
        assert original[i]>>26 ==0x29
        wrong=list(original);wrong[i]=0
        for x in rows:
            q=Probe(wrong,x);q.run()
            if visible(q,x)!=model(x):effects.append(i);break
        else:raise AssertionError(i)
    assert len(effects)==3
    missing=sorted(set(range(163))-{(pc-ENTRY)//4 for pc in seen})
    print('missing',missing)
    result=dict(passed=True,unvisited_words=missing,streams=3,profiles=len(tests),executions=3*len(tests),direct_cases=len(rows),through_callback=len(rows),dispatcher_profiles=len(tests)-len(rows),controlled_retirements=18,disabled_action_cases=18,skipped_actions=18,instruction_count_visited=len(seen),parent_visit_keys=len(parent),interrupted_prefix_runs=all_cuts,mutations=effects,independent_visible_oracle=True,FCSR_unsigned_conversion_paths=True,full_hardware_claim=False,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(result,flush=True)
if __name__=='__main__':main()
