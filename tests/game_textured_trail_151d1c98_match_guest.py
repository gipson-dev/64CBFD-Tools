"""Exercise the original callback and both compiler stages with the linked dispatcher."""
from tools.tests.game_textured_trail_151d1c98_match_proof import *
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.tests.game_owner_float_payload_oracle import FactoryOracle,Case,data
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read

import math


from collections import Counter
A,S,T,L,V,D,G,M=0x32000,0x42000,0x52000,0x62000,0x72000,0x82000,0x800d2c9c,0x800a4ac8
ALLOC,TEXTURE,COMBINE,MODE,GEOM,COPY=[SYMBOLS[n]for n in PROVIDERS]
SETUP,RETIRE=0x151462c8,0x1516972c
ELF=(B/'conker/build/conker.us.elf').read_bytes()
P=struct.unpack('>52I',span(ELF,PARENT,208))
TAB=span(ELF,TABLE,76);assert int.from_bytes(TAB[72:76],'big')==ENTRY
F=lambda x:floating(bits(x))
getf=lambda m,p:floating(int.from_bytes(data(m,p,4),'big'))
half=lambda x:((x&65535)^32768)-32768
view=lambda i:[0,0xdead0001,0x7fff,0xabc08000,0x1234ffff,0x8000fffd,2,0x12345678][i]
def cases():
    for cap,num,first in [(2,-1,0),(2,0,0),(2,1,1),(3,2,1),(3,2,2),(4,2,3),(5,3,4),(8,7,0),(8,7,7),(9,7,2),(9,8,1),(9,8,5)]:
        for i in range(8):
            for j in range(3):yield cap,num,first,i,j
def blocks(x):return ((A,156),(T,40*x[0]),(S,40),(L+468,4),(V,32*x[0]+160),(D,16*x[0]+56),(G,4),(M,16))
def fixture(row):
    cap,num,first,i,j=row
    m={STACK+t:(t*37+21*j+7)&255 for t in range(-384,128)}
    for p,n in blocks(row):m.update({p+a:(a*53+17*i+9)&255 for a in range(-4,n+4)})
    put(m,A+0x94,T);put(m,A+0x98,S);put(m,S,L if j else 0)
    put(m,L+468,0x80000000 if j==2 else 0)
    m[A+37]=cap;m[A+44]=num&255;m[A+45]=first;m[A+46]=(first+num)%cap;m[A+49]=18;m[S+8]=[255,0,1,150,254,190,128,240][i]
    put(m,A+30,0x20 if i&1 else 0,2);put(m,A+40,0x87654321)
    put(m,G,0x00801012);put(m,M+8,0x12000100);put(m,M+12,0x40002201)
    for k in range(cap):
        for a,v in enumerate((k*11.2-41.85+i,-9.25+k*3.8,1.75-k*15.04,0,0,(-1)**i*(k+.1)*.774,1+k*1.1,-4.5+k*.82,.38-k*.3,-.78+i*.13)):
            put(m,T+40*k+4*a,bits(v))
        m[T+40*k+20]=(255-((k*17+i*7)%256))
        put(m,T+40*k+24,bits((k*1251.5+i*2419.125)%8192.))
        put(m,T+40*k+28,bits((k+7.54)*(-1 if i&4 else 1)))
    return m
def globals_after(m,i):
    if i&2:put(m,G,0x41);put(m,M+8,0x08340088);put(m,M+12,0xa0000200)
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
        emit(TEXTURE,(0x80091430,0,0,0,0,188,0,0,'sync',3,1));emit(COMBINE,(0x220005,0x1d0600))
        emit(MODE,(76,'sync',2));globals_after(m,i)
        emit(GEOM,(read(m,G)|0x82ca0,read(m,M+8)|read(m,M+12),'sync',3))
        prior=None
        for n in range(count):
            p=T+40*((first+count-1-n)%cap)
            a,b,c,_,_,_,phase,width,nx,nz=[getf(m,p+k)for k in range(0,40,4)]
            level=m[p+20]*m[S+8]>>8
            for sign in (1,-1):
                for k,u in enumerate([F(a+sign*F(nx*width)),b,F(c+sign*F(nz*width)),0,2047 if sign>0 else 0,phase]):
                    put(m,v+2*k,int(u)&65535,2)
                m[v+15]=level
                v+=16
            if n:
                for word in (0x01004008,v-64,0x06000204,0x00020604):
                    put(m,o,word);o+=4
                if prior<phase:
                    events.append((COPY,(v,v-32,32)))
                    for k in range(32):m[v+k]=m[v-32+k]
                    for k in (10,26):put(m,v-32+k,(int(phase)-8192)&65535,2)
                    v+=32
            prior=phase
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
            assert a[3]==self.r[29]+156
            a[3]='cursor'
        if t==TEXTURE:
            assert a[9]==self.r[29]+191
            a.append(self.memory[a[9]]);a[9]='sync'
        if t in (MODE,GEOM):
            assert a[-1]==self.r[29]+191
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
    original=struct.unpack('>361I',(O/'original-target.bin').read_bytes())
    streams=[original,trail_words(*payload(RAW,FN)),bound_blob(*payload(O/'selected-v31-generated.o',FN),SYMBOLS)]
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
    assert (copy,fail)==(260,144)
    for k,m in [(0,-1),(73,0),(72,-1),(98,0),(170,-1),(287,0),(96,1),(96,2)]:
        x=rows[k]
        for i in range(check(streams,x,m).all_accesses):
            check(streams,x,m,i);all_cuts+=2
    effects=[]
    for i,w in enumerate(original):
        if not (152<=i<=304 and w>>26 in (0x28,0x29,0x2b)):continue
        wrong=list(original);wrong[i]=0
        for x in rows[72::3]+rows[74::3]:
            q=Probe(wrong,x)
            try:q.run()
            except AssertionError:effects.append(i);break
            if visible(q,x)!=model(x)[0]:effects.append(i);break
        else:raise AssertionError(i)
    assert len(effects)==40,effects
    missing=sorted(set(range(361))-{(pc-ENTRY)//4 for pc in seen})
    assert not missing
    result=dict(passed=True,unvisited_words=missing,streams=3,profiles=len(tests),executions=3*len(tests),direct_cases=len(rows),through_callback=len(rows),dispatcher_profiles=len(tests)-len(rows),controlled_failure_profiles=fail,real_memcpy_calls_per_stream=copy,helper_words_checked=339,modeled_helpers=5,retirements=24,instruction_count_visited=361-len(missing),parent_visit_keys=len(parent),interrupted_prefix_runs=all_cuts,mutations=effects,independent_visible_oracle=True,full_hardware_claim=False,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(result,flush=True)
if __name__=='__main__':main()
