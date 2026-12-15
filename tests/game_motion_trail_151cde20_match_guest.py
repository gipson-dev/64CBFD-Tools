"""Exercise the original callback and both compiler stages with the linked dispatcher."""
from tools.tests.game_motion_trail_151cde20_match_proof import *
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.tests.game_owner_float_payload_oracle import FactoryOracle,Case,data
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read

import math


from collections import Counter
A,S,T,L,V,D,G,M=0x32000,0x42000,0x52000,0x62000,0x72000,0x82000,0x800d2c9c,0x800a4ac8
ALLOC,TEXTURE,MODE,COMBINE,GEOM,COPY=[SYMBOLS[n]for n in PROVIDERS]
SETUP,RETIRE=0x151462c8,0x1516972c
ELF=(B/'conker/build/conker.us.elf').read_bytes()
P=struct.unpack('>52I',span(ELF,PARENT,208))
TAB=span(ELF,TABLE,76);assert int.from_bytes(TAB[36:40],'big')==ENTRY
F=lambda x:floating(bits(x))
getf=lambda m,p:floating(int.from_bytes(data(m,p,4),'big'))
half=lambda x:((x&65535)^32768)-32768
view=lambda i:[0,1,2,3,0xabcd0000,0x12340001,0xffff0002,0x80000003][i]
Z=SYMBOLS['D_800DD1D8'];X=SYMBOLS['D_800DD1E8'];TEX=SYMBOLS['D_80090B60'];SOURCE_TABLE=SYMBOLS['D_800AAEE0']
def cases():
    for cap,num,first in [(2,-1,0),(2,0,0),(2,1,1),(3,2,1),(3,2,2),(4,2,3),(5,3,4),(8,7,0),(8,7,7),(9,7,2),(9,8,1),(9,8,5)]:
        for i in range(8):
            for j in range(3):yield cap,num,first,i,j
def blocks(x):return ((A,156),(T,28*x[0]),(S,80),(V,32*x[0]+160),(D,24*x[0]+56),(G,4),(M,32),(Z,32),(SOURCE_TABLE,16))
def fixture(row):
    cap,num,first,i,j=row
    m={STACK+t:(t*37+21*j+7)&255 for t in range(-384,128)}
    for p,n in blocks(row):m.update({p+a:(a*53+17*i+9)&255 for a in range(-4,n+4)})
    put(m,A+0x94,T);put(m,A+0x98,S)
    m[A+37]=cap;m[A+44]=num&255;m[A+45]=first;m[A+46]=(first+num)%cap;m[A+49]=9;m[S+76]=i%4
    put(m,A+30,(0x20 if i&1 else 0)|(2 if i&4 else 0),2);put(m,A+40,0x87654321)
    for k,v in enumerate((12.3,-3.14,50.5)):put(m,A+16+4*k,bits(v))
    put(m,G,0x00801012);put(m,M+24,0x12000100);put(m,M+28,0x40002201)
    assert X==Z+16
    for k in range(4):
        put(m,Z+4*k,bits([0.125,-1,0.0,0.688][k]))
        put(m,X+4*k,bits([0.512,0,1,-0.751][k]))
        put(m,SOURCE_TABLE+4*k,[9,0,15,3][k])
    for k in range(cap):
        p=T+28*k
        for a,v in enumerate((k*11.2-41.85+i,-9.25+k*3.8,1.75-k*15.04,-0.33,(-1)**i*(k+.1)*.774)):
            put(m,p+4*a,bits(v))
        put(m,p+20,(255-(k*89+i*7))&65535,2)
        put(m,p+24,bits((k*4871.5+i*2419.125)%16384.))
    return m
def globals_after(m,i):
    if i&2:put(m,G,0x41);put(m,M+24,0x08340088);put(m,M+28,0xa0000200)
def model(x,mode=-1):
    m=fixture(x);cap,count,first,i,j=x
    o=D;events=[];v=V;cam=half(view(i))&0xffffffff
    def emit(t,args):
        nonlocal o
        events.append((t,(o,*args)))
        put(m,o,t);put(m,o+4,0x12345678);o+=8
    if mode>=0:
        emit(SETUP,(A+52,0,0,0,cam,A+84,2,0x87654321 if i&1 else 0))
        if mode==1:m[A+49]=0
        elif mode==2:m[A+49]=19;events.append((RETIRE,(A,)))
        else:events.append((ENTRY,(A,o,cam)))
    if mode<1 and count>=2 :
        events.append((ALLOC,(A+132,cam,cap*32+160,'cursor',0)))
        if j==1:return tuple(data(m,p-4,n+8)for p,n in blocks(x)),events,o
        k=read(m,SOURCE_TABLE+4*m[S+76])
        emit(TEXTURE,(TEX+12*k,0,0,0,0,k,0,0,'sync',3,1))
        emit(MODE,(78,'sync',2));globals_after(m,i)
        emit(COMBINE,(0x200005,0x1f0600))
        emit(GEOM,(read(m,G)|0x82ca0,read(m,M+24)|read(m,M+28),'sync',3))
        prior=None
        ax=getf(m,X+4*cam);az=getf(m,Z+4*cam)
        for n in range(-int(bool(i&4)),count):
            p=T+28*((first+count-1-max(0,n))%cap)
            pos=A+16 if n<0 else p
            a,b,c=[getf(m,pos+k) for k in (0,4,8)]
            phase=getf(m,p+24);width=getf(m,p+16)
            for sign in (1,-1):
                for k,u in enumerate([F(a+sign*F(ax*width)),b,F(c-sign*F(az*width)),0,0 if sign>0 else 2047,phase]):
                    put(m,v+2*k,int(u)&65535,2)
                put(m,v+12,0xffffff00|m[p+21])
                v+=16
            if prior is not None:
                for word in (0x01004008,v-64,0x05000204,0,0x05020604,0):
                    put(m,o,word);o+=4
                if prior<phase:
                    events.append((COPY,(v,v-32,32)))
                    for k in range(32):m[v+k]=m[v-32+k]
                    for k in (10,26):put(m,v-32+k,(int(phase)-16384)&65535,2)
                    v+=32
            prior=phase
        assert v<=V+32*cap+160
    return tuple(data(m,p-4,n+8)for p,n in blocks(x)),events,o
class Probe(FactoryOracle):
    def __init__(self,ws,x,mode=-1):
        memory=fixture(x);link=dict(zip(range(COPY,COPY+44,4),struct.unpack('>11I',span(ELF,COPY,44))));self.x=x;self.mode=mode
        if mode>=0:
            if mode>0:memory[A+49]=0 if mode==1 else 19
            memory.update({TABLE+i:b for i,b in enumerate(TAB)})
            link.update(zip(range(ENTRY,ENTRY+4*len(ws),4),ws))
        args=(A,D,view(x[3])) if mode<0 else (D,A,view(x[3]))
        super().__init__(ws if mode<0 else P,memory,Case(phase=(x[3]&1)*8),entry=ENTRY if mode<0 else PARENT,arguments=args,connected=link)
        self.rr=self.r[:];self.ff=self.f[:];self.fcsr=0x04
    def execute(self,w):
        if w>>21==(17<<5|16) and w&63==13:
            self.f[w>>6&31]=math.trunc(floating(self.f[w>>11&31]))&0xffffffff
        else:super().execute(w)
    def record_call(self,t):
        n={SETUP:9,ENTRY:3,ALLOC:5,COPY:3,TEXTURE:11,COMBINE:3,MODE:3,GEOM:4,RETIRE:1}
        a=[v&0xffffffff for v in self.arguments(n[t])];self.actual=tuple(a)
        if t==ALLOC:
            assert a[3]==self.r[29]+188
            a[3]='cursor'
        if t==TEXTURE:
            assert a[9]==self.r[29]+179
            a.append(self.memory[a[9]]);a[9]='sync'
        if t in (MODE,GEOM):
            assert a[-1]==self.r[29]+179
            a[-1:]=['sync',self.memory[a[-1]]]
        self.calls.append((t,tuple(a)))
    def hook(self,t):
        a=self.actual;m=self.memory;value=0xbaaaf00d
        if t==ALLOC:put(m,a[3],0 if self.x[-1]==1 else V)
        elif t!=RETIRE:
            if t==MODE:globals_after(m,self.x[3])
            if t==TEXTURE:m[a[9]]+=1
            if t in (MODE,GEOM):m[a[-1]]+=1
            put(m,a[0],t);put(m,a[0]+4,0x12345678);value=a[0]+8
        for i in range(4):put(m,self.r[29]+4*i,0xb5000000+i)
        for i in (1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=value
def visible(q,x):
    assert q.rr[16:24]==q.r[16:24] and q.rr[28:]==q.r[28:] and q.ff[20:]==q.f[20:]
    return tuple(data(q.memory,p-4,n+8) for p,n in blocks(x))
def states(q):
    return q.r,q.f,q.hi,q.lo,q.memory,q.trace,q.calls,q.fcsr,q.condition,q.current_pc,q.delay_of,q.all_accesses
def check(streams,x,mode,cut=None):
    ref=None
    if cut is None:want,events,o=model(x,mode)
    for idx,ws in enumerate(streams):
        if idx==1 and cut is not None:continue
        q=Probe(ws,x,mode);q.cut=cut
        try:q.run()
        except AccessBoundary:assert cut is not None and q.all_accesses==cut
        else:
            assert cut is None
            result=visible(q,x)
            assert q.calls==events and q.r[2]==o,(x,mode,idx,hex(q.r[2]),hex(o),q.calls,events)
            assert result==want,(x,mode,idx,[(j,k,a,b)for j,(u,v)in enumerate(zip(result,want)) for k,(a,b) in enumerate(zip(u,v)) if a!=b][:12])
        if ref is None:ref=q
        elif idx==2:assert states(ref)==states(q),(x,mode,cut)
        else:
            assert (ref.memory,ref.calls)==(q.memory,q.calls),(x,mode,cut)
            assert Counter(v for v in ref.trace if v[0]=='W')==Counter(v for v in q.trace if v[0]=='W')
            assert [v for v in ref.trace if v[0]=='W' and not STACK-384<=v[1]<STACK+128]==[v for v in q.trace if v[0]=='W' and not STACK-384<=v[1]<STACK+128]
    return ref
def main():
    dest=O/'guest-v17.json';assert not dest.exists()
    assert json.loads((O/'proof-v8.json').read_bytes())['passed']
    original=struct.unpack('>407I',(O/'original-target.bin').read_bytes())
    streams=[original,motion_words(*payload(RAW,FN)),bound_blob(*payload(O/'selected-v31-generated.o',FN),SYMBOLS)]
    assert list(streams[2])==list(original)==normalize(streams[1])
    rows=list(cases())
    tests=[(x,m)for x in rows for m in (-1,0)]+[(x,m)for x in rows[::12]for m in (1,2)]
    check_dispatch(ELF)
    seen=set();parent=set();all_cuts=copy=fail=0
    for x,m in tests:
        ref=check(streams,x,m)
        copy+=sum(t==COPY for t,_ in ref.calls)
        fail+=int(any(t==ALLOC for t,_ in ref.calls) and x[-1]==1)
        if m<0:seen.update(ref.visits)
        else:parent.update(ref.visits)
    assert (copy,fail)==(392,144)
    for k,m in [(0,-1),(73,0),(72,-1),(98,0),(170,-1),(287,0),(96,1),(96,2)]:
        x=rows[k]
        for i in range(check(streams,x,m).all_accesses):
            check(streams,x,m,i);all_cuts+=2
    effects=[]
    for i,w in enumerate(original):
        if not ((162<=i<=333 or 352<=i<=363) and w>>26 in (0x28,0x29,0x2b)):continue
        wrong=list(original);wrong[i]=0
        for x in rows[72::3]+rows[74::3]:
            q=Probe(wrong,x)
            try:q.run()
            except AssertionError:effects.append(i);break
            if visible(q,x)!=model(x)[0]:effects.append(i);break
            # Word 290 advances the private cursor before the fourth vertex.
            # The next store can supersede it before a reload. Check the trace too.
            control=Probe(original,x);control.run()
            if q.trace!=control.trace:effects.append(i);break
        else:raise AssertionError(i)
    assert len(effects)==54,effects
    missing=sorted(set(range(407))-{(pc-ENTRY)//4 for pc in seen})
    assert missing==[107]
    result=dict(passed=True,unvisited_words=missing,streams=3,profiles=len(tests),executions=3*len(tests),direct_cases=len(rows),through_callback=len(rows),dispatcher_profiles=len(tests)-len(rows),controlled_failure_profiles=fail,real_memcpy_calls_per_stream=copy,helper_words_checked=339,modeled_helpers=5,retirements=24,instruction_count_visited=407-len(missing),parent_visit_keys=len(parent),interrupted_prefix_runs=all_cuts,mutations=effects,independent_visible_oracle=True,full_hardware_claim=False,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(result,flush=True)
if __name__=='__main__':main()
