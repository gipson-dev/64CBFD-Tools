"""Independent six-segment ribbon model, MIPS streams and real dispatcher."""
from tools.tests.game_actor_ribbon_151d014c_match_proof import *
from tools.tests.game_actor_ribbon_151d014c_match_symbolic import proof
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.tests.game_owner_float_payload_oracle import FactoryOracle,Case,data
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
import math
ENTRY,PARENT,TABLE=0x151d014c,0x15149490,0x8008a670
A,S,T,L,V,D,G,M=0x32000,0x32028,0x52000,0x62000,0x72000,0x82000,0x800d2c9c,0x800a4ac8
CAM=0x92000
ALLOC,XFORM,VIEW,COMB,TEX,MODE,COLOR,GEOM,LEN,SIN=(0x151d5d60,0x15143134,0x15144b34,0x15142b7c,0x15142e24,0x1513f4e4,0x15142c10,0x15142fbc,0x15143e64,0x15047d60)
ELF=(B/'conker/build/conker.us.elf').read_bytes()
def span(elf,va,n):
    j=elf_slot_offset(elf,va,n);return elf[j:j+n]
def code(p,n):return struct.unpack('>%dI'%n,span(ELF,p,n*4))
P=code(PARENT,20)
def mapping(p,n):return dict(zip(range(p,p+4*n,4),code(p,n)))
HELPERS={**mapping(SIN,104),**mapping(LEN,12)}
def rom(p,n):return dict(enumerate(span(ELF,p,n),p))
DATA={**rom(TABLE+16,4),**rom(0x800aaf5c,38),**rom(0x800ab050,28),**rom(0x80098d90,20),**rom(0x80085eb0,12)}
assert read(DATA,TABLE+16)==ENTRY
F=lambda x:floating(bits(x))
getf=lambda m,p:floating(int.from_bytes(data(m,p,4),'big'))
half=lambda x:((x&65535)^32768)-32768
view=lambda i:[0,1,2,3,0xabcd0000,0x1234ffff,0xffff8000,0x80007fff][i]
def sine(x):
    assert 0<=x<3.15
    if x==0:return 0.
    neg=False
    if x>=1.5:
        inv,hi,lo=struct.unpack('>fff',data(DATA,0x80085eb0,12))
        n=int(F(F(x*inv)+0.5));neg=n&1
        x=F(F(x-F(n*hi))-F(n*lo))
    a,b,c,d=struct.unpack('>ffff',data(DATA,0x80098d94,16))
    z=F(x*x)
    k=F(F(d*z)+c);k=F(F(k*z)+b);k=F(F(k*z)+a)
    return F(F(F(x*z)*k)+x)*(-1 if neg else 1)
def phases():
    x=0.
    for i in range(7):
        y=sine(x);assert abs(y-math.sin(x))<0.000001,(x,y)
        yield bits(x),bits(y)
        x=F(x+F(math.pi/6))
def cases():
    for k in range(16):
        for i in range(8):
            for outcome in ([0,1,2,3,4] if k<4 else [0]):
                yield k,i,outcome
def geom(k,i):
    if k<9:
        a=(0.,-75.5,8.25);b=([0,1,19.999,20,20.001,48,69.999,70,70.001][k],a[1],a[2])
        c=(0.,a[1],a[2]) if i==0 else (8,-35.3,4.75)
    else:
        a=(40.023-i*85.3,-3.875*k,89.25);b=(-15.7*i,7.25*k-82.25,43.25+12*k);c=(k*3,-29.625,i-12.3)
    return [tuple(map(F,t)) for t in (a,b,c)]
def blocks():return ((A,64),(T,480),(V,448),(D,200),(G,4),(M,32),(CAM,12))
def fixture(row,mode):
    k,i,outcome=row
    m={STACK+t:(t*37+21*i+7)&255 for t in range(-416,128)}
    for p,n in blocks():m.update({p+a:(a*53+17*i+9)&255 for a in range(-4,n+4)})
    m.update(DATA)
    m[A+18]=255 if mode>0 else 4;put(m,S,T);put(m,T,0 if outcome==1 else 0x80400000)
    m[S+4]=0xb5;m[T+59]=0xb6 if outcome==2 else 0xb5
    put(m,T+0x1d4,0 if outcome==3 else L)
    put(m,S+8,bits([0,1,-0.75,1.25,3.5,-1,0.01,0.5][i]))
    m[S+12]=(i*91+k*17)&255;m[S+13]=i&1
    put(m,G,0x00801012);put(m,M+24,0x12000100);put(m,M+28,0x40002201)
    for j,v in enumerate(geom(k,i)[2]):put(m,CAM+4*j,bits(v))
    return m
def update(m,t,i):
    if i&2:
        if t==ALLOC:put(m,T+0x1d4,L+512);m[S+13]^=1
        if t==MODE:m[S+12]^=0xff
        if t==COLOR:put(m,G,0x41);put(m,M+24,0x08340088);put(m,M+28,0xa0000200)
def exposed(m):return tuple(data(m,p-4,n+8)for p,n in blocks())
def norm2(t):
    x,y,z=t
    return F(F(F(x*x)+F(y*y))+F(z*z))
def model(x,mode=-1):
    m=fixture(x,mode);k,i,outcome=x
    o=D;events=[];v=V;cam=half(view(i))&0xffffffff
    def emit(t,args):
        nonlocal o
        events.append((t,(o,*args)));update(m,t,i)
        put(m,o,t);put(m,o+4,0x12345678);o+=8
    if mode>0:return exposed(m),events,o
    if mode==0:events.append((ENTRY,(D,A,cam)))
    if outcome in (1,2):put(m,A+14,65535,2)
    if outcome in (1,2,3):return exposed(m),events,o
    events.append((ALLOC,(A+20,cam,448,'cursor',0)))
    update(m,ALLOC,i)
    if outcome==4:return exposed(m),events,o
    side=m[S+13];mat=read(m,T+0x1d4)
    events.extend([(XFORM,(0x800aaf5c+12*side,'start',mat+128)),(XFORM,(0x800aaf74,'end',mat+64*m[0x800aaf80+side])),(VIEW,(cam,))])
    emit(COMB,(0x200005,0x60600))
    emit(TEX,(0x80091154,0,0,0,0,127,0,0,'sync',3,1))
    emit(MODE,(59,'sync',2))
    emit(COLOR,(255,255,255,m[S+12],'sync',3))
    emit(GEOM,(read(m,G)|0x82ca0,read(m,M+24)|read(m,M+28),'sync',4))
    a,b,c=geom(k,i);delta=[F(y-x)for x,y in zip(a,b)]
    events.append((LEN,('delta',*map(bits,delta))))
    length=F(math.sqrt(norm2(delta)))
    amp=0 if length<20 else F(F(F(length-20)*F(.02))*F(.6))if length<70 else F(.6)
    mid=[F(F(x+F(t*.5))-y)for x,t,y in zip(a,delta,c)]
    cross=[F(F(delta[(j+1)%3]*mid[(j+2)%3])-F(delta[(j+2)%3]*mid[(j+1)%3]))for j in range(3)]
    n=F(math.sqrt(norm2(cross)));width=F(F(35*getf(m,S+8))/n)if n else 0
    edge=[F(q*width)for q in cross]
    step=[F(t*F(1/6))for t in delta]
    points=[];pos=a;texture=0.
    for phase,value in phases():
        scale=F(1-F(floating(value)*amp))
        points.append((phase,texture,[[int(F(p+sign*F(w*scale)))for p,w in zip(pos,edge)]for sign in (1,-1)]))
        pos=[F(u+t)for u,t in zip(pos,step)];texture=F(texture+F(2048/6))
    for j in range(6):
        for h in (j,j+1):
            phase,texture,pair=points[h];events.append((SIN,(phase,)))
            for side in ((0,1) if h==j else (1,0)):
                for offset,u in zip((0,2,4,8,10),(*pair[side],1984*side,int(texture))):
                    put(m,v+offset,u&65535,2)
                put(m,v+12,0xffffffff);v+=16
        for w in (0x01004008,v-64,0x05000204,0,0x05000406,0):
            put(m,o,w);o+=4
    return exposed(m),events,o
class Probe(FactoryOracle):
    def __init__(self,ws,x,mode=-1):
        memory=fixture(x,mode);link=dict(HELPERS);self.x=x;self.mode=mode;self.count=0
        if mode>=0:link.update(zip(range(ENTRY,ENTRY+4*len(ws),4),ws))
        args=(D,A,view(x[1]))
        super().__init__(ws if mode<0 else P,memory,Case(phase=(x[1]&1)*8),entry=ENTRY if mode<0 else PARENT,arguments=args,connected=link)
        self.rr=self.r[:];self.ff=self.f[:];self.fcsr=0x04
    def execute(self,w):
        if w>>21==(17<<5|16) and w&63 in (4,7,13,50,60,62):
            fn=w&63;r=w>>6&31;y=floating(self.f[w>>11&31]);z=floating(self.f[w>>16&31])
            if fn==4:self.f[r]=bits(math.sqrt(y))
            elif fn==7:self.f[r]=bits(-y)
            elif fn==13:self.f[r]=math.trunc(y)&0xffffffff
            else:self.condition={50:y==z,60:y<z,62:y<=z}[fn]
        else:super().execute(w)
    def record_call(self,t):
        n={ENTRY:3,ALLOC:5,XFORM:3,VIEW:1,COMB:3,TEX:11,MODE:3,COLOR:6,GEOM:4,LEN:1,SIN:0}
        a=[v&0xffffffff for v in self.arguments(n[t])] if t!=SIN else [self.f[12]]
        self.actual=tuple(a);sp=self.r[29]
        if t==ALLOC:
            assert a[3]==sp+320
            a[3]='cursor'
        if t==XFORM:
            assert a[1]==sp+(268,256)[self.count]
            a[1]=('start','end')[self.count];self.count+=1
        if t==LEN:
            assert a[0]==sp+244
            a=['delta',*(read(self.memory,a[0]+j)for j in (0,4,8))]
        if t==TEX:
            assert a[9]==sp+315
            a.append(self.memory[a[9]]);a[9]='sync'
        if t in (MODE,COLOR,GEOM):
            assert a[-1]==sp+315
            a[-1:]=['sync',self.memory[a[-1]]]
        self.calls.append((t,tuple(a)))
    def hook(self,t):
        a=self.actual;m=self.memory;value=0xbaaaf00d;k,i,outcome=self.x
        update(m,t,i)
        if t==ALLOC:put(m,a[3],0 if outcome==4 else V)
        elif t==VIEW:value=CAM
        elif t==XFORM:
            for j,v in enumerate(geom(k,i)[self.count-1]):put(m,a[1]+4*j,bits(v))
        else:
            assert t in (COMB,TEX,MODE,COLOR,GEOM)
            if t==TEX:m[a[9]]+=1
            if t in (MODE,COLOR,GEOM):m[a[-1]]+=1
            put(m,a[0],t);put(m,a[0]+4,0x12345678);value=a[0]+8
        for j in range(4):put(m,self.r[29]+4*j,0xb5000000+j)
        for j in (1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j
        self.f[:20]=[0xa5000000+j for j in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=value
def visible(q,x):
    assert q.rr[16:24]==q.r[16:24] and q.rr[28:]==q.r[28:] and q.ff[20:]==q.f[20:]
    return exposed(q.memory)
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
            assert ref.calls==q.calls
            assert [v for v in ref.trace if v[0]=='W' and not STACK-384<=v[1]<STACK+128]==[v for v in q.trace if v[0]=='W' and not STACK-384<=v[1]<STACK+128]
    return ref

def main():
    dest=O/'guest-v17.json';assert not dest.exists()
    assert json.loads((O/'proof-v8.json').read_bytes())['passed']
    original=struct.unpack('>489I',(O/'original-target.bin').read_bytes())
    raw=ribbon_words(*payload(RAW,FN))
    ws=[original,raw,bound_blob(*payload(O/'selected-v31-generated.o',FN),SYMBOLS)]
    assert list(ws[2])==list(original)==normalize(raw)
    a,b,total=proof(raw,original)
    assert total==1754 and len(a)==len(b)==487
    # Check actual value identities after scheduling and operand assignment.
    for i,j in enumerate(ribbon_order()):
        if i in (35,228):continue
        if i in (183,206):assert original[i]==raw[j]==0
        elif i==462:assert original[i]==0x4600b506 and raw[j]==0x4600b306
        else:assert a[j]==b[i],(i,j)
    rows=list(cases());seen=set();parent=set();render=0;tests=0;failed=0
    for mode in (-1,0,1):
        for x in rows if mode<=0 else rows[::8]:
            q=check(ws,x,mode)
            (seen if mode<0 else parent).update(q.visits)
            render+=int(q.r[2]==D+184)
            failed+=int(mode<=0 and x[2]==4)
            tests+=1
    missing=sorted(set(range(489))-{(p-ENTRY)//4 for p in seen})
    assert missing==[35,228] and render==256 and failed==64
    assert set(range(PARENT,PARENT+80,4))<=parent
    cuts=0
    for x,mode in [((0,1,1),-1),((1,3,2),0),((1,7,3),-1),((2,3,4),0),((4,0,0),-1),((10,3,0),0),((0,1,0),1)]:
        for i in range(check(ws,x,mode).all_accesses):
            check(ws,x,mode,i);cuts+=2
    effects=[]
    for i,w in enumerate(original):
        if i in (249,253,257) or w>>26 not in (40,41,43) or w>>21&31==29:continue
        wrong=list(original);wrong[i]=0
        x=(10,3,0) if i!=34 else (0,0,1)
        q=Probe(wrong,x);q.run()
        assert visible(q,x)!=model(x)[0],i
        effects.append(i)
    assert len(effects)==43
    result=dict(passed=True,unvisited_words=missing,streams=3,profiles=tests,executions=3*tests,direct_cases=len(rows),through_callback=len(rows),dispatcher_profiles=tests-len(rows),controlled_failure_profiles=failed,real_sine_calls_per_stream=12*render,real_length_calls_per_stream=render,helper_words_checked=611,modeled_helpers=8,instruction_count_visited=489-len(missing),interrupted_prefix_runs=cuts,mutations=effects,independent_visible_oracle=True,symbolic_paths=10,symbolic_effects=total,full_hardware_claim=False,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(result,flush=True)
if __name__=='__main__':main()
