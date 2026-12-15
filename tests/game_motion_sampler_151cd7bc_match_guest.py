"""Exercise the original callback and both compiler stages with the linked dispatcher."""
from tools.tests.game_motion_sampler_151cd7bc_match_proof import *
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.tests.game_owner_float_payload_oracle import FactoryOracle,Case,data
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read

import math


A,S,T,ENTRY=0x32000,0x42000,0x52000,0x151cd7bc
PARENT,RETIRE,CLOCK,DT,ANGLE,RNG,SINE,SEED=0x15147740,0x1516972c,0x800be9e4,0x800be9a4,0x15144b68,0x150ada68,0x15047d60,0x800885b0
ELF=(B/'conker/build/conker.us.elf').read_bytes()
P=struct.unpack('>100I',span(ELF,PARENT,400))
H={}
for va,n in ((ANGLE,24),(RNG,25),(SINE,104)):
    H.update(zip(range(va,va+4*n,4),struct.unpack('>%dI'%n,span(ELF,va,4*n))))
TAB=span(ELF,TABLE,72);assert int.from_bytes(TAB[36:40],'big')==ENTRY
F=lambda x:floating(bits(x))
getf=lambda m,p:floating(int.from_bytes(data(m,p,4),'big'))
const={p:int.from_bytes(span(ELF,p,4),'big') for p in [0x800a56a4,0x8009f740,*range(0x80098d90,0x80098da4,4),*range(0x80085eb0,0x80085ec0,4)]}
tau=floating(const[0x800a56a4])
def cases():
    for cap,num,first in [(2,0,0),(2,1,1),(3,1,2),(4,2,2),(5,3,4),(8,7,0),(8,7,7),(9,7,2),(9,8,1),(9,0,3)]:
        for i in range(20):
            for j in range(2):yield cap,num,first,i,j
def blocks(x):return ((A,156),(T,28*x[0]),(S,80),(SEED,8))
def fixture(row):
    cap,num,first,i,j=row
    m={STACK+t:(t*37+21*j+7)&255 for t in range(-384,128)}
    for p,n in blocks(row):m.update({p+a:(a*53+17*i+9)&255 for a in range(-4,n+4)})
    put(m,A+0x94,T);put(m,A+0x98,S)
    m[A+37]=cap;m[A+44]=num;m[A+45]=first;m[A+46]=(first+num)%cap
    put(m,A+28,99,2);put(m,A+30,0x82 if j else 0,2)
    m[A+47]=0;m[A+48]=9;m[A+36]=255
    for hi,lo,pos,name,val in MOTION_LITERALS:put(m,SYMBOLS[name],val)
    for p,w in const.items():put(m,p,w)
    put(m,CLOCK,1)
    step=[0,0,0,0,0,-.25,1,1.5,2,3,4,8,.01,12,1,2,0,2,4,.125][i]
    pending=[0,.99999994,1,1.00000012,2,3,.726987,.9,1,0,0,.1,4.6,.9,1.5,3.25,6.2,1,1.2,2.75][i]
    put(m,DT,bits(step))
    seed=[0,1,0xffffffffffffffff,0x1111222233334444,0x881bd73f12345678,0xabc123][(i+3*j)%6]
    put(m,SEED,seed,8)
    for k,v in enumerate((-12.25,100+j,17.125)):put(m,A+16+k*4,bits(v))
    a=[0.,.0000001,tau,-2.5,7.,19.,-14.][i%7]
    cycle=[-16384.,16383.9,16384.,32775.,345.75][i%5]
    for k,v in enumerate((2.,4.,a,1.-j,.7,-.23,-15.,-7.,-4.+j,8.,1.5,(-1. if j else 3.1),-.11,5.5,-300.,cycle,pending,20.)):
        put(m,S+k*4,bits(v))
    return m
def sine(x):
    g=lambda p:floating(const[p])
    exp=(bits(x)>>22)&511
    if exp<230:return x
    n=0
    if exp>=255:
        n=int(F(F(x*g(0x80085eb0))+.5))
        x=F(F(x-F(n*g(0x80085eb4)))-F(n*g(0x80085eb8)))
    xx=F(x*x);v=g(0x80098da0)
    for off in (12,8,4):v=F(F(v*xx)+g(0x80098d90+off))
    z=F(x+F(F(x*xx)*v))
    return -z if n&1 else z
def model(x,record=False):
    m=fixture(x);cap,count,first,i,j=x
    g=lambda off:getf(m,S+off)
    setg=lambda off,v:put(m,S+off,bits(v))
    step=getf(m,DT);events=[]
    for off,rate in [(8,16),(12,20),(44,48)]:
        a=F(g(off)+F(step*g(rate)));events.append((ANGLE,(bits(a),)))
        while a>tau:a=F(a-tau)
        while a<0:a=F(a+tau)
        setg(off,a)
    pending=F(g(64)+F(step*F(.273013)))
    seed=int.from_bytes(data(m,SEED,8),'big')
    v=((seed&1)<<32)|((seed>>1)&0xffffffff);v^=(seed<<12)&0xffffffff
    v^=(v>>20)&0xfff;put(m,SEED,v,8);events.append((RNG,()))
    r=F((v&65535)*floating(const[0x8009f740]))
    cycle=F(g(60)+F(F(F(10220.+F(r*9434.))*F(.01))*step))
    while cycle>=16384.:cycle=F(cycle-16384.)
    setg(60,cycle)
    if pending>1:
        events.extend((SINE,(bits(g(k)),))for k in (8,12,44))
        inv=F(1./pending);elapsed=F(g(32)+step)
        vals=[g(24),g(28),g(52),cycle,elapsed]
        targets=[F(F(sine(g(p))*g(radius))+getf(m,A+base)) for p,radius,base in ((8,0,16),(12,4,24))]
        targets.append(F(F(sine(g(44))*g(40))+g(36)))
        deltas=[F(F(a-b)*inv)for a,b in zip(targets,vals)]+[F(F(cycle-g(56))*inv),-F(elapsed*inv)]
        while pending>1:
            cur=T+28*m[A+46];speed=F(-3.772)
            height=F(getf(m,A+20)+F(F(speed*step)+F(F(-.1275000125)*F(step*step))))
            for k,v in enumerate([vals[0],height,vals[1],F(speed+F(F(-.255000025)*step)),vals[2]]):
                put(m,cur+4*k,bits(v))
            put(m,cur+20,255,2);put(m,cur+24,bits(vals[3]))
            if m[A+44]==cap-1:m[A+45]=(m[A+45]+1)%cap
            m[A+44]=min(m[A+44]+1,cap-1);m[A+46]=(m[A+46]+1)%cap
            vals=[F(a+b)for a,b in zip(vals,deltas)];pending=F(pending-1)
        for k,v in zip((24,28,52,56,32),vals):setg(k,v)
    setg(64,pending)
    if record:return events
    return tuple(data(m,p-4,n+8)for p,n in blocks(x))
class Probe(FactoryOracle):
    def __init__(self,ws,x,mode=-1):
        memory=fixture(x);link=dict(H);self.x=x
        if mode>=0:
            if mode==1:put(memory,A+28,0,2);memory[A+31]|=1;put(memory,CLOCK,1)
            if mode==2:memory[A+48]=0
            if mode==3:memory[A+48]=18
            memory.update({TABLE+i:b for i,b in enumerate(TAB)})
            link.update(zip(range(ENTRY,ENTRY+4*len(ws),4),ws))
        super().__init__(ws if mode<0 else P,memory,Case(phase=(x[-1]&1)*8),entry=ENTRY if mode<0 else PARENT,arguments=(A,),connected=link)
        self.rr=self.r[:];self.ff=self.f[:];self.fcsr=0x04
    def execute(self,w):
        op,rs,rt,rd,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and rs==16 and fn in (4,6,7):
            v=self.f[rd]
            self.f[fd]=bits(math.sqrt(floating(v))) if fn==4 else v if fn==6 else v^0x80000000
            return
        if op in (55,63):
            assert self.r[rs]+((w&65535)-65536)==SEED
            self.dispatched_word=w;prior=self.own_instruction;self.own_instruction=True
            try:
                if op==55:self.r[rt]=self.get(SEED,8)
                else:self.put(SEED,self.r[rt],8)
            finally:self.own_instruction=prior
            return
        if op==0 and fn in (56,58,60,62,63):
            n=fd+(32 if fn>=60 else 0);v=self.r[rt]&0xffffffffffffffff
            if fn==63 and v>>63:v-=1<<64
            self.r[rd]=((v<<n)if fn in (56,60)else(v>>n))&0xffffffffffffffff
            return
        if op==15 and RNG<=self.current_pc<RNG+100:
            self.r[rt]=(w&65535)<<16
            return
        if op==12 and RNG<=self.current_pc<RNG+100:
            self.r[rt]=self.r[rs]&(w&65535)
            return
        if op==0 and fn in (37,38) and RNG<=self.current_pc<RNG+100:
            self.r[rd]=(self.r[rs]|self.r[rt]) if fn==37 else(self.r[rs]^self.r[rt])
            return
        super().execute(w)
    def record_call(self,t):
        if t in (SINE,ANGLE):args=(self.f[12],)
        elif t==RNG:args=()
        else:
            args=(A,);assert t in (RETIRE,ENTRY) and self.r[4]==A,(hex(t),self.r[4])
        self.calls.append((t,args))
    def hook(self,t):
        assert t==RETIRE
        self.r[2]=0xdeadbeef
def visible(q,x):
    assert q.rr[16:24]==q.r[16:24] and q.rr[28:]==q.r[28:] and q.ff[20:]==q.f[20:]
    for _,_,_,name,value in MOTION_LITERALS:assert data(q.memory,SYMBOLS[name],4)==value.to_bytes(4,'big')
    return tuple(data(q.memory,p-4,n+8)for p,n in blocks(x))
def states(q):
    return q.r,q.f,q.hi,q.lo,q.memory,q.trace,q.calls,q.fcsr,q.condition,q.current_pc,q.delay_of,q.all_accesses
def check(streams,x,mode,cut=None):
    ref=None
    for idx,ws in enumerate(streams):
        q=Probe(ws,x,mode);q.cut=cut
        try:q.run()
        except AccessBoundary:
            assert cut is not None and q.all_accesses==cut
        else:
            assert cut is None
            result=visible(q,x)
            if mode<0:assert q.r[2]==1
            if mode<1:
                want=model(x)
                assert result==want,(x,mode,idx,[(j,k,a,b)for j,(u,v)in enumerate(zip(result,want))for k,(a,b)in enumerate(zip(u,v)) if a!=b][:12])
                assert q.calls==([(ENTRY,(A,))] if mode==0 else [])+model(x,True),(x,q.calls,model(x,True))
            else:assert q.calls==([(RETIRE,(A,))] if mode in(1,3) else [])
        if ref is None:ref=q
        elif idx==2:assert states(ref)==states(q),(x,mode,cut)
        else:assert (ref.memory,ref.trace,ref.calls,ref.all_accesses)==(q.memory,q.trace,q.calls,q.all_accesses),(x,mode,cut)
    return ref
def main():
    dest=O/'guest-v17.json';assert not dest.exists()
    assert json.loads((O/'proof-v8.json').read_bytes())['passed']
    original=struct.unpack('>246I',(O/'original-target.bin').read_bytes())
    streams=[original,motion_words(*payload(RAW,FN)),bound_blob(*payload(O/'selected-v31-generated.o',FN),SYMBOLS)]
    assert list(streams[2])==list(original)==normalize(streams[1])
    rows=list(cases())
    tests=[(x,m)for x in rows for m in (-1,0)]+[(x,m)for x in rows[:216:12]for m in (1,2,3)]
    seen=set();parent=set();all_cuts=0
    for x,m in tests:
        ref=check(streams,x,m)
        if m<0:seen.update(ref.visits)
        else:parent.update(ref.visits)
        if (x,m)in ((rows[0],-1),(rows[12],0),(rows[102],-1),(rows[164+8],0),(rows[-3],0),(rows[-1],-1),(rows[0],1),(rows[8],-1)):
            for i in range(ref.all_accesses):
                check(streams,x,m,i);all_cuts+=len(streams)
    effects=[];transient=[]
    for i,w in enumerate(original):
        if w>>26 not in (0x28,0x29,0x2b,0x39)or w>>21&31==29:continue
        wrong=list(original);wrong[i]=0
        for x,m in [(x,-1) for x in rows]:
            q=Probe(wrong,x,m)
            try:q.run()
            except AssertionError:effects.append(i);break
            if visible(q,x)!=model(x):effects.append(i);break
            if i==163 and model(x,True)[-1][0]==SINE:
                ref=Probe(original,x,m);ref.run()
                assert ref.trace!=q.trace and any(w[:3]==('W',T+28*((x[1]+x[2])%x[0])+12,4) and w[3]==bits(-3.772) for w in ref.trace)
                transient.append(i);effects.append(i);break
        else:raise AssertionError(i)
    missing=sorted(set(range(246))-{(pc-ENTRY)//4 for pc in seen})
    result=dict(passed=True,unvisited_words=missing,streams=3,profiles=len(tests),executions=3*len(tests),direct_cases=len(rows),through_callback=len(rows),dispatcher_profiles=len(tests)-len(rows),controlled_failure_profiles=0,helper_words=153,retirements=36,instruction_count_visited=246-len(missing),parent_visit_keys=len(parent),interrupted_prefix_runs=all_cuts,mutations=effects,transient_stores=transient,independent_visible_oracle=True,full_hardware_claim=False,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(result,flush=True)
if __name__=='__main__':main()
