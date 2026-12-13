"""Actor-specific channel application: bitwise public/ABI reference, opaque providers.

The FP-control extension models the exact conversion instructions under the
existing bounded nontrapping oracle. It is not hardware/FCSR emulation.
"""
from tools.experiments.game_actor_channel_apply_1502178c_match import *
from dataclasses import dataclass,replace
import math,itertools
from collections import Counter
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.test_game_area_sampler_recovery import AreaOracle
from tools.tests.game_animation_timeline_oracle import bits,floating,signed
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_view_render_pass_oracle import STACK
ENTRY=0x1502178C
LOOKUP,PROBE,SCALE,COMMAND=0x15083E90,0x1510E7A4,0x15062BDC,0x1506160C
COUNTS,DESCRIPTORS,VALUES,FEEDBACK,MARK=0x120000,0x124000,0x130000,0x148000,0x149000
ACTORS=0x800CC2D0
REGIONS=((0x800C3500,0x800),(0x800D35D8,16),(0x80096A00,16),(COUNTS,1024),(DESCRIPTORS,4096),(VALUES,2*512*68),(ACTORS,26*812),(FEEDBACK,32),(MARK,64))
SIGNATURES={LOOKUP:1,PROBE:14,SCALE:3,COMMAND:5}
ROOT_LABEL='candidate-final-v28'
U=lambda n:n&0xFFFFFFFF
F=lambda x:bits(float(x))
def add(a,b):return bits(floating(a)+floating(b))
def sub(a,b):return bits(floating(a)-floating(b))
def mul(a,b):return bits(floating(a)*floating(b))
def sqrt(a):
    v=floating(a);return bits(math.sqrt(v)if not v<0 else math.nan)
def uint_result(a):
    v=floating(a)
    if not math.isfinite(v):return 0xFFFFFFFF
    n=math.trunc(v);return n if 0<=n<2**32 else 0xFFFFFFFF
def value_base(g):return VALUES+(g*512+128)*68
def descriptor_base(g):return DESCRIPTORS+g*2048
@dataclass(frozen=True)
class Case:
    seed:int=0
    phase:int=0
    group:int=0
    index:int=-1
    count:int=3
    enabled:int=1
    kind:int=2
    gates:int=0
    lookup:int=1
    expected:int=1
    stationary:int=0
    feedback:int=1
    interaction:int=1
    pattern:int=0
    mutation:int=0
    fcsr:int=0
    special:int=0
def actor(c):return ACTORS+(c.seed%26)*812
def expected_actor(c):return actor(c)if c.expected else 0
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+0xA5)&255 for i in range(-1024,512)}
    for base,n in REGIONS:m.update({base+i:(i*29+c.seed*11+0x5A)&255 for i in range(n)})
    for g in range(2):
        put(m,0x800C35C8+4*g,COUNTS+512*g);put(m,0x800C35F0+4*g,descriptor_base(g));put(m,0x800C3958+4*g,value_base(g))
        m[0x800C35EA+g]=c.enabled;m[0x800C363A+g]=c.count
        for j in range(256):
            put(m,COUNTS+512*g+2*j,0 if c.gates==1 or c.gates==2 and j%3==1 else 0x8001,2)
            d=descriptor_base(g)+j*8;put(m,d,([0,1,2,3,4,5,65535,2][j%8]if c.kind<0 else c.kind),2);m[d+2]=(0,1,128,255)[(j+c.seed)%4]
        for j in range(-128,384):
            p=value_base(g)+j*68
            for off in(0,4,8,12,16,20,24,28,32,52,56,60,64):put(m,p+off,F((j*13+off-c.seed*3)*.25))
            scales=((-9999.,-9999.),(100.,-9999.),(-9999.,-25.5),(0.,100.),(-0.,0.),(255.5,-128.25))
            sx,sy=scales[c.pattern%len(scales)];put(m,p+24,F(sx));put(m,p+28,F(sy))
            put(m,p+16,F((-1080.25,-540.,-180.,-0.,179.75,180.,539.5,900.25)[c.pattern%8]))
            put(m,p+52,F((-9999.,-.25,-0.,0.,1.25,254.75,255.,255.5)[c.pattern%8]))
            if c.special==5:put(m,p,F(100.25));put(m,p+8,F(75.75))
            if c.special==1:put(m,p+52,0x7FC12345)
            if c.special==2:put(m,p+16,0x7FC12345)
            if c.special==3:
                for off in(0,4,8,56):put(m,p+off,0x80000000)
            if c.special==4:
                for off in(24,28):put(m,p+off,0x7FC12345)
    a=actor(c);put(m,a,c.interaction)
    for off,x in((20,100.25),(24,-20.5),(28,75.75),(0x14C,3.25),(0x150,4.5)):put(m,a+off,F(x))
    put(m,a+0x31C,FEEDBACK if c.feedback else 0);m[0x800C3C88]=c.stationary
    for i,w in enumerate((0xC61C3C00,0xC61C4000,0x3C23D70A,0x43360B61)):put(m,0x80096A00+4*i,w)
    return m
def public(m):return {p:v for p,v in m.items()if not STACK-1024<=p<STACK+512}
def wire(m):return b''.join(bytes(m[p+i]for i in range(n))for p,n in REGIONS)
def effects(m,c,t,args,ordinal):
    a=actor(c)
    if t==PROBE:
        height=(-10000.,-40.,0.,42.75)[c.pattern%4];water=(-10000.,-100.,-20.,100000.)[c.pattern%4]
        for p,v,n in((args[0],0x12345678,4),(args[1],F(1.25),4),(args[2],F(height),4),(args[3],F(water),4),(args[4],0x89ABCDEF,4),(args[5],0xCAFE,2)):put(m,p,v,n)
        if c.mutation in(1,2):put(m,a+24,F(-19.25 if c.mutation==1 else -200.))
        if c.mutation==3:m[0x800C363A+c.group]=0
    if t==SCALE and c.mutation==4:
        for off,v in((20,-42.25),(24,-12.5),(28,64.75)):put(m,a+off,F(v))
    if t==COMMAND and c.mutation==5:
        for off,v in((20,3.25),(24,7.5),(28,-11.75)):put(m,a+off,F(v))
    if c.mutation==6 and ordinal==1:
        put(m,0x800C3958+4*c.group,value_base(1-c.group));put(m,0x800C35F0+4*c.group,descriptor_base(1-c.group))
    if c.mutation==7 and t==LOOKUP:
        p=read(m,0x800C3958+4*c.group);put(m,p+56,F(101.25));put(m,p+52,F(83.75))
    put(m,MARK+4*(ordinal%16),U(t^sum(args)^ordinal))
def answer(c,t,args):
    if t==LOOKUP:return 0 if c.lookup==0 else actor(c)if c.lookup==1 else ACTORS+((c.seed+1)%26)*812
    return 0x9ABCDEF0
def reference(initial,c):
    m=dict(initial);calls=[];obs=[];home=STACK+c.phase
    def call(t,*args):
        args=tuple(map(U,args));calls.append((t,args))
        obs.append((t,m[0x800D35DC],bytes(m[actor(c)+i]for i in range(812))))
        effects(m,c,t,args,len(calls));return answer(c,t,args)
    if m[0x800C35EA+c.group]!=1:return m,calls,obs
    m[0x800C3638]=0
    if c.index!=-1:j=c.index;limit=signed(U(c.index+1))
    else:j=0;limit=m[0x800C363A+c.group]
    if j<limit:
        while True:
            if read(m,read(m,0x800C35C8+4*c.group)+2*j,2):
                d=read(m,0x800C35F0+4*c.group)+8*j
                if read(m,d,2)==2:
                    a=call(LOOKUP,m[d+2])
                    if a and a==expected_actor(c):
                        def p():return read(m,0x800C3958+4*c.group)+68*j
                        ox,oy,oz=(read(m,a+k)for k in(20,24,28))
                        put(m,a+20,read(m,p()));q=p();put(m,a+24,add(read(m,q+56),read(m,q+4)));put(m,a+0x1CC,read(m,a+24));put(m,a+28,read(m,p()+8))
                        if m[0x800C3C88]==0:
                            dz,dx=sub(read(m,a+28),oz),sub(read(m,a+20),ox);speed=add(mul(dz,dz),mul(dx,dx));put(m,a+60,speed)
                            if floating(speed)!=0.:v=sqrt(speed);put(m,a+60,add(v,v))
                        else:put(m,a+60,0)
                        feedback=read(m,a+0x31C)
                        if feedback:put(m,feedback,add(read(m,a+60),read(m,a+60)))
                        put(m,a+0x54,0);put(m,a+0xCC,0,2);m[0x800D35DC]=((a-ACTORS)//812+1)&255
                        y=read(m,a+24)
                        call(PROBE,a+0x188,a+0x18C,home-8,a+0x118,a+0x184,a+0x1A2,read(m,a+20),y,read(m,a+28),y,0,a,0xC61C4000,read(m,expected_actor(c)+24))
                        m[0x800D35DC]=0;put(m,a+0x180,read(m,home-8));y=read(m,a+24);m[a+0xD0]=0;put(m,a+0x28,sub(y,read(m,a+0x180)))
                        if read(m,a)==1:
                            water=floating(read(m,a+0x118))
                            if water!=-10000. and floating(y)<water:m[a+0xAD]=1
                            else:m[a+0xAD]=0;put(m,a+0xB2,0,2)
                        changed=0;q=p();sx=read(m,q+24)
                        if floating(sx)!=-9999.:
                            put(m,a+0x14C,mul(sx,0x3C23D70A));put(m,a+0x154,mul(read(m,p()+24),0x3C23D70A));changed=1;q=p()
                        sy=read(m,q+28)
                        if floating(sy)!=-9999.:
                            put(m,a+0x150,mul(sy,0x3C23D70A));put(m,a+0x158,mul(read(m,p()+28),0x3C23D70A));changed=1
                        if changed:call(SCALE,a,read(m,a+0x14C),read(m,a+0x150))
                        put(m,a+0xB8,read(m,p()+12));angle=add(read(m,p()+16),F(180.))
                        turns=0
                        while floating(angle)>=360.:
                            old=angle;angle=sub(angle,F(360.));turns+=1;assert angle!=old and turns<10000,'nonterminating angle outside reference domain'
                        while floating(angle)<0.:
                            old=angle;angle=add(angle,F(360.));turns+=1;assert angle!=old and turns<10000,'nonterminating angle outside reference domain'
                        heading=(uint_result(mul(angle,0x43360B61))-0x4000)&65535
                        for off in(0x78,0x7A,0x76):put(m,a+off,heading,2)
                        put(m,a+0x40,angle);put(m,a+0xC4,read(m,p()+20));q=p();v=read(m,q+52)
                        if floating(v)<0.:v=0
                        elif floating(v)>255.:v=F(255.)
                        put(m,q+52,v);call(COMMAND,a,1,uint_result(read(m,p()+52))&255,0,0)
                        for out,off in((0x2C,20),(0x30,24),(0x34,28)):put(m,a+out,read(m,a+off))
            j=signed(U(j+1))
            if j==limit:break
    m[0x800C3638]=1
    return m,calls,obs
class Oracle(FactoryOracle):
    def __init__(self,words,memory,c,entry=ENTRY,connected=None):
        super().__init__(words,memory,c,entry=entry,s={},arguments=(expected_actor(c),c.group,U(c.index)),connected=connected);self.before=self.r[:];self.before_f=self.f[:];self.fcsr=self.initial_fcsr=c.fcsr;self.observations=[]
    def execute(self,w):
        op,rs,fn=w>>26,w>>21&31,w&63
        if op==17 and(rs in(2,6)or rs==16 and fn==36):AreaOracle.execute(self,w)
        elif op==17 and rs==16 and fn==4:self.f[w>>6&31]=sqrt(self.f[w>>11&31]);self.r[0]=0
        else:super().execute(w)
    def record_call(self,t):
        assert t in SIGNATURES,hex(t);a=tuple(map(U,self.arguments(SIGNATURES[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
        assert self.fcsr==self.initial_fcsr,('leaked conversion control',hex(t),hex(self.fcsr))
        self.observations.append((t,self.memory[0x800D35DC],bytes(self.memory[actor(self.case)+i]for i in range(812))))
    def hook(self,t):
        a=self.calls[-1][1];effects(self.memory,self.case,t,a,len(self.calls));v=answer(self.case,t,a)
        for j in range(4):self.put(self.r[29]+4*j,0xB5000000+len(self.calls)*4+j,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+j for j in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=v

# This routine can process 255 full actor channels. Reuse the exact qualified
# branch/delay runner, changing only its independent dispatch budget.
import inspect,textwrap
_runner_source=textwrap.dedent(inspect.getsource(FactoryOracle.run))
assert _runner_source.count('range(50000)')==1
_extended_runner_source=_runner_source.replace('range(50000)','range(200000)')
_runner_namespace={}
exec(compile(_extended_runner_source,'<actor-channel-bounded-runner>','exec'),globals(),_runner_namespace)
Oracle.run=_runner_namespace['run']

def roots():return struct.unpack('>395I',(O/'original-target.bin').read_bytes()),tuple(bound_blob(*payload(O/(ROOT_LABEL+'-owner.o'),FN),dict(SYMBOLS,**{'.rodata':0x800969E0})))
def compare(c,words):
    initial=fixture(c);want,calls,obs=reference(initial,c);m=Oracle(words,initial,c);m.run();a,b=public(m.memory),public(want)
    assert a==b,(c,'public',[(hex(p),a.get(p),b.get(p))for p in sorted(a.keys()|b.keys())if a.get(p)!=b.get(p)][:8])
    assert m.calls==calls,(c,'calls',m.calls,calls);assert m.observations==obs,(c,'call snapshots')
    assert all(m.r[i]==m.before[i]for i in(*range(16,24),28,29,30,31))and m.f[20:]==m.before_f[20:]and m.fcsr==c.fcsr,(c,'saved ABI/control')
    return m
def cases():
    rows=[Case(count=n,enabled=e)for n,e in itertools.product((0,1,8),(0,2,255))]
    rows += [Case(count=n,index=i,group=g)for n,i,g in itertools.product((0,1,255),(-1,0,1,254,255,0x7FFFFFFF),(0,1))]
    rows += [Case(count=8,kind=k,gates=g,lookup=l,expected=e)for k,g,l,e in itertools.product((0,1,2,3,65535,-1),(0,1,2),(0,1,2),(0,1))if(k+g+l+e)%3==0]
    rows += [Case(count=3,pattern=p,mutation=u,group=g,stationary=s,feedback=f,interaction=state,phase=8 if u&1 else 0,fcsr=0xA5A50003 if p&1 else 0)for p,u,g,s,f,state in itertools.product(range(8),range(8),(0,1),(0,1),(0,1),(0,1,2))if(p+u+g+s+f+state)%23==0]
    rows += [Case(count=2,pattern=p,special=sp,group=g)for p,sp,g in itertools.product(range(8),range(1,5),(0,1))]
    rows += [Case(count=1,special=5,pattern=p,feedback=f)for p,f in itertools.product((0,3),(0,1))]
    rows += [Case(count=255,pattern=3,mutation=3),Case(count=255,kind=-1,pattern=6)]
    return [replace(c,seed=i)for i,c in enumerate(rows)]
def main():
    dest=O/'model-v29.json';assert not dest.exists();truth,raw=roots();visited=set();rows=cases();seen=Counter()
    for j,c in enumerate(rows):
        a,b=compare(c,truth),compare(c,raw);visited.update(a.visits);seen.update(t for t,_ in a.calls)
        if j%50==0:print('CASES',j,flush=True)
    row=dict(passed=True,cases=len(rows),runs=2*len(rows),retail_words_visited=len([p for p in visited if ENTRY<=p<ENTRY+1580]),raw_words=len(raw),retail_words=395,unvisited_retail_indices=[i for i in range(395)if ENTRY+4*i not in visited],frame=232,instruction_budget=200000,branch_and_delay_runner_unchanged_except_budget=True,runner_source_SHA256=hashlib.sha256(_runner_source.encode()).hexdigest(),wire_bytes=sum(n for _,n in REGIONS),provider_call_counts={hex(t):v for t,v in seen.items()},all_public_bytes_float_bits_full_call_snapshots_and_saved_ABI_equal=True,bounded_nontrapping_conversion_control_restored=True,hardware_FCSR_not_claimed=True,providers='Opaque interfaces; not complete providers or gameplay',source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
