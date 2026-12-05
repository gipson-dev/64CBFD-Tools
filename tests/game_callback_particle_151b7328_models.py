"""Independent constructor reference and full guest streams with callback mutations."""
from pathlib import Path
from dataclasses import dataclass
import itertools,json,struct,sys
from tools.experiments import game_callback_particle_151b7328_match as p
from tools.tests import game_callback_particle_151b7328_fp as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
ENTRY=p.ENTRY;RNG=p.SYMBOLS['func_150ADA20'];FRNG=p.SYMBOLS['func_150ADA68'];FACTORY=p.SYMBOLS['func_15147A80'];COPY=p.SYMBOLS['memcpy'];FREE=p.SYMBOLS['func_1516972C'];SUBMIT=p.SYMBOLS['func_15130280'];VECTOR=p.SYMBOLS['D_800A5480'];PALETTE=p.SYMBOLS['D_800AA460'];ADDEND=p.SYMBOLS['D_800AA480'];TABLE=p.SYMBOLS['D_8008FB90']
INPUT,RECORD,AUX,ALT,PARTICLE,MARK,OBJECT=0x30000,0x80000,0x90000,0x91000,0xa0000,0xb0000,0xb1000
U=lambda n:n&0xffffffff;bits=fp.bits
@dataclass(frozen=True)
class Case:
    index:int=0;size:int=8;priority:int=255;context:int=0x87654321;alloc:int=1;callback:int=1;particle:int=1;rng:tuple=(3,1,0);sample:int=0x3e99999a;seed:int=0;phase:int=0;mutation:int=0;fcsr:int=0;ghost:bool=False;payload:int=INPUT
def home(c):return STACK+c.phase
def packet(c):return home(c)-160
def request(c):return home(c)-28
def initial_header(c):return home(c)-44
def arguments(c):return c.payload,U(c.index),U(c.size),U(c.priority),U(c.context)
def data(m,a,n):return bytes(m[a+i]for i in range(n))
def public(m,c):return{a:v for a,v in m.items()if not home(c)-2048<=a<home(c)+1024}
def fixture(c,raw=False):
    m={home(c)+i:(i*17+c.seed*13+165)&255 for i in range(-2048,1024)}
    for a,n in((INPUT,96),(RECORD,192),(AUX,112),(ALT,112),(PARTICLE,128),(MARK,16),(OBJECT,96),(VECTOR,12),(PALETTE,16),(ADDEND,4),(TABLE,1024)):m.update({a+j:(j*29+c.seed*11+90)&255 for j in range(n)})
    for j in range(3):put(m,VECTOR+4*j,bits((j+1)*1.25))
    for j in range(4):put(m,PALETTE+4*j,0x12345600+j*17)
    for j in range(256):put(m,TABLE+4*j,0x16000000+4*j)
    put(m,ADDEND,bits(25.));put(m,MARK,0);put(m,home(c)+16,c.context)
    if raw:
        a=home(c)-184;b=a+4;x,y=data(m,a,4),data(m,b,4)
        for j in range(4):m[a+j]=y[j];m[b+j]=x[j]
    return m
def provider_csr(c,epoch):return(c.fcsr&0x800000)|((c.fcsr+epoch)&3)|((epoch&31)<<2)
def arity(t):return 2 if 0x16000000<=t<0x16000400 else {RNG:0,FRNG:0,FACTORY:11,COPY:3,FREE:1,SUBMIT:6}[t]
def snapshot(m,c,t,args,csr):
    source=data(m,args[0],28)if t==FACTORY else data(m,args[1],args[2])if t==COPY else data(m,args[0],112)if t==SUBMIT else b''
    return(public(m,c),source,csr)
def effect(m,c,t,epoch,args):
    put(m,MARK,read(m,MARK)+1)
    if t==FACTORY:
        if c.alloc:
            for j,b in enumerate(data(m,args[0],28)):m[RECORD+16+j]=b
            put(m,RECORD+0x98,AUX)
        value=RECORD if c.alloc else 0
    elif t==COPY:
        for j,b in enumerate(data(m,args[1],args[2])):m[args[0]+j]=b
        value=args[0]
    elif t==RNG:value=c.rng[0 if epoch==5 else 1 if epoch==7 else 2]
    elif t==FRNG:value=c.sample
    elif t==SUBMIT:
        if c.mutation&2:
            for j in range(112):m[args[0]+j]=(j*7+c.seed*11+49)&255
        value=PARTICLE if c.particle else 0
    elif t==FREE:put(m,RECORD,0xdeadbeef);value=0x76543210
    else:
        assert 0x16000000<=t<0x16000400
        for j in range(3):put(m,args[1]+4*j,bits(float(epoch+j)))
        if c.mutation&2:put(m,RECORD+0x98,ALT)
        value=U(c.callback)
    if c.mutation&1:
        for j in range(3):put(m,VECTOR+4*j,bits(float(epoch*10+j)));put(m,request(c)+4*j,bits(float(epoch*20+j)))
        for j in range(4):put(m,PALETTE+4*j,0xfedcba00+epoch*7+j)
        put(m,ADDEND,bits((epoch+1)/4))
    if c.ghost:
        if epoch==1:put(m,home(c)+4,0xabcd0000|((c.index+1)&255))
        if epoch in(5,7):put(m,home(c)+12,0xabcdef00+epoch);put(m,home(c)+16,0x13570000+epoch)
    return U(value)
def reference(initial,c):
    m=dict(initial);h=home(c);d=packet(c);r=request(c);v=initial_header(c);calls=[];obs=[];csr=c.fcsr
    for j,value in enumerate(arguments(c)):put(m,h+4*j,value)
    def call(t,args=()):
        nonlocal csr
        args=tuple(map(U,args));calls.append((t,args));obs.append(snapshot(m,c,t,args,csr));value=effect(m,c,t,len(calls),args);csr=provider_csr(c,len(calls));return value
    put(m,v,0);put(m,v+4,0);m[v+8]=m[h+7];m[r+21]=20
    for j in range(3):put(m,r+4*j,read(m,VECTOR+4*j))
    put(m,r+12,300,2);put(m,r+14,20,2);put(m,r+16,16);m[r+20]=2
    record=call(FACTORY,(r,U(read(m,h+8)+16),20,0,14,14,0,0,0,m[h+15],read(m,h+16)))
    if not record:return m,calls,obs,csr,record
    saved=read(m,record+0x98);call(COPY,(saved,v,12));put(m,saved+4,saved+16);call(COPY,(saved+16,read(m,h),read(m,h+8)))
    callback=read(m,TABLE+4*m[h+7]);value=call(callback,(record,record+16))
    if not value:call(FREE,(record,));return m,calls,obs,csr,0
    colors=tuple(read(m,PALETTE+4*j)for j in range(4));color=colors[call(RNG)&3];put(m,d+8,0x1303,2);put(m,d,0x200005);m[d+29]=color&255;put(m,d+4,0);put(m,d+10,300,2);put(m,d+12,0);put(m,d+16,0)
    for at in range(0x14,0x1d):m[d+at]=255
    sample=call(FRNG);extent,csr=fp.calc(2,sample,bits(800.),csr);extent,csr=fp.calc(0,extent,read(m,ADDEND),csr);put(m,d+0x2c,extent);put(m,d+0x28,extent)
    for j in range(3):put(m,d+0x30+4*j,read(m,r+4*j))
    for at in(0x3c,0x48):
        for j in range(3):put(m,d+at+4*j,read(m,VECTOR+4*j))
    put(m,d+30,1,2);put(m,d+32,255,2);put(m,d+34,1,2);put(m,d+84,0);put(m,d+36,bits(1.))
    first=(call(RNG)&1)*64;second=(call(RNG)&1)*128;put(m,d+88,first|second|0x4c000)
    for at,value in((96,6),(97,5),(98,255),(99,255),(100,255),(101,0),(102,255)):m[d+at]=value
    put(m,d+92,0);value=call(SUBMIT,(d,1,0,0,m[h+15],read(m,h+16)));put(m,saved,value)
    return m,calls,obs,csr,record
class Machine(FactoryOracle):
    def __init__(self,words,c,raw=False,memory=None,entry=ENTRY,args=None,connected=None):
        super().__init__(words,fixture(c,raw)if memory is None else memory,c,entry=entry,s=p.SYMBOLS,arguments=arguments(c)[:4]if args is None else args,connected=connected);self.c=c;self.raw=raw;self.fcsr=c.fcsr;self.condition=bool(c.fcsr&0x800000);self.observations=[];self.mapped_frames=[];self.provider_count=0;self.initial=dict(self.memory);self.before_f=self.f[:]
    def execute(self,w):
        op,fmt,ft,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and fmt==16 and fn in(0,2):self.f[fd],self.fcsr=fp.calc(fn,self.f[fs],self.f[ft],self.fcsr)
        else:super().execute(w)
        self.r[0]=0
    def frame(self):
        base=home(self.c)-256;return bytes(self.memory[base+(j+4 if j<76 else j-4)if self.raw and 72<=j<80 else base+j]for j in range(256))
    def record_call(self,t):
        if t==COPY:assert 0<=self.arguments(3)[2]<=96,(self.c,'copy extent',self.arguments(3),self.calls)
        args=tuple(map(U,self.arguments(arity(t))));self.calls.append((t,args));self.events.append(('CALL',t,args));self.observations.append(snapshot(self.memory,self.c,t,args,self.fcsr));self.mapped_frames.append(self.frame());self.provider_count+=1
    def hook(self,t):
        value=effect(self.memory,self.c,t,self.provider_count,self.calls[-1][1])
        for j in range(max(4,arity(t))):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j
        self.f[:20]=[0xa5000000+j for j in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=value;self.fcsr=provider_csr(self.c,self.provider_count);self.condition=bool(self.fcsr&0x800000)
        if t==FRNG:self.f[0]=value
def streams():
    out=[struct.unpack('>212I',(p.O/'original-target.bin').read_bytes())]
    for file in('selected-owner.o','selected-generated.o'):
        blob,refs=p.payload(p.O/file,p.FN);out.append(tuple(p.bound_blob(blob,refs,p.SYMBOLS)))
    return tuple(out)
def corpus():
    for j in range(256):yield Case(index=j,priority=j,context=U(j*0x87654321),size=(0,1,8,16,31)[j%5],rng=(j,j>>1,j>>2),seed=j&15,phase=(j&1)*8,mutation=j%4,fcsr=j%4,callback=(0,1,0x80000000,0xffffffff)[j%4],particle=j&1)
    for alloc,callback,parity,mutation,rm in itertools.product((0,1),(0,1),range(4),(0,3),range(4)):yield Case(alloc=alloc,callback=callback,rng=(parity,parity&1,parity>>1),mutation=mutation,fcsr=rm)
    for j in range(16):yield Case(index=j,ghost=True,mutation=j%4,phase=(j&1)*8,seed=j)
    for value,rm in itertools.product((0,0x80000000,1,0x80000001,0x3dcccccd,0x3e99999a,0x3f800000,0xbf800000,0x7f7fffff,0xff7fffff,0x7f800000,0x7fc12345),range(4)):yield Case(sample=value,fcsr=rm)
def check(w,c,raw=False):
    q=Machine(w,c,raw).run();m,calls,obs,csr,value=reference(q.initial,c);assert q.calls==calls and q.observations==obs,(c,'calls/snapshots');assert public(q.memory,c)==public(m,c),(c,'public memory')
    if c.alloc and c.callback:assert data(q.memory,packet(c),112)==data(m,packet(c),112),(c,'packet')
    assert q.r[2]==value and q.fcsr==csr and q.r[29]==home(c)and q.r[16:24]==q.before[16:24]and q.r[28:]==q.before[28:]and q.f[20:]==q.before_f[20:];return q
def main():
    fp.main();programs=streams();seen=[set(),set(),set()];count=0
    for c in corpus():
        ms=[check(w,c,raw=j==1)for j,w in enumerate(programs)]
        for j,q in enumerate(ms):seen[j]|=q.visits&set(range(ENTRY,ENTRY+848,4))
        a,b,n=ms;assert(a.calls,a.observations,a.mapped_frames,a.frame(),a.r[2],a.fcsr)==(b.calls,b.observations,b.mapped_frames,b.frame(),b.r[2],b.fcsr);assert(a.memory,a.r,a.f,a.fcsr,a.condition,a.hi,a.lo,a.trace,a.calls,a.observations)==(n.memory,n.r,n.f,n.fcsr,n.condition,n.hi,n.lo,n.trace,n.calls,n.observations);count+=1
    assert list(map(len,seen))==[212]*3
    row=dict(cases=count,executions=count*3,all_212_words_in_all_streams=True,full_28_byte_request_and_12_byte_header_and_112_byte_particle=True,initialized_particle_bytes=103,untouched_particle_bytes=9,all_256_callback_and_priority_bytes=True,allocation_failure_callback_failure_particle_null_and_success=True,rounding_modes=4,exposed_request_palette_vector_and_record_payload_mutations=True,guest_only_incoming_home_redirection=True,full_mapped_frames_at_calls_and_return_equal=True,normalized_every_physical_state_and_access_equal=True,source_installed=False,matching_credit=0)
    (p.O/'semantic-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
