"""Independent emitter contract with explicit bounded geometry/trig providers."""
from dataclasses import dataclass
import itertools,json,math,struct
from tools.experiments import game_radial_oscillation_emitter_15159c08_compile as r
from tools.experiments import game_radial_oscillation_emitter_15159c08_packet as target_packet
from tools.experiments.game_radial_oscillation_emitter_15159c08_block import LITERALS
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_random_colored_effect_descriptor_oracle import Oracle as RngInstructions
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.game_view_render_pass_oracle import STACK
ENTRY=0x15159C08;STATE=0x30000;OUTPUT=0x50000
GATE=0x151454BC;RNG=0x150ADA20;RF=0x150ADA68;SIN=0x15047D60;COS=0x15047C00
MATRIX=0x150A8050;POINT=0x150A7960;FACTORY=0x151303BC;COPY=0x10022EC0
VIEW=0x800BE9EB;TIME=0x800BE9A4
INTS=(0,1,0xFFFFFFFF,0x80000000,50,51,4,5,0x7FFFFFFF)
FLOATS=(0.0,.125,.5,.875,1.0,.25,.75)
f=lambda x:floating(bits(x))
data=lambda m,p,n:bytes(m[p+i]for i in range(n))
get=lambda m,p,n=4:int.from_bytes(data(m,p,n),'big')
put=lambda m,p,v,n=4:m.update(zip(range(p,p+n),(v&((1<<(8*n))-1)).to_bytes(n,'big')))
public=lambda m:{p:v for p,v in m.items()if not STACK-4096<=p<STACK+4096}
half=lambda x:((x&65535)^32768)-32768
@dataclass(frozen=True)
class Case:
    accumulator:float=2.5;rate:float=.5;time:float=.5;lifetime:float=60.;gate:int=1;failures:int=0;seed:int=0;phase:int=0
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+0xA5)&255 for i in range(-4096,4096)}
    m.update({STATE+i:(i*19+17)&255 for i in range(128)})
    m.update({OUTPUT+i:(i*29+c.seed*11+0x5A)&255 for i in range(8*256)})
    values=(1.5,-2.25,3.75,.5,-1.,2.,c.lifetime,4.,.125,-.25,c.accumulator,c.rate,.25)
    for i,v in enumerate(values):put(m,STATE+0x28+4*i,bits(v))
    put(m,TIME,bits(c.time));put(m,VIEW,c.seed&255,1)
    m.update(zip(range(0x800A63C4,0x800A63E4),LITERALS));return m
def matrix_bytes(ax,ay):
    shared=f(floating(ax)+f(2.0*floating(ay)))
    return b''.join(bits(f((i+1)*.0625+shared)).to_bytes(4,'big')for i in range(16))
def point_values(matrix,x,y,z):return tuple(bits(f(floating(v)+floating(int.from_bytes(matrix[i*4:i*4+4],'big'))))for i,v in enumerate((x,y,z)))
def reference(initial,c):
    m=dict(initial);home=STACK+c.phase;sp=home-400;d=sp+0x11C;p=sp+0xF8;matrix=sp+0xA0;e=STATE+0x28
    calls=[(GATE,(c.seed&255,bits(3000.),e))];packets=[];payloads=[];ni=nf=allocs=0
    def random(integer=False):
        nonlocal ni,nf
        calls.append((RNG if integer else RF,()))
        if integer:v=INTS[(ni+c.seed)%len(INTS)];ni+=1;return v
        v=FLOATS[(nf+c.seed)%len(FLOATS)];nf+=1;return v
    if not c.gate:return m,calls,packets,payloads,0
    sample=random();rate=f(floating(get(m,e+44))+f(sample*floating(get(m,e+48))))
    put(m,e+40,bits(f(floating(get(m,e+40))+f(rate*floating(get(m,TIME))))))
    if not floating(get(m,e+40))>1.:return m,calls,packets,payloads,0
    for off,v,n in((0,0x200005,4),(4,0,4),(8,0xC01,2),(12,0,4),(16,0,4),(28,255,1),(29,47,1),(34,0,2),(36,0,4),(88,0x1205,4),(96,5,1),(97,5,1),(98,12,1),(99,255,1)):
        put(m,d+off,v,n)
    for i in range(7):put(m,d+20+i,0,1)
    for i in range(3):put(m,d+48+4*i,get(m,e+4*i));put(m,d+60+4*i,0)
    put(m,p+4,0,1);put(m,p+5,0,1);put(m,d+84,0)
    circle=floating(get(m,0x800A63C4))
    while floating(get(m,e+40))>1.:
        assert allocs<7,'Fixture loop domain exceeded'
        angle=f(random()*circle);radius=f(random()*floating(get(m,e+28)))
        calls.append((SIN,(bits(angle),)));x=f(f(math.sin(angle))*radius)
        calls.append((COS,(bits(angle),)));z=f(f(math.cos(angle))*radius)
        ax,ay=get(m,e+32),get(m,e+36);calls.append((MATRIX,(matrix,ax,ay,0)))
        blob=matrix_bytes(ax,ay);m.update(zip(range(matrix,matrix+64),blob))
        calls.append((POINT,(matrix,bits(x),0,bits(z),p+16,p+20,p+24)))
        for i,v in enumerate(point_values(blob,bits(x),0,bits(z))):put(m,p+16+4*i,v)
        put(m,p+28,bits(f(random()*circle)))
        put(m,p+32,bits(f(f(f(random()*320.)+-160.)*floating(get(m,0x800A63C8)))))
        speed=f(f(f(random()*161.)+446.)*floating(get(m,0x800A63CC)));reciprocal=f(1./speed)
        lifetime=f(floating(get(m,e+24))*reciprocal)
        duration=f(f(f(f(random()*floating(get(m,0x800A63D0)))+floating(get(m,0x800A63D4)))*floating(get(m,0x800A63D8)))*reciprocal)
        for i in range(3):put(m,d+72+4*i,bits(f(floating(get(m,e+12+4*i))*speed)))
        put(m,d+10,500 if lifetime>500. else math.trunc(f(f(duration*.5)+lifetime)),2)
        duration16=half(math.trunc(duration));assert duration16!=0
        put(m,d+30,duration16,2);put(m,d+32,math.trunc(255/duration16),2)
        put(m,d+88,get(m,d+88)&~0xC0)
        if random(True)&1:put(m,d+88,get(m,d+88)|64)
        if random(True)&1:put(m,d+88,get(m,d+88)|128)
        put(m,d+27,random(True)%51+124,1)
        center=f(f(random()*100.)+240.)
        for at in(d+40,p,d+44):put(m,at,bits(center))
        put(m,p+6,random(True)%5+4,1);put(m,p+7,random(True)%5+4,1)
        for off,const in((8,0x800A63DC),(12,0x800A63E0)):put(m,p+off,bits(f(f(f(random()*.25)+floating(get(m,const)))*floating(get(m,p)))))
        calls.append((FACTORY,(d,2,36)));packets.append(data(m,d,112));allocs+=1
        if not c.failures>>(allocs-1)&1:
            out=OUTPUT+(allocs-1)*256;m.update(zip(range(out+16,out+128),packets[-1]));m[out+0x9C]=0
            calls.append((COPY,(out+0xA8,p,36)));payloads.append(data(m,p,36));m.update(zip(range(out+0xA8,out+0xCC),payloads[-1]))
        put(m,e+40,bits(f(floating(get(m,e+40))-1.)))
    return m,calls,packets,payloads,allocs

class Oracle(RngInstructions):
    def __init__(self,words,m,c,connected=None):
        self.ni=self.nf=self.allocs=0;self.packets=[];self.payloads=[]
        FactoryOracle.__init__(self,words,m,c,entry=ENTRY,s={},connected=connected,arguments=(STATE,))
        self.before_r=self.r[:];self.before_f=self.f[:]
    def record_call(self,t):
        counts={GATE:3,RNG:0,RF:0,SIN:1,COS:1,MATRIX:4,POINT:7,FACTORY:3,COPY:3};assert t in counts,hex(t)
        if t in(SIN,COS):a=(self.f[12],)
        else:a=tuple(x&0xFFFFFFFF for x in self.arguments(counts[t]))
        self.calls.append((t,a))
        if t==FACTORY:self.packets.append(data(self.memory,a[0],112))
        if t==COPY:self.payloads.append(data(self.memory,a[1],a[2]))
    def hook(self,t):
        a=self.calls[-1][1];c=self.case;value=0xDEADBEEF;float_value=None
        if t==GATE:value=c.gate
        elif t==RNG:value=INTS[(self.ni+c.seed)%len(INTS)];self.ni+=1
        elif t==RF:float_value=bits(FLOATS[(self.nf+c.seed)%len(FLOATS)]);self.nf+=1
        elif t in(SIN,COS):float_value=bits((math.sin if t==SIN else math.cos)(floating(a[0])))
        elif t==MATRIX:
            assert a[3]==0;blob=matrix_bytes(a[1],a[2]);self.memory.update(zip(range(a[0],a[0]+64),blob))
        elif t==POINT:
            blob=data(self.memory,a[0],64)
            for p,v in zip(a[4:],point_values(blob,*a[1:4])):put(self.memory,p,v)
        elif t==FACTORY:
            assert a==(STACK+c.phase-116,2,36);out=OUTPUT+self.allocs*256
            value=0 if c.failures>>self.allocs&1 else out;self.allocs+=1
            if value:self.memory.update(zip(range(value+16,value+128),self.packets[-1]));self.memory[value+0x9C]=0
        else:
            assert t==COPY and a[2]==36;self.memory.update(zip(range(a[0],a[0]+a[2]),data(self.memory,a[1],a[2])));value=a[0]
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=value
        if float_value is not None:self.f[0]=float_value

def truth():return struct.unpack('>325I',(r.O/'original-func_15159C08.bin').read_bytes())
def load(label='selected'):
    if label=='selected'and target_packet.installed():label='production'
    raw,refs=r.payload((target_packet.ROOT/target_packet.MANIFEST['object']if label=='production'else r.O/(label+'-owner.o')),r.FN)
    syms={n:s[1]for _,n,s,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};syms['.rodata']=0x800A63C4
    return tuple(r.bound_blob(raw,refs,syms))
def compare(c,images):
    initial=fixture(c);wanted,calls,packets,payloads,count=reference(initial,c);models=[]
    for label,words in images:
        m=Oracle(words,initial,c).run()
        assert m.calls==calls,('Calls',label,c,m.calls,calls)
        assert m.packets==packets,('112-byte requests',label,c)
        assert m.payloads==payloads,('36-byte payloads',label,c)
        assert public(m.memory)==public(wanted),('Public',label,c)
        assert m.allocs==count and m.r[29]==STACK+c.phase
        assert all(m.r[i]==m.before_r[i]for i in(*range(16,24),30))and m.f[20:]==m.before_f[20:]
        models.append(m)
    assert all((m.memory,m.r,m.f,m.hi,m.lo)==(models[0].memory,models[0].r,models[0].f,models[0].hi,models[0].lo)for m in models)
    return models
def corpus():
    for accumulator,gate,failures,seed,phase in itertools.product((-1.,0.,1.,1.25,2.,3.5),(0,1),(0,0xFF,0xAA),range(3),(0,8)):
        yield Case(accumulator=accumulator,gate=gate,failures=failures,seed=seed,phase=phase,lifetime=(60.,4000.,-40.)[seed])
def main():
    target_packet.prepare()
    images=[('original',truth()),('raw',load()),('generic',load('selected-generic')),('generated',load('selected-generated'))];cases=0
    for c in corpus():compare(c,images);cases+=1
    controls=[]
    words=truth()
    threshold=words.index(0x4608D03C);mask=words.index(0x2417FF3F);size=words.index(0x24060024)
    for name,i,w,c in(('wrong-distance',21,words[21]^0x10000,Case(seed=1)),
                     ('wrong-strict-threshold',threshold,words[threshold]|2,Case(accumulator=1.,time=0.)),
                     ('wrong-option-reset',mask,0x2417FFFF,Case(accumulator=3.5,seed=1)),
                     ('wrong-payload-size',size,0x24060023,Case(seed=1))):
        bad=list(words);bad[i]=w
        try:compare(c,[(name,bad)])
        except(AssertionError,KeyError,TypeError):controls.append(name)
        else:raise AssertionError(('Ineffective control',name))
    q=dict(function=r.FN,cases=cases,executions=cases*4,all112_request_and36_payload_bytes_checked=True,
        gate_skips_zero_one_and_multiple_iterations=True,strict_greater_than_one_boundary=True,allocation_failures_still_drain_accumulator=True,
        saved_GPR_FPR_and_SP_equal=True,all_final_guest_bytes_and_registers_equal=True,
        geometry_and_trig_are_explicit_bounded_contract_providers=True,real_geometry_or_trig_implementation_not_claimed=True,
        effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-semantic-guest-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
