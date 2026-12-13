"""Private behavioral screen, connecting the actual origin setter; no match claim."""
from tools.experiments.game_path_coordinate_transform_15022ba4_match import *
from dataclasses import dataclass,replace
import itertools,math
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_animation_timeline_oracle import bits,floating,signed
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_view_render_pass_oracle import STACK
ENTRY=0x15022BA4;SET=0x15022190;ACT=0x15083E90;LINK=0x151149AC;COS=0x15047C00;SIN=0x15047D60
GATES=0x150000;COUNTS=0x152000;PREF=0x154000;DESCS=0x160000;POINTS=0x180000;EVENTS=0x190000;HEADERS=0x1A0000;ACTOR=0x1B0000;LINKED=0x1C0000
REGIONS=((0x800C3500,4096),(0x80096A18,4),(GATES,128),(COUNTS,128),(PREF,128),(DESCS,512),(POINTS,4096),(EVENTS,4096),(HEADERS,4096),(ACTOR,812),(LINKED,256))
U=lambda x:x&0xFFFFFFFF
F=lambda x:bits(float(x))
S16=lambda x:((x&65535)^32768)-32768
def add(a,b):return bits(floating(a)+floating(b))
def sub(a,b):return bits(floating(a)-floating(b))
def mul(a,b):return bits(floating(a)*floating(b))
def neg(a):return a^0x80000000
def cvt(a):
    x=floating(a)
    return U(math.trunc(x))if math.isfinite(x)and -2147483648<=x<2147483648 else 0x80000000
@dataclass(frozen=True)
class Case:
    seed:int=0
    phase:int=0
    group:int=0
    count:int=3
    selected:int=1
    kind:int=6
    mode:int=0
    reference:int=255
    origin:int=1
    lookup:int=1
    gate:int=1
    points:int=3
    angle:int=1
    preferred:int=0
    pattern:int=0
    mutation:int=0
    alias:int=0
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+0xA5)&255 for i in range(-512,512)}
    for p,n in REGIONS:m.update({p+i:(i*29+c.seed*11+0x5A)&255 for i in range(n)})
    for g in range(2):
        m[0x800C363A+g]=c.count
        for cell,p in((0x800C35C8,GATES),(0x800C35D0,COUNTS),(0x800C35D8,PREF),(0x800C35F0,DESCS)):put(m,cell+4*g,p+g*(256 if p==DESCS else 64))
        for j in range(30):
            put(m,GATES+64*g+2*j,c.points if c.gate and j==c.selected else (1 if c.gate and j<c.selected else 0),2)
            put(m,COUNTS+64*g+2*j,3,2);put(m,PREF+64*g+2*j,c.preferred,2)
            d=DESCS+256*g+8*j;put(m,d,c.kind if j==c.selected else 1,2);m[d+2]=c.mode;m[d+3]=c.reference&255
            for table,base in((0x800C3868,POINTS),(0x800C3778,EVENTS),(0x800C3688,HEADERS)):
                slot=0 if c.alias==1 and base==POINTS or c.alias==2 and base==EVENTS else j
                put(m,table+120*g+4*j,base+2048*g+64*slot)
            for k in range(8):
                p=POINTS+2048*g+64*j+8*k
                for off,v in((0,j*3+k*7-31),(2,k*11-j*5),(4,j*9-k*2+17)):put(m,p+off,v,2)
                e=EVENTS+2048*g+64*j+8*k;put(m,e,F((j-k)*.25+(.0,-.0,90.,-45.5)[c.pattern%4]));m[e+5]=7 if k==c.angle else(255 if k&1 else 1)
            m[HEADERS+2048*g+64*j+32]=c.preferred&255
    m[0x800C3663]=c.origin
    for off,v in((0,-31),(2,75),(4,91)):put(m,0x800C358C+off,v,2)
    put(m,0x800C3594,F((90.,-45.5,180.,-0.)[c.pattern%4]));put(m,0x80096A18,0x3C8EFA35)
    for off,v in((20,-12.5),(24,17.75),(28,-8.25)):put(m,ACTOR+off,F(v))
    for off,v in((16,-32768),(18,32767),(20,-7)):put(m,LINKED+off,v,2)
    return m
def public(m):return{p:v for p,v in m.items()if not STACK-512<=p<STACK+512}
def effect(m,c,t):
    if c.mutation==1 and t in(ACT,LINK):m[0x800C363A+c.group]=0
    if c.mutation==2 and t in(ACT,LINK,COS,SIN):
        for j in range(30):put(m,0x800C3868+120*c.group+4*j,POINTS+2048*c.group+64*((j+1)%30))
    if c.mutation==3 and t==COS:
        put(m,0x800C3594,F(-73.5));put(m,0x800C35A4,F(19.25))
        p=read(m,0x800C3868+120*c.group+4*c.selected)
        for off,v in((0,311),(2,-227),(4,641)):put(m,p+off,v,2)
    if c.mutation==4 and t==SIN:
        for off,v in((0,-126),(2,819),(4,428)):put(m,0x800C358C+off,v,2)
    if c.mutation==5 and t==SIN:m[0x800C363A+c.group]=0
    if c.mutation==6 and t in(ACT,LINK):
        for j in range(30):put(m,GATES+64*c.group+2*j,j%4,2)
def math_answer(c,t,a):
    # Opaque typed provider outputs deliberately differ from host trig.
    return F((.75,-.625,1.,-0.)[c.pattern%4]if t==COS else(-.5,.875,0.,-0.)[c.pattern%4])
def reference(initial,c):
    m=dict(initial);writes=[];calls=[];g=c.group
    def store(p,v,n=4):put(m,p,v,n);writes.append(('W',p,n,v&((1<<(8*n))-1)))
    def count(cell,j):return read(m,read(m,cell+4*g)+2*j,2)
    def key(j,k=0):return read(m,0x800C3868+120*g+4*j)+8*k
    def call(t,a):
        calls.append((t,tuple(map(U,a))))
        if t==SET:
            store(0x800C3594,a[3]);store(0x800C358C,a[0],2);store(0x800C358E,a[1],2);store(0x800C3590,a[2],2);store(0x800C3663,1,1);return 0
        effect(m,c,t)
        return math_answer(c,t,a)if t in(COS,SIN)else(ACTOR if t==ACT else LINKED)if c.lookup else 0
    initialCount=m[0x800C363A+g];gate=read(m,0x800C35C8+4*g)
    for j in range(initialCount):
        if not read(m,gate+2*j,2):continue
        d=read(m,0x800C35F0+4*g)+8*j;kind=read(m,d,2)
        if kind not in(6,7):continue
        if kind==6:
            if not m[0x800C3663]:
                p=key(j);call(SET,tuple(S16(read(m,p+off,2))for off in(0,2,4))+(0,));d=read(m,0x800C35F0+4*g)+8*j
            mode=m[d+2]
            if mode not in(0,1):return m,calls,writes
            answer=call(ACT if mode==0 else LINK,(m[d+3],))
            if not answer:return m,calls,writes
            xyz=[read(m,answer+off)for off in(20,24,28)]if mode==0 else[F(S16(read(m,answer+off,2)))for off in(16,18,20)]
            p=key(j);delta=[sub(v,F(S16(read(m,p+off,2))))for v,off in zip(xyz,(0,2,4))]
            channel=0
            while channel<m[0x800C363A+g]:
                k=0
                while k<count(0x800C35C8,channel):
                    for off,value in zip((0,2,4),delta):p=key(channel,k);store(p+off,cvt(add(F(S16(read(m,p+off,2))),value)),2)
                    k+=1
                channel+=1
            return m,calls,writes
        initialAngle=0;n=count(0x800C35D0,j);events=read(m,0x800C3778+120*g+4*j)
        for k in range(n):
            if m[events+8*k+5]==7:initialAngle=read(m,events+8*k);break
        if not m[0x800C3663]:
            p=key(j);call(SET,tuple(S16(read(m,p+off,2))for off in(0,2,4))+(initialAngle,))
        delta=sub(read(m,0x800C3594),initialAngle);store(0x800C35A4,delta)
        p=key(j);base=[F(S16(read(m,p+off,2)))for off in(0,2,4)];radians=mul(delta,read(m,0x80096A18));cosine=call(COS,(radians,));sine=call(SIN,(radians,));dy=sub(F(S16(read(m,0x800C358E,2))),base[1]);channel=0
        while channel<m[0x800C363A+g]:
            k=0
            while k<count(0x800C35C8,channel):
                originX=F(S16(read(m,0x800C358C,2)));p=key(channel,k);dx=sub(F(S16(read(m,p,2))),base[0]);dz=sub(F(S16(read(m,p+4,2))),base[2]);rx=add(mul(dx,cosine),mul(dz,sine));rz=add(mul(neg(dx),sine),mul(dz,cosine));store(p,cvt(add(originX,rx)),2)
                p=key(channel,k);store(p+2,cvt(add(F(S16(read(m,p+2,2))),dy)),2);originZ=F(S16(read(m,0x800C3590,2)));p=key(channel,k);store(p+4,cvt(add(originZ,rz)),2);k+=1
            skip=count(0x800C35D8,channel)and m[read(m,0x800C3688+120*g+4*channel)+32]==7
            if not skip:
                n=count(0x800C35D0,channel);k=0
                while k<n:
                    p=read(m,0x800C3778+120*g+4*channel)+8*k
                    if m[p+5]==7:store(p,add(read(m,p),delta));n=count(0x800C35D0,channel)
                    k+=1
            channel+=1
        return m,calls,writes
    return m,calls,writes
class Oracle(FactoryOracle):
    def __init__(self,words,c):
        setter=struct.unpack('>22I',(O/'original-origin-setter.bin').read_bytes());connected=dict(zip(range(SET,SET+88,4),setter));super().__init__(words,fixture(c),c,entry=ENTRY,s={},arguments=(c.group,),connected=connected);self.before=self.r[:];self.before_f=self.f[:];self.fcsr=self.initial_fcsr=0
    def execute(self,w):
        if w>>26==17 and w>>21&31==16 and w&63==7:
            self.f[w>>6&31]=self.f[w>>11&31]^0x80000000
            return
        super().execute(w)
    def record_call(self,t):
        assert t in(SET,ACT,LINK,COS,SIN),hex(t)
        a=(self.f[12],)if t in(COS,SIN)else tuple(map(U,self.arguments(4 if t==SET else 1)))
        self.calls.append((t,a));self.events.append(('CALL',t,a))
    def hook(self,t):
        assert t!=SET
        effect(self.memory,self.case,t);answer=math_answer(self.case,t,self.calls[-1][1])if t in(COS,SIN)else(ACTOR if t==ACT else LINKED)if self.case.lookup else 0
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+i for i in range(20)];self.r[2]=answer;self.f[0]=answer
def cases():
    rows=[Case(count=n,selected=j,kind=kind,origin=origin,mode=mode,lookup=lookup)for n,j,kind,origin,mode,lookup in itertools.product((0,1,3,30),(0,1,29),(0,6,7,65535),(0,1),(0,1,2),(0,1))if(n+j+kind+origin+mode+lookup)%19==0]
    rows +=[Case(count=3,kind=kind,mode=mode,origin=origin,mutation=mutation,pattern=pattern,preferred=pref,angle=angle,alias=alias)for kind,mode,origin,mutation,pattern,pref,angle,alias in itertools.product((6,7),(0,1),(0,1),range(7),range(4),(0,7,255),(-1,0,2),(0,1,2))if(kind+mode+origin+mutation+pattern+pref+angle+alias)%43==0]
    rows +=[Case(kind=kind,mode=mode,origin=origin,reference=ref,preferred=pref,points=points,gate=gate)for kind,mode,origin,ref,pref,points,gate in itertools.product((6,7),(0,1,2),(0,1),(0,128,255),(0,7,128),(0,1,3),(0,1))if(kind+mode+origin+ref+pref+points+gate)%31==0]
    return [replace(c,seed=j,phase=8 if j&1 else 0,group=j%2)for j,c in enumerate(rows)]

ROOT_LABEL='candidate-final-v23'
def roots():
    truth=struct.unpack('>432I',(O/'original-target.bin').read_bytes())
    raw=tuple(bound_blob(*payload(O/(ROOT_LABEL+'-owner.o'),FN),dict(SYMBOLS,**{'.rodata':0x800969E0})))
    return truth,raw
def main():
    dest=O/'model-v23.json';assert not dest.exists()
    truth,raw=roots();visited=set();rows=[Case(**c)for c in json.loads((O/'cases-v23.json').read_bytes())]
    for j,c in enumerate(rows):
        want,calls,writes=reference(fixture(c),c)
        for label,words in(('retail',truth),('raw',raw)):
            m=Oracle(words,c);m.run();a,b=public(m.memory),public(want)
            assert a==b,(j,c,label,'public',[(hex(p),a.get(p),b.get(p))for p in a.keys()|b.keys()if a.get(p)!=b.get(p)][:8]);assert m.calls==calls,(j,c,label,'calls',m.calls,calls)
            assert[e for e in m.trace if e[0]=='W'and not STACK-512<=e[1]<STACK+512]==writes,(j,c,label,'write order')
            assert all(m.r[i]==m.before[i]for i in(*range(16,24),28,29,30,31))and m.f[20:]==m.before_f[20:],(j,c,label,'ABI')
            if label=='retail':visited.update(m.visits)
        if j%100==0:print('CASES',j,flush=True)
    assert len(rows)==272 and sum(ENTRY<=p<ENTRY+1728 for p in visited)==432
    for n in range(256):
        c=Case(seed=n,count=n,selected=0,kind=6,mode=0,lookup=0,reference=255,group=n%2,phase=8 if n&1 else 0);want,calls,writes=reference(fixture(c),c)
        for words in(truth,raw):
            m=Oracle(words,c);m.run();assert public(m.memory)==public(want)and m.calls==calls and[e for e in m.trace if e[0]=='W'and not STACK-512<=e[1]<STACK+512]==writes
    width=dict(passed=True,all256_unsigned_group_count_bytes=True,runs=512,high_counts_use_first_active_null_lookup_without_out_of_row_access=True,native_defined_path_suitable=True,source_installed=False,new_matching_credit=0)
    (O/'width-v26.json').write_text(json.dumps(width,indent=2)+'\n')
    row=dict(passed=True,cases=len(rows),runs=2*len(rows),raw_words=418,retail_words=432,frame=184,wire_bytes=sum(n for _,n in REGIONS),connected_actual22_word_origin_setter=True,all_public_bytes_calls_float_arguments_ordered_writes_saved_ABI_equal=True,opaque_typed_lookup_and_math_boundaries=True,group_count_boundaries_0_1_30=True,shared_point_and_angle_rows=True,provider_mutations=sorted({c.mutation for c in rows}),retail_words_visited=432,unvisited_retail_indices=[],all256_unsigned_count_byte_runs_fresh=512,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
