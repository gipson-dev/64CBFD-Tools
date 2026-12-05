"""Independent 112-byte descriptor contract, helper order and complete guest streams."""
from pathlib import Path
from dataclasses import dataclass
import itertools,json,struct,sys
from tools.experiments import game_particle_packet_151b7144_match as p
from tools.tests import game_particle_packet_151b7144_fp as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
ENTRY=p.ENTRY;RNG=p.SYMBOLS['func_150ADA20'];FRNG=p.SYMBOLS['func_150ADA68'];FACTORY=p.SYMBOLS['func_15130280'];SCALE=p.SYMBOLS['D_800AA47C'];POINT,ALT,MARK,OUTPUT=0x30000,0x31000,0x35000,0x50000;U=lambda n:n&0xffffffff;bits=fp.bits;HOLES=(*range(0x5c,0x60),*range(0x66,0x70))
@dataclass(frozen=True)
class Case:
    rng:tuple=(1,0,0xffffffff,0x80000000);sample:int=0x3e99999a;mode:int=255;extra:int=0x87654321;seed:int=0;phase:int=0;mutation:int=0;fcsr:int=0;ghost_homes:bool=False;outcome:int=1;coords:tuple=(0x3fa00000,0xc0200000,0x40700000);point:int=POINT;scale:int=0x3e800000
def home(c):return STACK+c.phase
def packet(c):return home(c)-112
def arguments(c):return c.point,U(c.mode),U(c.extra)
def data(m,a,n):return bytes(m[a+i]for i in range(n))
def public(m,c):return{a:v for a,v in m.items()if not home(c)-2048<=a<home(c)+1024}
def fixture(c,raw=False):
    m={home(c)+i:(i*17+c.seed*13+165)&255 for i in range(-2048,1024)}
    for a,n in((POINT,32),(ALT,32),(MARK,16),(OUTPUT,192),(SCALE,4)):m.update({a+j:(j*29+c.seed*11+90)&255 for j in range(n)})
    for a in(POINT,ALT):
        for j,v in enumerate(c.coords):put(m,a+20+4*j,v)
    put(m,MARK,0);put(m,SCALE,c.scale)
    if raw:
        a=home(c)-152+32;b=a+4;x,y=data(m,a,4),data(m,b,4)
        for j in range(4):m[a+j]=y[j];m[b+j]=x[j]
    return m
def provider_csr(c,epoch):return(c.fcsr&0x800000)|((c.fcsr+epoch)&3)|((epoch&31)<<2)
def effect(m,c,t,ordinal,args):
    put(m,MARK,read(m,MARK)+1)
    if c.mutation&1:
        for a in(POINT,ALT):
            for j in range(3):put(m,a+20+4*j,bits(float(ordinal*10+j+.25)))
        put(m,SCALE,bits((ordinal+1)/4))
    if c.ghost_homes:
        if ordinal==1:put(m,home(c),ALT)
        if ordinal in(3,4):put(m,home(c)+4,0xabcd0000+ordinal*0x11);put(m,home(c)+8,0xfedcba00+ordinal)
    if t==FACTORY:
        if c.mutation&2:
            for j in range(112):m[args[0]+j]=(j*7+c.seed*11+49)&255
        return OUTPUT if c.outcome else 0
    return c.sample if t==FRNG else c.rng[ordinal-1]
def observation(m,c,t,args,csr):return(public(m,c),data(m,args[0],112)if t==FACTORY else b'',data(m,home(c),12),csr)
def reference(initial,c):
    m=dict(initial);d=packet(c);calls=[];observations=[];csr=c.fcsr
    for j,v in enumerate(arguments(c)):put(m,home(c)+4*j,v)
    def call(t,args=()):
        nonlocal csr
        args=tuple(map(U,args));calls.append((t,args));observations.append(observation(m,c,t,args,csr));value=effect(m,c,t,len(calls),args);csr=provider_csr(c,len(calls));return value
    m[d+0x1d]=41;put(m,d+8,0xe03,2);put(m,d,0x200005);put(m,d+4,0);put(m,d+12,0);put(m,d+16,0);put(m,d+30,18,2);put(m,d+32,14,2)
    first=(call(RNG)&1)*64;second=(call(RNG)&1)*128;put(m,d+0x58,0x1ce01|first|second)
    for at,v in((0x60,3),(0x61,3),(0x62,255),(0x63,255),(0x64,255),(0x65,0)):m[d+at]=v
    put(m,d+0x22,40,2)
    for at,v in enumerate((221,211,205,255,87,85,90),0x14):m[d+at]=v
    m[d+0x1c]=255;put(m,d+0x54,0);put(m,d+0x24,read(m,SCALE));actor=read(m,home(c))
    for j in range(3):put(m,d+0x30+4*j,read(m,actor+20+4*j))
    for at in(0x3c,0x40,0x44):put(m,d+at,0)
    m[d+0x1b]=call(RNG)%56+200;put(m,d+10,call(RNG)%10+30,2);sample=call(FRNG);extent,csr=fp.calc(2,sample,bits(50.),csr);extent,csr=fp.calc(0,extent,bits(89.),csr)
    for at in(0x48,0x4c):put(m,d+at,0)
    put(m,d+0x28,extent);put(m,d+0x2c,extent);put(m,d+0x50,0);value=call(FACTORY,(d,1,0,0,m[home(c)+7],read(m,home(c)+8)))
    return m,calls,observations,csr,value
class Machine(FactoryOracle):
    def __init__(self,words,c,raw=False,memory=None,entry=ENTRY,args=None,connected=None):
        super().__init__(words,fixture(c,raw)if memory is None else memory,c,entry=entry,s=p.SYMBOLS,arguments=arguments(c)if args is None else args,connected=connected);self.c=c;self.raw=raw;self.fcsr=c.fcsr;self.condition=bool(c.fcsr&0x800000);self.observations=[];self.mapped_frames=[];self.provider_count=0;self.initial=dict(self.memory);self.before_f=self.f[:]
    def execute(self,w):
        op,fmt,ft,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and fmt==16 and fn in(0,2):self.f[fd],self.fcsr=fp.calc(fn,self.f[fs],self.f[ft],self.fcsr)
        else:super().execute(w)
        self.r[0]=0
    def frame(self):
        base=home(self.c)-152;return bytes(self.memory[base+(j+4 if j<36 else j-4)if self.raw and 32<=j<40 else base+j]for j in range(152))
    def record_call(self,t):
        assert t in(RNG,FRNG,FACTORY),hex(t);args=tuple(map(U,self.arguments(6 if t==FACTORY else 0)));self.calls.append((t,args));self.events.append(('CALL',t,args));self.observations.append(observation(self.memory,self.c,t,args,self.fcsr));self.mapped_frames.append(self.frame());self.provider_count+=1
    def hook(self,t):
        value=effect(self.memory,self.c,t,self.provider_count,self.calls[-1][1])
        for j in range(6 if t==FACTORY else 4):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j
        self.f[:20]=[0xa5000000+j for j in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(value);self.fcsr=provider_csr(self.c,self.provider_count);self.condition=bool(self.fcsr&0x800000)
        if t==FRNG:self.f[0]=value
def streams():
    out=[struct.unpack('>121I',(p.O/'original-target.bin').read_bytes())]
    for file in('selected-owner.o','selected-generated.o'):
        blob,refs=p.payload(p.O/file,p.FN);out.append(tuple(p.bound_blob(blob,refs,p.SYMBOLS)))
    return tuple(out)
def corpus():
    values=(0,1,9,10,55,56,0x7fffffff,0x80000000,0xffffffff)
    for j in range(256):yield Case(rng=(j,j>>1,values[j%9],values[j//9%9]),mode=j,extra=U(j*0x87654321),seed=j&15,phase=(j&1)*8,mutation=j%4,fcsr=j%4,outcome=j&1)
    for value,parity,mutation,rm in itertools.product(values,range(4),(0,3),range(4)):yield Case(rng=(parity&1,(parity>>1)&1,value,value),mutation=mutation,fcsr=rm)
    for j in range(16):yield Case(ghost_homes=True,mutation=j%4,phase=(j&1)*8,seed=j)
    for value,rm in itertools.product((0,0x80000000,1,0x80000001,0x3dcccccd,0x3e99999a,0x3f800000,0xbf800000,0x7f7fffff,0xff7fffff,0x7f800000,0x7fc12345),range(4)):yield Case(sample=value,coords=(value,0x80000000,1),fcsr=rm)
def check(w,c,raw=False):
    q=Machine(w,c,raw).run();m,calls,obs,csr,value=reference(q.initial,c);assert q.calls==calls and q.observations==obs,(c,'calls/snapshots');assert public(q.memory,c)==public(m,c)and data(q.memory,packet(c),112)==data(m,packet(c),112),(c,'memory');assert q.fcsr==csr and q.r[29]==home(c)and q.r[16:24]==q.before[16:24]and q.r[28:]==q.before[28:]and q.f[20:]==q.before_f[20:];return q
def main():
    fp.main();programs=streams();seen=[set(),set(),set()];count=0
    for c in corpus():
        ms=[check(w,c,raw=j==1)for j,w in enumerate(programs)]
        for j,q in enumerate(ms):seen[j]|=q.visits&set(range(ENTRY,ENTRY+484,4))
        a,b,n=ms;assert(a.calls,a.observations,a.mapped_frames,a.frame(),a.r,a.f,a.fcsr)==(b.calls,b.observations,b.mapped_frames,b.frame(),b.r,b.f,b.fcsr);assert(a.memory,a.r,a.f,a.fcsr,a.condition,a.hi,a.lo,a.trace,a.calls,a.observations)==(n.memory,n.r,n.f,n.fcsr,n.condition,n.hi,n.lo,n.trace,n.calls,n.observations);count+=1
    assert list(map(len,seen))==[121]*3
    row=dict(cases=count,executions=count*3,all_121_words_in_all_streams=True,full_112_byte_packet=True,initialized_packet_bytes=98,untouched_stack_packet_bytes=14,all_256_priority_bytes=True,all_integer_parity_pairs_and_modulo_boundaries=True,rounding_modes=4,live_actor_and_scale_mutations_between_providers=True,guest_only_incoming_home_redirection=True,full_mapped_frames_at_calls_and_return_equal=True,normalized_every_physical_state_and_access_equal=True,three_services_typed_opaque=True,void_caller_interface_and_six_word_factory_call=True,raw_physical_private_fault_order_or_hardware_FP_acceptance_claimed=False,source_installed=False,matching_credit=0);(p.O/'semantic-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
