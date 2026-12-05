"""Independent seven-word/ten-provider directional-particle contract and guest runs."""
from pathlib import Path
from dataclasses import dataclass
import itertools,json,struct,sys
from tools.experiments import game_directional_particle_150e03f8_match as p
from tools.tests import game_directional_particle_150e03f8_fp as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read

ENTRY=p.ENTRY;RNG=p.SYMBOLS['func_150ADA20'];FRNG=p.SYMBOLS['func_150ADA68']
VECTOR=p.SYMBOLS['func_15143794'];SUBMIT=p.SYMBOLS['func_151A26EC']
GLOBALS=tuple(p.SYMBOLS[n]for n in('D_800A0FBC','D_800BE9A8','D_800A0FC0','D_800A0FC4','D_800A0FC8','D_800A0FCC'))
OWNER,ALT,MARK=0x30000,0x31000,0x35000
U=lambda n:n&0xffffffff
bits=fp.bits
CELLS={84:96,96:104,104:88,88:92,92:84}

@dataclass(frozen=True)
class Case:
    rng:tuple=(1,32,25,200)
    samples:tuple=(0x3e800000,0x3f000000,0x3f400000,0x3e000000)
    coords:tuple=(0x3fa00000,0xc0200000,0x40700000)
    direction:tuple=(0x3f000000,0xbf800000,0x3fc00000)
    vector:tuple=(0x3e000000,0xbf000000,0x3f800000)
    globals:tuple=(0x40800000,0x3e800000,0x40a00000,0x40c00000,0x40e00000,0xc1000000)
    seed:int=0
    phase:int=0
    mutation:int=0
    fcsr:int=0
    ghost_homes:bool=False
    entry_csr:object=None
    submit_return:int=0xa5000002

def home(c):return STACK+c.phase
def data(m,a,n):return bytes(m[a+i]for i in range(n))
def arguments(c):return(0,0,c.coords[2],*c.direction,OWNER)
def public(m,c):return{a:v for a,v in m.items()if not home(c)-2048<=a<home(c)+1024}

def fixture(c,raw=False):
    m={home(c)+i:(i*17+c.seed*13+165)&255 for i in range(-2048,1024)}
    for a,n in((OWNER-16,96),(ALT-16,96),(MARK,16)):
        m.update({a+j:(j*29+c.seed*11+90)&255 for j in range(n)})
    for a in GLOBALS:
        for j in range(-4,8):m[a+j]=0xa5
    for a,value in zip(GLOBALS,c.globals):put(m,a,value)
    put(m,MARK,0)
    for a in(OWNER,ALT):m[a+1]=c.seed&255;m[a+12]=(255-c.seed)&255
    if raw:
        initial=dict(m);base=home(c)-144
        for a,b in CELLS.items():
            for j in range(4):m[base+a+j]=initial[base+b+j]
    return m

def provider_csr(c,ordinal):return(c.fcsr&0x800000)|((c.fcsr+ordinal)&3)|((ordinal&31)<<2)

def effect(m,c,t,ordinal,args,ri,fi,h):
    put(m,MARK,read(m,MARK)+1)
    if c.mutation&1:
        for j,a in enumerate(GLOBALS):put(m,a,bits((ordinal+j+1)/8))
    if c.mutation&2:
        for a in(OWNER,ALT):m[a+1]=(ordinal*17+c.seed)&255;m[a+12]=(ordinal*23+c.seed)&255
    if c.ghost_homes:
        if ordinal==4:
            put(m,h+12,bits(-2.25));put(m,h+16,bits(3.5));put(m,h+20,bits(-4.75))
        if ordinal==9:put(m,h+24,ALT)
    if t==VECTOR:
        for j,value in enumerate(c.vector):put(m,args[3]+4*j,value)
    elif t==SUBMIT and c.mutation&4:
        for number,ptr in enumerate(args[:3]):
            for j in range(12):m[ptr+j]=(number*41+j*7+c.seed)&255
    return U(c.rng[ri])if t==RNG else c.samples[fi]if t==FRNG else U(c.submit_return)if t==SUBMIT else 0xa5000002

def observation(m,c,t,args,csr,h):
    return(public(m,c),tuple(data(m,ptr,12)for ptr in args[:3])if t==SUBMIT else None,csr)

def reference(initial,c,values=None,entry_csr=None,h=None):
    h=home(c)if h is None else h;values=(*c.coords,*c.direction,OWNER)if values is None else values
    m=dict(initial);base=h-144;position,zero,velocity=base+132,base+108,base+120
    calls=[];obs=[];ri=fi=0;csr=c.fcsr if entry_csr is None else entry_csr
    put(m,h+8,values[2]);put(m,h+12,values[3])
    for j,value in enumerate(values[:3]):put(m,position+4*j,value)
    def call(t,args=()):
        nonlocal ri,fi,csr
        args=tuple(map(U,args));calls.append((t,args));obs.append(observation(m,c,t,args,csr,h))
        value=effect(m,c,t,len(calls),args,ri,fi,h)
        ri+=int(t==RNG);fi+=int(t==FRNG);csr=provider_csr(c,len(calls));return value
    def calc(fn,a,b):
        nonlocal csr
        value,csr=fp.calc(fn,a,b,csr);return value
    first,second=call(RNG),call(RNG)
    radius=calc(2,call(FRNG),read(m,GLOBALS[0]))
    angle=U((second%65)-32)
    call(VECTOR,(first&255,angle,radius,velocity))
    sample=call(FRNG);multiplier=read(m,GLOBALS[1])
    product=calc(2,sample,read(m,GLOBALS[2]));offset=read(m,GLOBALS[3])
    first_product=calc(2,read(m,h+12)^0x80000000,multiplier)
    speed=calc(0,product,offset)
    for j in range(3):put(m,zero+4*j,0)
    for j in range(3):
        negative=read(m,h+12+4*j)^0x80000000
        value=first_product if j==0 else calc(2,negative,multiplier);value=calc(2,value,speed)
        put(m,velocity+4*j,calc(0,read(m,velocity+4*j),value))
    sample0,sample1=call(FRNG),call(FRNG)
    integer0,integer1=call(RNG),call(RNG)
    scalar0=calc(2,sample0,read(m,GLOBALS[4]));scalar0=calc(0,scalar0,read(m,GLOBALS[5]))
    scalar1=calc(2,sample1,bits(200.));scalar1=calc(0,scalar1,bits(150.))
    owner=read(m,h+24)
    call(SUBMIT,(position,zero,velocity,0x3f7ca4e3,scalar0,scalar1,integer0%26+40,integer1%201+55,
                 30,20,0,0xffffffff,0x34,0x35,0x34,m[owner+12],m[owner+1]))
    return m,calls,obs,csr

class Machine(FactoryOracle):
    def __init__(self,words,c,raw=False,memory=None,entry=ENTRY,args=None,connected=None):
        super().__init__(words,fixture(c,raw)if memory is None else memory,c,entry=entry,s=p.SYMBOLS,
                         arguments=arguments(c)if args is None else args,connected=connected)
        self.c=c;self.raw=raw;self.fcsr=c.fcsr if c.entry_csr is None else c.entry_csr
        self.condition=bool(self.fcsr&0x800000);self.ri=0;self.fi=0;self.provider_count=0
        self.observations=[];self.mapped_frames=[];self.f[12],self.f[14]=c.coords[:2]
        self.initial=dict(self.memory);self.before_f=self.f[:]
    def execute(self,w):
        op,fmt,ft,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and fmt==16 and fn in(0,1,2,3,60,50):
            result,self.fcsr=fp.calc(fn,self.f[fs],self.f[ft],self.fcsr)
            if fn in(60,50):self.condition=bool(result)
            else:self.f[fd]=result
        elif op==17 and fmt==16 and fn==7:self.f[fd]=self.f[fs]^0x80000000
        else:super().execute(w)
        self.r[0]=0
    def frame(self):
        base=home(self.c)-144;inverse={v:k for k,v in CELLS.items()}
        return bytes(self.memory[base+inverse.get(j&~3,j&~3)+(j&3)]if self.raw else self.memory[base+j]for j in range(144))
    def record_call(self,t):
        assert t in(RNG,FRNG,VECTOR,SUBMIT),hex(t);n=17 if t==SUBMIT else 4 if t==VECTOR else 0
        args=tuple(map(U,self.arguments(n)));self.calls.append((t,args));self.events.append(('CALL',t,args))
        self.observations.append(observation(self.memory,self.c,t,args,self.fcsr,home(self.c)))
        self.mapped_frames.append(self.frame());self.provider_count+=1
    def hook(self,t):
        value=effect(self.memory,self.c,t,self.provider_count,self.calls[-1][1],self.ri,self.fi,home(self.c))
        self.ri+=int(t==RNG);self.fi+=int(t==FRNG)
        for j in range(17 if t==SUBMIT else 4):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j
        self.f[:20]=[0xa5000000+j for j in range(20)];self.hi,self.lo=0xa5000010,0xa5000011
        self.r[2]=U(value);self.fcsr=provider_csr(self.c,self.provider_count);self.condition=bool(self.fcsr&0x800000)
        if t==FRNG:self.f[0]=value

def streams():
    out=[struct.unpack('>128I',(p.O/'original-target.bin').read_bytes())]
    for name in('selected-owner.o','selected-generated.o'):
        blob,refs=p.payload(p.O/name,p.FN);out.append(tuple(p.bound_blob(blob,refs,p.SYMBOLS)))
    return tuple(out)

def corpus():
    values=(0,1,25,26,64,65,200,201,0x7fffffff,0x80000000,0xffffffff)
    for j in range(256):
        yield Case(rng=(j,values[j%11],values[j//11%11],values[j//7%11]),seed=j,phase=(j&1)*8,mutation=j%8,fcsr=j%4)
    for j,rm in itertools.product(range(11),range(4)):
        yield Case(rng=(values[j],values[j],values[j],values[j]),mutation=7,fcsr=rm,seed=j)
    for value,rm in itertools.product((0,0x80000000,1,0x80000001,0x3f800000,0xbf800000,0x7f7fffff,0xff7fffff,0x7f800000,0xff800000,0x7fc12345),range(4)):
        yield Case(samples=(value,)*4,direction=(value,1,0x80000000),vector=(value,0x3f000000,0x80000000),coords=(value,1,0x80000000),fcsr=rm)
    for j in range(16):yield Case(ghost_homes=True,mutation=j%8,phase=(j&1)*8,seed=j)

def check(words,c,raw=False):
    q=Machine(words,c,raw).run();m,calls,obs,csr=reference(q.initial,c)
    assert(q.calls,q.observations)==(calls,obs),(c,'calls or observations',[(i,a,b)for i,(a,b)in enumerate(zip(q.observations,obs))if a!=b][:1])
    assert public(q.memory,c)==public(m,c)and q.fcsr==csr,(c,'public state/FCSR')
    assert q.r[29]==home(c)and q.r[16:24]==q.before[16:24]and q.r[28:]==q.before[28:]and q.f[20:]==q.before_f[20:]
    return q

def main():
    fp.main();programs=streams();seen=[set(),set(),set()];count=0
    for c in corpus():
        states=[check(w,c,raw=i==1)for i,w in enumerate(programs)]
        for i,q in enumerate(states):seen[i]|=q.visits&set(range(ENTRY,ENTRY+512,4))
        a,b,n=states
        assert(a.calls,a.observations,a.mapped_frames,a.frame(),a.r,a.f,a.fcsr)==(b.calls,b.observations,b.mapped_frames,b.frame(),b.r,b.f,b.fcsr)
        assert(a.memory,a.r,a.f,a.fcsr,a.condition,a.hi,a.lo,a.trace,a.calls)==(n.memory,n.r,n.f,n.fcsr,n.condition,n.hi,n.lo,n.trace,n.calls)
        count+=1
    assert list(map(len,seen))==[128]*3
    row=dict(cases=count,executions=count*3,all_128_words_in_all_streams=True,rounding_modes=4,
             all_256_first_angles_and_unsigned_RNG_modulo_boundaries=True,all_17_submission_words_and_36_vector_bytes=True,
             full_owner_globals_and_mapped_private_frames_at_calls_and_return_equal=True,
             live_mutations_between_ten_ordered_providers=True,guest_only_incoming_direction_and_owner_home_mutation=True,
             normalized_literal_all_state_and_accesses_equal=True,providers_typed_opaque=True,
             masked_SSE_model_only=True,hardware_FP_traps_or_gameplay_acceptance_claimed=False,source_installed=False,matching_credit=0)
    (p.O/'semantic-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
