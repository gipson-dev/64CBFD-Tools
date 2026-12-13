"""Independent burst reference and full original/raw MIPS execution."""
from tools.tests.game_radial_burst_1514ab5c_match_qualify import *
from dataclasses import dataclass,replace
from tools.tests import game_interpolated_particle_emitter_150d1204_guest as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
import itertools
ENTRY=0x1514AB5C;RNG=0x150ADA20;FRNG=0x150ADA68;TABLE=0x151423D8;CREATE=0x15149550
bits,floating,u32=fp.bits,fp.floating,fp.u32
s16=lambda n:((n&65535)^32768)-32768
@dataclass(frozen=True)
class Case:
    count:int=3
    values:tuple=tuple(bits(x)for x in(1.25,-2.5,3.75,35.,.5,.25,2.,1.))
    minimum:int=16
    lifetime_range:int=16
    variant:int=0x81
    seed:int=0xFFFFFFFF
    mode:int=0
    phase:int=0
    fcsr:int=0

def arguments(c):
    x,y,z,radius,base,spread,drift,drift_range=c.values
    return(x,y,z,radius,c.count,base,spread,drift,drift_range,c.minimum,c.lifetime_range,c.variant)

def fixture(c):
    m={STACK+i:(i*17+0xA5)&255 for i in range(-1536,1024)}
    for i,v in enumerate(struct.unpack('>7I',POOL[:28])):put(m,0x800A57B0+4*i,v)
    return m

def packet(m,c):
    p=STACK+c.phase-72
    return bytes(m[p+i]for i in range(72))

def reply(c,t,n,args):
    if t==RNG:return u32(c.seed+0x9E3779B9*(n-1))
    if t==FRNG:return bits((0.,.125,.5,.875,1.,-.25)[(n-1)%6])
    if t==TABLE:return bits(((args[0]&255)-128)/128.)
    assert t==CREATE;return 0x50000+n*256

def mutate(m,c,p,n):
    if c.mode:
        put(m,p+4,bits(90.+n));m[p+0x2F]^=0x55
        put(m,p+0x40,bits(.125*n));put(m,p+0x20,0x1234+n,2)
        for i in(0x35,0x36,0x37,0x3C,0x3D,0x3E,0x3F):m[p+i]=(n*13+i)&255

def reference(initial,c):
    m=dict(initial);calls=[];packets=[];fcsr=c.fcsr;p=STACK+c.phase-72;counts={}
    def calc(a,b,op):
        nonlocal fcsr
        v,fl=fp.arithmetic(a,b,op,fcsr&3);fcsr=(fcsr&~0x3F000)|fl;return v
    def call(t,*args):
        args=tuple(map(u32,args));calls.append((t,args));counts[t]=counts.get(t,0)+1
        if t==CREATE:packets.append(bytes(m[p+i]for i in range(72)));mutate(m,c,p,counts[t])
        return reply(c,t,counts[t],args)
    if s16(c.count)>0:
        x,y,z,radius_range,base,spread,base_drift,drift_range=c.values
        for off,value,width in((0x20,0x6231,2),(0x22,0x1A4D,2),(0x26,0,1),(0x27,0,1),(0x28,0,1),(0x29,255,1),(0x2A,1,2),(0x2C,255,1),(0x2D,255,1),(0x2E,0,1),(0x2F,c.variant&255,1),(0x30,0,4),(0x34,15,1),(4,y,4),(0x38,0,4),(0x40,0x3D3851EC,4),(0x44,0x3F333333,4)):put(m,p+off,value,width)
        for _ in range(s16(c.count)):
            angle=call(RNG)&255;q=call(TABLE,(angle-64)&255);sample=call(TABLE,angle)
            radius=calc(call(FRNG),radius_range,2)
            scale=calc(calc(call(FRNG),spread,2),base,0)
            random_drift=call(FRNG)
            px=calc(calc(radius,q,2),x,0);pz=calc(calc(radius,sample,2),z,0)
            vx=calc(0x41B4CCCD,scale,2);vz=calc(0x415C9375,scale,2)
            drift=calc(calc(random_drift,drift_range,2),base_drift,0)
            ax=calc(0x4267E042,drift,2);ay=calc(0x422ADB23,drift,2);az=calc(0x42ED86A8,drift,2)
            for off,value in((0,px),(8,pz),(0xC,vx),(0x14,vz),(0x10,ax),(0x18,ay),(0x1C,az)):put(m,p+off,value)
            draw=call(RNG);divisor=u32(s16(c.lifetime_range)+1)
            if not divisor:return m,calls,packets,fcsr,'break7'
            put(m,p+0x24,draw%divisor+s16(c.minimum),2)
            call(CREATE,p,10,0,0,255,1)
    return m,calls,packets,fcsr,None

class Oracle(fp.Oracle):
    def __init__(self,words,c,entry=ENTRY,connected=None,memory=None,args=None):
        self.c=c
        FactoryOracle.__init__(self,words,fixture(c)if memory is None else memory,c,entry=entry,arguments=arguments(c)if args is None else args,connected=connected)
        self.f[12]=c.values[0];self.f[14]=c.values[1];self.initial=dict(self.memory);self.before_f=self.f[:];self.fcsr=c.fcsr;self.counts={};self.packets=[]
    def record_call(self,t):
        ns={RNG:0,FRNG:0,TABLE:1,CREATE:6,ENTRY:12}
        assert t in ns,hex(t)
        args=tuple(map(u32,self.arguments(ns[t])));self.calls.append((t,args));self.events.append(('CALL',t,args));self.counts[t]=self.counts.get(t,0)+1
        if t==CREATE:self.packets.append(bytes(self.memory[args[0]+i]for i in range(72)))
    def hook(self,t):
        args=self.calls[-1][1];value=reply(self.c,t,self.counts[t],args)
        if t==CREATE:mutate(self.memory,self.c,args[0],self.counts[t])
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xA5000000+r
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=u32(value)
        if t in(FRNG,TABLE):self.f[0]=value

def streams():return tuple(bound_blob(*payload(RAW,FN),BOUND)),struct.unpack('>144I',(O/'original-target.bin').read_bytes())

def check(ws,c):
    m=Oracle(ws,c).run();expected,calls,packets,fcsr,trap=reference(m.initial,c);assert trap is None
    assert m.calls==calls,(c,'calls',m.calls,calls)
    assert m.packets==packets,(c,'packets',[(j,[(i,a,b)for i,(a,b)in enumerate(zip(q,r))if a!=b])for j,(q,r)in enumerate(zip(m.packets,packets))if q!=r])
    assert m.fcsr==fcsr,(c,'FCSR',m.fcsr,fcsr)
    assert all(m.memory[a]==v for a,v in m.initial.items()if not STACK+c.phase-208<=a<STACK+c.phase+16),(c,'private stack/global canaries')
    assert m.r[16:24]==m.before[16:24]and m.r[28:]==m.before[28:]and m.f[20:]==m.before_f[20:]
    return m

def cases():
    for count,lim,minimum,mode,phase,rm in itertools.product((-32768,-1,0,1,2,4,0x10001),(-32768,-2,0,1,32767),(-32768,16,32767),(0,1),(0,8),range(4)):
        yield Case(count=count,lifetime_range=lim,minimum=minimum,mode=mode,phase=phase,fcsr=rm|0x54)
    for variant,seed in itertools.product(range(256),(0,0xFFFFFFFF)):
        yield Case(variant=variant,seed=seed,count=2,mode=variant&1)

def main():
    dest=O/'model-v12.json';assert not dest.exists();raw,truth=streams();count=0;visits=set()
    for c in cases():
        a,b=check(raw,c),check(truth,c)
        assert(a.memory,a.r,a.f,a.fcsr,a.hi,a.lo,a.calls,a.packets)==(b.memory,b.r,b.f,b.fcsr,b.hi,b.lo,b.calls,b.packets),(c,'raw/original')
        visits.update(b.visits);count+=1
    missed=[i for i in range(144)if ENTRY+4*i not in visits]
    row=dict(passed=True,cases=count,runs=count*2,raw_original_full_final_state_equal=True,independent_reference=True,reachable_words=144-len(missed),unexecuted_indices=missed,four_rounding_modes_and_sticky_flags=True,all72_guest_descriptor_bytes_compared=True,seven_unwritten_bytes_preserved=True,descriptor_provider_mutation_persists=True,callee_saved_GPR_FPR_and_stack_canaries=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
