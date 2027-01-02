"""Independent first semantic screen; not an adoption or fault-prefix gate."""
from tools.tests import game_stage_threshold_factory_1516295c_fp32 as fp
from dataclasses import dataclass
from functools import lru_cache
import itertools,json,struct
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.experiments.game_actor_state_tick_integration import symbol_rows
from tools.experiments.game_path_heading_turn_roles import bound_blob
ENTRY=0x1516295c;OWNER=0x30000;OUTPUT=0x50000;CREATE=0x1516037c;COPY=0x10022ec0
TABLES=('D_800A6880','D_800A6894','D_800A68A8','D_800A68BC','D_800A68D0','D_800A68E4')
U=lambda n:n&0xffffffff
data=lambda m,a,n:bytes(m[a+i] for i in range(n))
@lru_cache(maxsize=1)
def symbols():
    from tools.experiments import game_stage_threshold_factory_1516295c_match as p
    return {n:r[1] for _,n,r,_ in symbol_rows((p.B/'conker/build/conker.us.elf').read_bytes()) if n}
@dataclass(frozen=True)
class Case:
    selector:int=0;value:int=0;outcome:int=1;mutation:int=0;seed:int=0;phase:int=0;rm:int=0;span:int=0x40000000
class Env:
    def __init__(self,rm):self.rm=rm;self.flags=0
    def op(self,a,b,fn):value,status=fp.operation(U(a),U(b),fn,self.rm);self.flags|=status;return value
def args(c):return tuple(map(U,(OWNER,c.selector,0x123400fe,0x987600a5,0x12348001,0x8765ff80,0xdeadbeff,0x12340000,0x4321007f,0x12340081,(-49,0,1,0x7fffffff,0xffffffff)[c.seed%5],0x123400ff,0x87654321)))
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+0xa5)&255 for i in range(-1024,1024)}
    m.update({OUTPUT+i:(i*29+c.seed*11+0x5a)&255 for i in range(-32,160)})
    for j,name in enumerate(TABLES):
        for index in range(5):
            v=(fp.bits(8.+index),fp.bits(.5),c.value,fp.bits(10.),c.span,fp.bits(3.))[j]
            put(m,symbols()[name]+4*index,v)
    return m
def provider(m,c,header,home):
    if c.mutation&1:
        for i in range(6):m[header+i]^=(0x31+i*17)&255
    if c.mutation&2:
        for name in TABLES:
            for i in range(5):put(m,symbols()[name]+4*i,0x7fc01234+i)
    if c.mutation&4:
        for i in range(13):put(m,home+4*i,0xb5000000+i)
    return OUTPUT if c.outcome else 0
def reference(initial,c):
    m=dict(initial);env=Env(c.rm);calls=[];observations=[];a=args(c);home=STACK+c.phase;packet=home-56;header=home-12
    index=a[1]&255
    if index>=5:return m,calls,observations,env,0
    v=[read(m,symbols()[name]+4*index) for name in TABLES]
    first=env.op(v[0],v[1],1);t1=env.op(v[4],v[3],0);t2=env.op(v[5],t1,0);t3=env.op(v[4],t2,0)
    for off,value in [(0,v[0]),(4,v[1]),(8,first),(12,v[2]),(16,v[3]),(20,t1),(24,t2),(28,t3)]:put(m,packet+off,value)
    stage=4
    for i,threshold in enumerate((v[3],t1,t2,t3)):
        if env.op(v[2],threshold,60):stage=i;break
    for off,value in ((36,stage),(37,a[6]),(38,a[7]),(39,a[8]),(40,a[9])):put(m,packet+off,value,1)
    for off,value,width in ((0,a[3],1),(1,a[5],1),(2,a[4],2),(4,a[2],1)):put(m,header+off,value,width)
    put(m,packet+32,env.op(fp.bits(1.),v[4],3))
    call=(header,a[0],U(a[10]+48),a[11]&255,a[12]);calls.append((CREATE,call));observations.append((CREATE,data(m,header,6),env.flags))
    result=provider(m,c,header,home)
    if result:
        calls.append((COPY,(result+24,packet,48)));blob=data(m,packet,48);observations.append((COPY,blob,env.flags))
        for i,b in enumerate(blob):m[result+24+i]=b
    return m,calls,observations,env,result
class Machine(FactoryOracle):
    def __init__(self,words,c):
        self.c=c;self.env=Env(c.rm);super().__init__(words,fixture(c),c,entry=ENTRY,s=symbols(),arguments=args(c));self.initial=dict(self.memory);self.before_f=self.f[:];self.observations=[]
    def execute(self,w):
        op,rs,ft,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and rs==16 and fn in (0,1,3,60):
            value=self.env.op(self.f[fs],self.f[ft],fn)
            if fn==60:self.condition=bool(value)
            else:self.f[fd]=value
        else:super().execute(w)
    def record_call(self,target):
        assert target in (CREATE,COPY);a=tuple(map(U,self.arguments(5 if target==CREATE else 3)));self.calls.append((target,a));self.events.append(('CALL',target,a))
        self.observations.append((target,data(self.memory,a[0] if target==CREATE else a[1],6 if target==CREATE else a[2]),self.env.flags))
    def hook(self,target):
        a=self.calls[-1][1]
        if target==CREATE:value=provider(self.memory,self.c,a[0],STACK+self.c.phase)
        else:
            assert a[2]==48;blob=data(self.memory,a[1],a[2])
            for i,b in enumerate(blob):self.memory[a[0]+i]=b
            value=a[0]
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(value)
def cases():
    for selector,outcome,rm in itertools.product(range(256),(0,1),range(4)):yield Case(selector=0xabcd0000+selector,value=fp.bits(13.),outcome=outcome,rm=rm,seed=selector%5,phase=(selector&1)*8,mutation=selector%8)
    for value,outcome,rm in itertools.product((0,0x80000000,fp.bits(9.),fp.bits(10.),fp.bits(11.),fp.bits(12.),fp.bits(13.),fp.bits(15.),fp.bits(17.),fp.bits(18.),0x7f800000,0xff800000,0x7fc12345,0x7f812345),(0,1),range(4)):
        for selector in range(5):yield Case(selector=selector,value=value,outcome=outcome,rm=rm,mutation=7,seed=selector,phase=8)
def main():
    from tools.experiments import game_stage_threshold_factory_1516295c_match as p
    fp.main();streams=[bound_blob(*p.payload(p.O/name,p.FN),symbols()) for name in ('original-target.o','candidate31.o')];assert [len(s) for s in streams]==[115,115]
    count=0;seen=[set(),set()]
    for c in cases():
        runs=[]
        for i,words in enumerate(streams):
            m=Machine(words,c).run();expected,calls,obs,env,result=reference(m.initial,c)
            assert m.calls==calls and m.observations==obs,(count,c,'provider observation')
            public=lambda memory:{a:b for a,b in memory.items() if not STACK-1024<=a<STACK+1024}
            assert public(m.memory)==public(expected) and m.r[2]==result and m.env.flags==env.flags,(count,c,'public result')
            assert m.r[29]==STACK+c.phase and m.r[16:24]==m.before[16:24] and m.r[28:]==m.before[28:] and m.f[20:]==m.before_f[20:]
            runs.append(m);seen[i].update(m.visits)
        assert runs[0].memory==runs[1].memory and runs[0].calls==runs[1].calls and runs[0].observations==runs[1].observations,(count,c,'memory equality')
        count+=1
    report=dict(function=p.FN,cases=count,streams=2,guest_executions=count*2,retail_and_raw_private_semantics_agree=True,all48_copied_bytes_checked=True,all6_header_bytes_checked=True,provider_header_global_and_incoming_home_mutations=True,rounding_modes=4,masked_SSE_only=True,R4300_hardware_exception_emulation=False,fault_prefix_equivalence_tested=False,raw_instruction_and_access_traces_claimed_equal=False,visited_words=[len(s) for s in seen],source_installed=False,matching_credit=0)
    (p.O/'guest-screen.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
