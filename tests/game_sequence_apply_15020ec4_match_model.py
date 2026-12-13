"""Independent byte-exact two-pass channel reference; providers are opaque ABI fixtures."""
from tools.experiments.game_sequence_apply_15020ec4_match import *
from dataclasses import dataclass,replace
import math,itertools
from collections import Counter
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_animation_timeline_oracle import bits,floating,signed
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_view_render_pass_oracle import STACK
ENTRY=0x15020EC4
SELECT,COMMAND,CAMERA_PREP,ACTOR_LOOKUP,LINK_LOOKUP,APPLY_ACTOR,POSITION=(0x15023264,0x1512D560,0x15128CB0,0x15083E90,0x151149AC,0x1502178C,0x1517D5FC)
COUNTS0,COUNTS1,DESCRIPTORS,VALUES,CAMERA,ACTOR,LINKED,MARK=(0x120000,0x121000,0x124000,0x130000,0x148000,0x14A000,0x14B000,0x14C000)
REGIONS=((0x800C3500,0x800),(0x800DBFF0,16),(0x800969E0,32),(COUNTS0,0x1000),(COUNTS1,0x1000),(DESCRIPTORS,0x1000),(VALUES,2*512*68),(CAMERA,0x9A0),(ACTOR,0x32C),(LINKED,0x100),(MARK,64))
SIGNATURES={SELECT:2,COMMAND:3,CAMERA_PREP:1,ACTOR_LOOKUP:1,LINK_LOOKUP:1,APPLY_ACTOR:3,POSITION:6}
ROOT_LABEL='candidate-v8-inline-both-cells'
def sx(v,n):return ((v&((1<<n)-1))^(1<<(n-1)))-(1<<(n-1))
F=lambda v:bits(float(v))
def add(a,b):return bits(floating(a)+floating(b))
def mul(a,b):return bits(floating(a)*floating(b))
def trunc(a):
    x=floating(a);assert math.isfinite(x) and -2147483648<=math.trunc(x)<=2147483647
    return math.trunc(x)
@dataclass(frozen=True)
class Case:
    seed:int=0
    group:int=0
    count:int=8
    kind:int=-1
    submode:int=0
    selected:int=0
    cached:int=0
    gate:int=1
    disabled:int=0
    camera_flags:int=0
    null_lookup:int=0
    pattern:int=0
    reference:int=1
    height:int=-257
    mutation:int=0
    phase:int=0
    special:int=0
def value_base(group):return VALUES+(group*512+128)*68
def descriptor_base(group):return DESCRIPTORS+group*256*8
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+0xA5)&255 for i in range(-1024,512)}
    for base,n in REGIONS:m.update({base+i:(i*29+c.seed*11+0x5A)&255 for i in range(n)})
    for g in range(2):
        put(m,0x800C35B0+4*g,0x87654321+g);put(m,0x800C35C8+4*g,COUNTS0+g*512);put(m,0x800C35D0+4*g,COUNTS1+g*512)
        put(m,0x800C35F0+4*g,descriptor_base(g));put(m,0x800C3958+4*g,value_base(g))
        m[0x800C35EA+g]=c.gate;m[0x800C363A+g]=c.count
        for j in range(256):
            put(m,COUNTS0+g*512+j*2,0 if c.pattern==7 and j%3==1 else 0x8001,2)
            put(m,COUNTS1+g*512+j*2,0 if c.pattern==8 and j%3==2 else 0xFFFF,2)
            p=descriptor_base(g)+8*j;kind=([1,3,2,4,5,0,65535,1][j%8]if c.kind<0 else c.kind)
            put(m,p,kind,2);m[p+2]=c.submode if kind==1 else (0,1,128,255)[(j+c.seed)%4];m[p+3]=c.reference&255;put(m,p+4,c.height,2)
        for j in range(-128,384):
            p=value_base(g)+68*j
            for off in (0,4,8,12,16,20,24,28,32,52,56,60,64):put(m,p+off,F((j*13+off-c.seed*3)*.25))
            palette=(-9999.0,-20.25,-20.0,-0.0,0.0,40.0,40.25,255.75,-1.75,1.0)
            for k,off in enumerate((52,60,64)):put(m,p+off,F(palette[(c.pattern+k)%len(palette)]))
            for k,off in enumerate((24,28,32)):put(m,p+off,F(-9999.0 if c.pattern in (0,1,2) and c.pattern==k else (k+1)*25.5))
            if kind==5:put(m,p+52,F((0.5,1.0,1.25,-9999.0)[c.pattern%4]))
    put(m,0x800DBFF0,CAMERA);put(m,CAMERA+0x2C,c.camera_flags)
    for off,x in ((0x14,100.25),(0x18,-32767.5),(0x1C,32766.75)):put(m,ACTOR+off,F(x))
    for off,x in ((0x10,-32768),(0x12,32767),(0x14,-257)):put(m,LINKED+off,x,2)
    m[LINKED+0x6F]=(0,0x7F,0x80,0xFF)[c.pattern%4]
    m[0x800C35F8]=c.cached;m[0x800C3671]=c.disabled
    for i,w in enumerate((0x3C23D70A,)*4+(0xC61C3C00,)+(0x3C23D70A,)*3):put(m,0x800969E0+4*i,w)
    if c.special:
        for g in range(2):
            for j in range(256):
                p=value_base(g)+68*j;d=descriptor_base(g)+8*j
                if c.kind in(2,3):m[d+2]=128
                if c.special==1:put(m,p+52,F(256.75))
                elif c.special in(2,3,4):
                    v=0x7FC12345 if c.special==2 else 0x7F800000 if c.special==3 else 0x80000000
                    for off in(52,60,64):put(m,p+off,v)
                    if c.special==4:
                        for off in(0,4,8,12,16,20,56):put(m,p+off,0x80000000)
                elif c.special==5:
                    for off,v in((0,32768.75),(4,-32769.75),(8,65535.875)):put(m,p+off,F(v))
    return m
def public(m):return {p:v for p,v in m.items()if not STACK-1024<=p<STACK+512}
def wire(m):return b''.join(bytes(m[p+i]for i in range(n))for p,n in REGIONS)
def effects(m,c,t,args,ordinal):
    if c.mutation==1 and ordinal==1:m[0x800C363A+c.group]=0
    if c.mutation==2 and ordinal==1:
        put(m,0x800C3958+4*c.group,value_base(1-c.group));put(m,0x800C35F0+4*c.group,descriptor_base(1-c.group))
    if c.mutation==3 and t==CAMERA_PREP:
        m[0x800C3671]=1;put(m,value_base(c.group)+56,F(17.25))
    if c.mutation==4 and t in(ACTOR_LOOKUP,LINK_LOOKUP):
        put(m,value_base(c.group)+56,F(-99.25));put(m,descriptor_base(c.group)+4,32767,2)
    put(m,MARK+(ordinal%16)*4,(t^sum(args)^ordinal)&0xFFFFFFFF)
def answer(c,t,args):
    if t==SELECT:return c.selected&0xFFFFFFFF
    if t==ACTOR_LOOKUP:return 0 if c.null_lookup or args[0]==0 else ACTOR
    if t==LINK_LOOKUP:return 0 if c.null_lookup or args[0]==0 else LINKED
    return 0x9ABCDEF0
def reference(initial,c):
    m=dict(initial);calls=[];observations=[]
    def call(t,*args):
        args=tuple(a&0xFFFFFFFF for a in args);calls.append((t,args));observations.append((t,bytes(m[0x800C3600+i]for i in range(56))if t==COMMAND and args[1]==7 else b''))
        effects(m,c,t,args,len(calls));return answer(c,t,args)
    if m[0x800C35EA+c.group]!=1:return m,calls,observations
    m[0x800C3638]=0
    if m[0x800C35F8]==255:m[0x800C35F8]=call(SELECT,c.group,read(m,0x800C35B0+4*c.group))&255
    limit=m[0x800C363A+c.group]
    for passno in range(2):
        j=0
        while j<limit:
            if not read(m,read(m,0x800C35D0+c.group*4)+2*j,2)or not read(m,read(m,0x800C35C8+c.group*4)+2*j,2):j+=1;continue
            d=read(m,0x800C35F0+4*c.group)+8*j;kind=read(m,d,2)
            if (kind==1)==(passno==0):j+=1;continue
            if kind==1:
                camera=read(m,0x800DBFF0)
                if j!=m[0x800C35F8]:j+=1;continue
                if not(read(m,camera+0x2C)&0x40000):
                    if not m[0x800C3671]:call(COMMAND,camera,5,c.group)
                    call(CAMERA_PREP,camera)
                p=read(m,0x800C3958+4*c.group)+68*j;params=[]
                for off in (52,60,64):
                    v=read(m,p+off)
                    if floating(v)==-9999.0:v=0
                    else:
                        if floating(v)<-20.0:v=F(-20)
                        elif floating(v)>40.0:v=F(40)
                        put(m,p+off,v);p=read(m,0x800C3958+4*c.group)+68*j;v=read(m,p+off)
                    params.append(v)
                put(m,0x800C3608,params[0]);put(m,0x800C3604,c.group)
                for off in (0,4,8):put(m,0x800C3614+off,read(m,p+off))
                d=read(m,0x800C35F0+4*c.group)+8*j;mode=m[d+2];target=1
                if mode==1:
                    q=read(m,0x800C3958+4*c.group)+68*sx(m[d+3],8);x=read(m,q);y=add(read(m,q+4),F(sx(read(m,d+4,2),16)));z=read(m,q+8)
                elif mode in(2,3):
                    target=call(ACTOR_LOOKUP if mode==2 else LINK_LOOKUP,m[d+3]);p=read(m,0x800C3958+4*c.group)+68*j;d=read(m,0x800C35F0+4*c.group)+8*j
                    if target:
                        if mode==2:x=read(m,target+20);y=add(read(m,target+24),F(sx(read(m,d+4,2),16)));z=read(m,target+28)
                        else:x=F(sx(read(m,target+16,2),16));y=F(sx(read(m,target+18,2),16)+sx(read(m,d+4,2),16));z=F(sx(read(m,target+20,2),16))
                if mode in(1,2,3)and target:
                    put(m,0x800C3600,0);put(m,0x800C3620,x);put(m,0x800C3624,add(read(m,p+56),y));put(m,0x800C3628,z)
                    put(m,0x800C3630,params[1]);put(m,0x800C3634,params[2]);put(m,0x800C362C,read(m,p+20)^0x80000000)
                elif mode==0:
                    put(m,0x800C3600,1);put(m,0x800C3620,read(m,p+20)^0x80000000);put(m,0x800C3624,read(m,p+12));put(m,0x800C3628,read(m,p+16));put(m,0x800C362C,params[1]);put(m,0x800C3630,params[2]);put(m,0x800C3618,add(read(m,0x800C3618),read(m,p+56)))
                if target and not m[0x800C3671]:call(COMMAND,camera,7,0x800C3600)
            elif kind==3:
                q=call(LINK_LOOKUP,m[d+2])
                if q:
                    m[q+78]=0;m[q+111]&=127;m[q+111]&=127
                    p=read(m,0x800C3958+4*c.group)+68*j
                    for out,off in ((16,0),(18,4),(20,8)):
                        v=add(read(m,p+56),read(m,p+4))if off==4 else read(m,p+off);put(m,q+out,trunc(v),2);p=read(m,0x800C3958+4*c.group)+68*j
                    for out,off in ((0,12),(4,16),(8,20)):put(m,q+out,read(m,p+off));p=read(m,0x800C3958+4*c.group)+68*j
                    for out,off in ((44,24),(48,28),(52,32)):
                        v=read(m,p+off)
                        if floating(v)!=-9999.0:put(m,q+out,mul(v,0x3C23D70A));p=read(m,0x800C3958+4*c.group)+68*j
                    m[q+138]=max(0,min(255,trunc(read(m,p+52))))
            elif kind==2:call(APPLY_ACTOR,call(ACTOR_LOOKUP,m[d+2]),c.group,j)
            elif kind==4:j+=1;continue
            elif kind==5:
                p=read(m,0x800C3958+4*c.group)+68*j
                if not(floating(read(m,p+52))>=1.0):j+=1;continue
                call(POSITION,*(sx(trunc(read(m,p+k)),16)for k in (0,4,8)),0,trunc(read(m,p+24)),trunc(read(m,p+28)))
            limit=m[0x800C363A+c.group];j+=1
    m[0x800C3638]=1
    return m,calls,observations
class Oracle(FactoryOracle):
    def __init__(self,words,memory,c):
        super().__init__(words,memory,c,entry=ENTRY,s={},arguments=(c.group,));self.before=self.r[:];self.before_f=self.f[:];self.observations=[]
    def execute(self,w):
        op,rs,rt,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and rs==16 and fn==7:self.f[fd]=self.f[fs]^0x80000000;self.r[0]=0
        else:super().execute(w)
    def record_call(self,t):
        assert t in SIGNATURES,hex(t);a=tuple(x&0xFFFFFFFF for x in self.arguments(SIGNATURES[t]));self.calls.append((t,a));self.events.append(('CALL',t,a))
        self.observations.append((t,bytes(self.memory[0x800C3600+i]for i in range(56))if t==COMMAND and a[1]==7 else b''))
    def hook(self,t):
        a=self.calls[-1][1];effects(self.memory,self.case,t,a,len(self.calls));v=answer(self.case,t,a)
        for j in range(4):self.put(self.r[29]+4*j,0xB5000000+len(self.calls)*4+j,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+j for j in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=v
def roots():return struct.unpack('>562I',(O/'original-target.bin').read_bytes()),tuple(bound_blob(*payload(O/(ROOT_LABEL+'-owner.o'),FN),dict(SYMBOLS,**{'.rodata':0x800969E0})))
def compare(c,words):
    initial=fixture(c);expected,calls,obs=reference(initial,c);m=Oracle(words,initial,c);m.run()
    a,b=public(m.memory),public(expected);assert a==b,(c,'public',[(hex(p),a.get(p),b.get(p))for p in sorted(a.keys()|b.keys())if a.get(p)!=b.get(p)][:12])
    assert m.calls==calls,(c,'calls',m.calls,calls);assert m.observations==obs,(c,'command snapshots')
    assert all(m.r[i]==m.before[i]for i in(*range(16,24),28,29,30,31))and m.f[20:]==m.before_f[20:],(c,'saved ABI')
    return m
def cases():
    rows=[Case(count=n,gate=g)for n,g in itertools.product((0,1,8),(0,2,255))]
    rows += [Case(count=3,kind=k,submode=s,selected=0,cached=255 if p&1 else 0,pattern=p,reference=r,group=p&1,phase=8 if p&2 else 0)for k,s,p,r in itertools.product((1,2,3,4,5,0,65535),range(5),range(10),(-128,-1,1,127))if k==1 or(s==0 and r==1)]
    rows += [Case(count=8,kind=-1,selected=s,cached=cache,pattern=p,disabled=d,camera_flags=f,null_lookup=n,mutation=u,group=p&1,phase=8 if u&1 else 0)for s,cache,p,d,f,n,u in itertools.product((0,7,255),(0,7,255),(0,3,7,8),(0,1),(0,0x40000),(0,1),range(5))if (s+cache+p+d+f+n+u)%29==0]
    rows += [Case(count=255,kind=k,pattern=9,cached=254,selected=254,submode=s,reference=255)for k,s in ((1,0),(2,0),(3,0),(4,0),(5,0))]
    rows += [Case(count=2,kind=1,submode=mode,null_lookup=1,group=g)for mode,g in itertools.product((2,3),(0,1))]
    rows += [Case(count=2,kind=3,special=1,group=g,phase=ph)for g,ph in itertools.product((0,1),(0,8))]
    rows += [Case(count=2,kind=1,submode=mode,special=sp,group=g)for mode,sp,g in itertools.product(range(5),(2,3,4),(0,1))]
    rows += [Case(count=2,kind=5,pattern=1,special=5,group=g)for g in(0,1)]
    return [replace(c,seed=i)for i,c in enumerate(rows)]
def main():
    dest=O/'model-v17.json';assert not dest.exists();truth,raw=roots();visited=set();rows=cases();seen=Counter()
    for j,c in enumerate(rows):
        a,b=compare(c,truth),compare(c,raw);visited.update(a.visits);seen.update(t for t,_ in a.calls)
        if j%100==0:print('CASES',j,flush=True)
    row=dict(passed=True,cases=len(rows),runs=2*len(rows),retail_words_visited=len([p for p in visited if ENTRY<=p<ENTRY+2248]),raw_words=len(raw),frame=200,wire_bytes=sum(n for _,n in REGIONS),provider_call_counts={hex(t):v for t,v in seen.items()},all_public_bytes_float_bits_command_snapshots_and_saved_ABI_equal=True,providers='Opaque interfaces; not complete providers or gameplay',source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
