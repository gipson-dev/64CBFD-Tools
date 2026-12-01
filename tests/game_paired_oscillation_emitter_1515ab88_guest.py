"""Independent paired-emitter model with bounded RNG/factory/copy providers."""
from dataclasses import dataclass
import itertools,json,struct
from tools.experiments import game_paired_oscillation_emitter_1515ab88_compile as r
from tools.experiments import game_paired_oscillation_emitter_1515ab88_packet as target_packet
from tools.experiments.game_paired_oscillation_emitter_1515ab88_block import POOL,EXTRA
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_random_colored_effect_descriptor_oracle import Oracle as RngInstructions
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.game_view_render_pass_oracle import STACK
ENTRY=0x1515AB88;STATE=0x30000;OUTPUT=0x50000;POOLBASE=0x82000000
RNG=0x150ADA20;RF=0x150ADA68;FACTORY=0x15130280;COPY=0x10022EC0;TIME=0x800BE9A4
INTS=(0,1,0xFFFFFFFF,0x80000000,50,51,4,5,0x7FFFFFFF)
FLOATS=(0.0,.125,.5,.875,1.0,.25,.75)
f=lambda v:floating(bits(v))
data=lambda m,p,n:bytes(m[p+i]for i in range(n))
get=lambda m,p,n=4:int.from_bytes(data(m,p,n),'big')
put=lambda m,p,v,n=4:m.update(zip(range(p,p+n),(v&((1<<(8*n))-1)).to_bytes(n,'big')))
public=lambda m:{p:v for p,v in m.items()if not STACK-4096<=p<STACK+4096}
@dataclass(frozen=True)
class Case:
    accumulator:float=2.5;rate:float=.5;time:float=.5;failures:int=0;seed:int=0;phase:int=0;channelRange:int=255
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+0xA5)&255 for i in range(-4096,4096)}
    m.update({STATE+i:(i*19+c.seed*7+17)&255 for i in range(128)})
    m.update({OUTPUT+i:(i*29+c.seed*11+0x5A)&255 for i in range(8*256)})
    values=(c.accumulator,1.5,-2.25,3.75,1000.,c.rate,.25,49.,20.,108.,254.,4.,.25)
    for i,v in enumerate(values):put(m,STATE+0x28+4*i,bits(v))
    m[STATE+0x28+52]=(0,255,124)[c.seed%3];m[STATE+0x28+53]=c.channelRange
    for i,v in enumerate((0,0x80,0xFF)):m[STATE+0x28+54+i]=(v+c.seed)&255
    m[STATE+0xC]=(0,0x87,255)[c.seed%3];m[STATE+1]=(0,1,0xFE)[c.seed%3]
    put(m,TIME,bits(c.time));m.update(zip(range(0x800A6414,0x800A6420),EXTRA));m.update(zip(range(POOLBASE,POOLBASE+48),POOL))
    return m
def reference(initial,c):
    m=dict(initial);sp=STACK+c.phase-272;d=sp+0x9C;p=sp+0x74;e=STATE+0x28
    calls=[];packets=[];payloads=[];ni=nf=count=0
    def random(integer=False):
        nonlocal ni,nf
        calls.append((RNG if integer else RF,()))
        if integer:v=INTS[(ni+c.seed)%len(INTS)];ni+=1;return v
        v=FLOATS[(nf+c.seed)%len(FLOATS)];nf+=1;return v
    sample=random();rate=f(floating(get(m,e+20))+f(sample*floating(get(m,e+24))))
    put(m,e,bits(f(floating(get(m,e))+f(rate*floating(get(m,TIME))))))
    if not floating(get(m,e))>1.:return m,calls,packets,payloads,0
    for off,v,n in((0,0x200005,4),(4,0x9F0600,4),(8,0x4403,2),(10,300,2),(12,0,4),(16,0,4),(28,255,1),(29,47,1),(30,1,2),(32,255,2),(34,1,2),(36,bits(1.),4),(96,6,1),(97,9,1),(98,4,1),(99,255,1),(100,255,1),(101,0,1)):
        put(m,d+off,v,n)
    for i in range(3):put(m,d+20+i,get(m,e+54+i,1),1);put(m,d+48+4*i,get(m,e+4+4*i))
    for i in range(3,7):put(m,d+20+i,255,1)
    for off in(60,64,68,72,76,80):put(m,d+off,0)
    for off in(4,5,24,25):put(m,p+off,0,1)
    for off,src in((16,44),(20,48),(36,16)):put(m,p+off,get(m,e+src))
    first=floating(get(m,0x800A641C));offsetScale=floating(get(m,0x800A6418));offsetBase=floating(get(m,0x800A6414))
    while floating(get(m,e))>1.:
        assert count<7,'Fixture loop domain exceeded'
        put(m,p+6,random(True)%5+4,1);put(m,p+7,random(True)%5+4,1)
        center=f(f(random()*floating(get(m,e+32)))+floating(get(m,e+28)))
        for at in(p,d+40,d+44):put(m,at,bits(center))
        for off in(8,12):put(m,p+off,bits(f(f(f(random()*.25)+first)*floating(get(m,p)))))
        put(m,p+26,random(True)%5+4,1);put(m,p+27,random(True)%5+4,1)
        for off in(28,32):put(m,p+off,bits(f(f(f(random()*offsetScale)+offsetBase)*floating(get(m,p)))))
        put(m,d+84,bits(f(f(random()*floating(get(m,e+40)))+floating(get(m,e+36)))))
        put(m,d+27,random(True)%(get(m,e+53,1)+1)+get(m,e+52,1),1)
        option1=64 if random(True)&1 else 0;option2=128 if random(True)&1 else 0;put(m,d+88,0xF006|option1|option2)
        calls.append((FACTORY,(d,2,0,40,get(m,STATE+0xC,1),get(m,STATE+1,1))));packets.append(data(m,d,112));count+=1
        if not c.failures>>(count-1)&1:
            out=OUTPUT+(count-1)*256;m.update(zip(range(out+16,out+128),packets[-1]));m[out+0x9C]=0
            calls.append((COPY,(out+0xA8,p,40)));payloads.append(data(m,p,40));m.update(zip(range(out+0xA8,out+0xD0),payloads[-1]))
        put(m,e,bits(f(floating(get(m,e))-1.)))
    return m,calls,packets,payloads,count
class Oracle(RngInstructions):
    def __init__(self,words,m,c,connected=None):
        self.ni=self.nf=self.allocs=0;self.packets=[];self.payloads=[]
        FactoryOracle.__init__(self,words,m,c,entry=ENTRY,s={},connected=connected,arguments=(STATE,))
        self.before_r=self.r[:];self.before_f=self.f[:]
    def record_call(self,t):
        counts={RNG:0,RF:0,FACTORY:6,COPY:3};assert t in counts,hex(t)
        a=tuple(v&0xFFFFFFFF for v in self.arguments(counts[t]));self.calls.append((t,a))
        if t==FACTORY:self.packets.append(data(self.memory,a[0],112))
        if t==COPY:self.payloads.append(data(self.memory,a[1],a[2]))
    def hook(self,t):
        a=self.calls[-1][1];c=self.case;value=0xDEADBEEF;fv=None
        if t==RNG:value=INTS[(self.ni+c.seed)%len(INTS)];self.ni+=1
        elif t==RF:fv=bits(FLOATS[(self.nf+c.seed)%len(FLOATS)]);self.nf+=1
        elif t==FACTORY:
            assert a==(STACK+c.phase-272+0x9C,2,0,40,self.memory[STATE+0xC],self.memory[STATE+1]);assert self.allocs<7
            value=0 if c.failures>>self.allocs&1 else OUTPUT+self.allocs*256;self.allocs+=1
            if value:self.memory.update(zip(range(value+16,value+128),self.packets[-1]));self.memory[value+0x9C]=0
        else:
            assert t==COPY and a[2]==40;self.memory.update(zip(range(a[0],a[0]+40),data(self.memory,a[1],40)));value=a[0]
        for i in range(6 if t==FACTORY else 4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=value
        if fv is not None:self.f[0]=fv
def truth():return struct.unpack('>257I',(r.O/'original-func_1515AB88.bin').read_bytes()[:1028])
def load(label='selected'):
    if label=='selected'and target_packet.installed():label='production'
    raw,refs=r.payload((target_packet.ROOT/target_packet.MANIFEST['object']if label=='production'else r.O/(label+'-owner.o')),r.FN);syms={n:s[1]for _,n,s,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};syms['.rodata']=POOLBASE
    return tuple(r.bound_blob(raw,refs,syms))
def compare(c,images):
    initial=fixture(c);wanted,calls,packets,payloads,count=reference(initial,c);machines=[]
    for label,words in images:
        m=Oracle(words,initial,c).run()
        assert m.calls==calls,('Calls',label,c,m.calls,calls)
        assert m.packets==packets,('112-byte requests',label,c)
        assert m.payloads==payloads,('40-byte payloads',label,c)
        assert public(m.memory)==public(wanted),('Public',label,c)
        assert m.allocs==count and m.r[29]==STACK+c.phase
        assert all(m.r[i]==m.before_r[i]for i in(*range(16,24),30))and m.f[20:]==m.before_f[20:]
        machines.append(m)
    assert all((m.memory,m.r,m.f,m.hi,m.lo)==(machines[0].memory,machines[0].r,machines[0].f,machines[0].hi,machines[0].lo)for m in machines)
    return machines
def corpus():
    for accumulator,failures,seed,phase,channel in itertools.product((-1.,0.,1.,1.25,2.,3.5),(0,0xFF,0xAA),range(3),(0,8),(0,1,255)):
        yield Case(accumulator=accumulator,failures=failures,seed=seed,phase=phase,channelRange=channel)
def main():
    target_packet.prepare()
    images=[('original',truth()),('raw',load()),('generic',load('selected-generic')),('generated',load('selected-generated'))];cases=0
    for c in corpus():compare(c,images);cases+=1
    words=truth();controls=[]
    for name,index,value,c in(('wrong-strict-boundary',words.index(0x4608E03C),0x4608E03E,Case(accumulator=1.,time=0.)),('wrong-request-kind',words.index(0x240F4403),0x240F4402,Case()),('wrong-parent-id',222,words[222]^1,Case(seed=1)),('wrong-payload-size',words.index(0x24060028),0x24060024,Case(seed=1))):
        bad=list(words);bad[index]=value
        try:compare(c,[(name,bad)])
        except(AssertionError,KeyError,TypeError):controls.append(name)
        else:raise AssertionError(('Ineffective semantic control',name))
    q=dict(function=r.FN,cases=cases,executions=cases*4,all112_request_and40_payload_bytes_checked=True,
      uninitialized14_request_bytes_physical_stack_addresses_preserved=True,strict_greater_than_one_and_repeated_emissions=True,
      full_byte_channel_range_and_unsigned_wrap_checked=True,allocation_failures_still_drain=True,
      all_saved_registers_and_SP_equal=True,all_guest_final_bytes_and_registers_equal_with_bounded_providers=True,
      effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-semantic-guest-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
