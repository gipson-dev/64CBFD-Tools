"""Exercise the original callback and both compiler stages with the linked dispatcher."""
from tools.tests.game_ribbon_update_151cec54_match_proof import *
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.tests.game_owner_float_payload_oracle import FactoryOracle,Case,data
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read

import math


A,S,T,L,M,ENTRY=0x32000,0x42000,0x52000,0x62000,0x72000,0x151cec54
PARENT,RETIRE,CLOCK,POSITION,NORM=0x15147740,0x1516972c,0x800be9e4,0x151cec10,0x15143e64
ELF=(B/'conker/build/conker.us.elf').read_bytes()
P=struct.unpack('>100I',span(ELF,PARENT,400))
H={}
for va,n in ((POSITION,17),(NORM,12)):
    H.update(zip(range(va,va+4*n,4),struct.unpack('>%dI'%n,span(ELF,va,4*n))))
TAB=span(ELF,TABLE,72);assert int.from_bytes(TAB[60:64],'big')==ENTRY
def cases():
    rings=[(4,0,0),(3,1,2),(4,2,2),(5,3,4),(8,7,0),(8,7,7),(8,7,2),(25,24,2),(25,20,14),(25,23,1)]
    for cap,num,first in rings:
        for i in range(20):
            for j in range(2):
                yield cap,num,first,i,j
def blocks(x):return ((A,160),(T,40*x[0]),(S,40),(L,64),(M,80))
def pointers(row):
    i,j=row[-2:]
    return (0 if i==6 else L,M if j or i==6 else 0)
def fixture(row):
    cap,num,first,i,j=row
    m={STACK+t:(t*37+21*j+7)&255 for t in range(-256,128)}
    for p,n in blocks(row):m.update({p+a:(a*53+17*i+9)&255 for a in range(-4,n+4)})
    owner,attachment=pointers(row)
    put(m,A+0x94,T);put(m,A+0x98,S);put(m,S,owner);put(m,S+8,attachment)
    put(m,L,0 if i==0 else L+4);m[L+59]=23;m[S+4]=22 if i==1 else 23
    nxt=(first+num)%cap
    m[A+0x25]=cap;m[A+0x2c]=num;m[A+0x2d]=first;m[A+0x2e]=nxt
    put(m,A+28,99,2);put(m,A+30,(0x82 if j else 0)|(0 if i==4 else 4),2)
    m[A+47]=0;m[A+48]=15;m[A+36]=255
    for hi,lo,pos,name,val in RIBBON_LITERALS:put(m,SYMBOLS[name],val)
    put(m,CLOCK,(-1 if i==2 else 0 if i==3 else j+1)&0xffffffff)
    m[S+28]=(0x88 if j else 0)|(0 if i in (5,8,17) else 2)|(1 if i in (10,11,16,17) else 0)
    for k,v in enumerate((2.,3.,4.,5.)):put(m,S+12+4*k,bits(v))
    move=[(3.,2.,-4.),(-8.,2.,1.),(0.,6.,0.),(0.,0.,0.),(2.,5.,8.),(-4.,0.,0.),(0.,-3.,0.),(0.,0.,0.),(.000099,0.,0.),(.0001,0.,0.),(.000101,0.,0.),(3.,4.,0.),(.00999,1.,0.),(.01,1.,0.),(.01001,1.,0.),(0.,2.,0.),(0.,0.,-5.),(-3.,0.,4.),(4.,-2.,3.),(-.75,0.,.25)][i]
    point=(0.,0.,0.) if i>=8 else (-7.,3.,-1.)
    for k,v in enumerate(point):
        put(m,A+16+4*k,bits(v));put(m,L+20+4*k,bits(v+move[k]+(1. if attachment else 0.)))
        put(m,M+64+4*k,bits(v+move[k]-(1. if not attachment else 0.)))
    for h in range(cap):
        at=T+h*40
        px,pz=(h-4.25,h*2.+j)
        if 12<=i<=15:
            px,pz=0.,0.
            if h==(nxt-2)%cap and i!=15:px=F(1.-(.00999,.01,.01001)[i-12])
        for k,v in enumerate((px,-4.,pz,1.,1. if i>=12 else 0.125)):put(m,at+4*k,bits(v))
    return m
F=lambda x:floating(bits(x))
getf=lambda m,p:floating(int.from_bytes(data(m,p,4),'big'))
def model(x,fail=False):
    m=fixture(x);cap,count,old,i,j=x
    out=lambda:tuple(data(m,p-4,n+8)for p,n in blocks(x))
    if i<4:return out()
    if fail:
        m[A+31]&=~4
        return out()
    owner,attachment=pointers(x);src=M+64 if attachment else L+20
    xyz=[getf(m,src+t)for t in (0,4,8)]
    dx,dy,dz=[F(v-getf(m,A+16+4*k)) if m[A+31]&4 else F(v-v) for k,v in enumerate(xyz)]
    for k in range(12):m[A+16+k]=m[src+k]
    horizontal=F(math.sqrt(F(F(dx*dx)+F(dz*dz))))
    if not(m[S+28]&1) and horizontal:
        m[S+28]|=1
        inv=F(1./horizontal)
        for k,v in enumerate((-F(dz*inv),F(dx*inv))):
            put(m,S+12+4*k,bits(v*51.));put(m,S+20+4*k,bits(v))
    m[A+31]|=4
    length=F(math.sqrt(F(F(F(dx*dx)+F(dy*dy))+F(dz*dz))))
    if length>F(.0001):
        n=m[A+46];cur=T+40*n
        for k in range(12):m[cur+k]=m[A+16+k]
        for k in range(16):m[cur+24+k]=m[S+12+k]
        scale=F(1./horizontal) if horizontal else 1.
        for k,value in [(12,length),(16,scale),(20,0.)]:put(m,cur+k,bits(value))
        m[A+46]=(n+1)%cap;m[A+44]=min(cap-1,count+1);m[A+45]=(old+(count==cap-1))%cap
        prev=T+40*((n-1)%cap);prior=T+40*((n-2)%cap)
        if m[A+44]>=3 and m[S+28]&2:
            def tangent(offset):
                p=getf(m,prev+offset)
                return F(F(F(getf(m,cur+offset)-p)*scale)-F(F(getf(m,prior+offset)-p)*getf(m,prev+16)))
            u,v=-tangent(8),tangent(0);norm=F(F(u*u)+F(v*v))
            if norm>F(.0001):
                ratio=F(1./F(math.sqrt(norm)));u=F(u*ratio);v=F(v*ratio)
            else:u=v=0.
            for k,value in enumerate((u,v)):
                put(m,prev+24+k*4,bits(value*51.));put(m,prev+32+k*4,bits(value))
    return out()
class Probe(FactoryOracle):
    def __init__(self,ws,x,mode=-1):
        memory=fixture(x);link=dict(H);self.x=x
        if mode==-2:link.update({POSITION:0x03e00008,POSITION+4:0x00001025})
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
        super().execute(w)
    def record_call(self,t):
        if t==POSITION:
            args=(A+16,)+pointers(self.x)
            assert tuple(self.r[4:7])==args
        elif t==NORM:
            args=(self.r[4],);assert self.r[4]==self.r[29]+136
        else:
            args=(A,);assert t in (RETIRE,ENTRY) and self.r[4]==A,(hex(t),self.r[4])
        self.calls.append((t,args))
    def hook(self,t):
        assert t==RETIRE
        self.r[2]=0xdeadbeef
def visible(q,x):
    assert q.rr[16:24]==q.r[16:24] and q.rr[28:]==q.r[28:] and q.ff[20:]==q.f[20:]
    for _,_,_,name,value in RIBBON_LITERALS:assert data(q.memory,SYMBOLS[name],4)==value.to_bytes(4,'big')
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
            if mode<0:assert q.r[2]==int(x[3]>=2)
            if mode<1:
                want=model(x,mode==-2)
                assert result==want,(x,mode,idx,[(j,k,a,b)for j,(u,v)in enumerate(zip(result,want))for k,(a,b)in enumerate(zip(u,v)) if a!=b][:12])
            expected=([ENTRY]if mode==0 else [])+([POSITION]if mode<1 and x[3]>=4 else [])+([NORM]if mode in (-1,0) and x[3]>=4 else [])+([RETIRE] if mode in(1,3)or mode==0 and x[3]<2 else [])
            assert [t for t,_ in q.calls]==expected,(x,q.calls,expected)
        if ref is None:ref=q
        elif idx==2:assert states(ref)==states(q),(x,mode,cut)
        else:assert (ref.memory,ref.trace,ref.calls,ref.all_accesses)==(q.memory,q.trace,q.calls,q.all_accesses),(x,mode,cut)
    return ref
def main():
    dest=O/'guest-v17.json';assert not dest.exists()
    assert json.loads((O/'proof-v8.json').read_bytes())['passed']
    original=struct.unpack('>307I',(O/'original-target.bin').read_bytes())
    streams=[original,ribbon_words(*payload(RAW,FN)),bound_blob(*payload(O/'selected-v31-generated.o',FN),SYMBOLS)]
    assert list(streams[2])==list(original)==normalize(streams[1])
    rows=list(cases())
    tests=[(x,m)for x in rows for m in (-1,0)]+[(x,m)for x in rows[:216:12]for m in (1,2,3)]+[(x,-2)for x in rows if x[3]==6]
    seen=set();parent=set();all_cuts=0
    for x,m in tests:
        ref=check(streams,x,m)
        if m<0:seen.update(ref.visits)
        else:parent.update(ref.visits)
        if (x,m)in ((rows[0],-1),(rows[12],0),(rows[102],-1),(rows[164+8],0),(rows[-3],0),(rows[-1],-1),(rows[0],1),(rows[12],-2)):
            for i in range(ref.all_accesses):
                check(streams,x,m,i);all_cuts+=len(streams)
    effects=[]
    for i,w in enumerate(original):
        if w>>26 not in (0x28,0x29,0x2b,0x39)or w>>21&31==29:continue
        wrong=list(original);wrong[i]=0
        for x,m in [(x,-1) for x in rows]+[(rows[12],-2)]:
            q=Probe(wrong,x,m)
            try:q.run()
            except AssertionError:effects.append(i);break
            if visible(q,x)!=model(x,m==-2):effects.append(i);break
        else:raise AssertionError(i)
    missing=sorted(set(range(307))-{(pc-ENTRY)//4 for pc in seen})
    result=dict(passed=True,unvisited_words=missing,streams=3,profiles=len(tests),executions=3*len(tests),direct_cases=len(rows),through_callback=len(rows),dispatcher_profiles=len(tests)-len(rows)-20,controlled_failure_profiles=20,helper_words=29,retirements=76,instruction_count_visited=307-len(missing),parent_visit_keys=len(parent),interrupted_prefix_runs=all_cuts,mutations=effects,independent_visible_oracle=True,full_hardware_claim=False,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(result,flush=True)
if __name__=='__main__':main()
