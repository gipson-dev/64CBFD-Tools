"""Complete-leaf and original 40-word matrix executions with independent model.

SSE masked binary32 is a test primitive, not R4300 NaN/trap emulation. Particle
submission is an opaque ten-word value/pointer interface. No private frame
mapping or floating operation reordering is applied to raw observations.
"""
from dataclasses import dataclass
from pathlib import Path
from tools.experiments import game_actor_corner_quad_1506e2cc_packet as target_packet
import itertools,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments.game_actor_corner_quad_1506e2cc_programs import streams, ENTRY, MATRIX, PARTICLES, SYMBOLS
from tools.tests import game_actor_corner_quad_1506e2cc_fp32 as fp32
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
U=lambda x:x&0xffffffff
bits=fp32.bits
ACTORS=(0x30000,0x31000);MATRICES=(0x60000,0x61000);MARK=0x50000;SLOT=SYMBOLS['D_800D154C'];PAGE=0x800c3e78
assert all(not STACK-4096<=p<STACK+4096 for p in(*ACTORS,*MATRICES,MARK,SLOT,PAGE))
@dataclass(frozen=True)
class Case:
    gate:int=1;effects:int=0;pattern:int=0;fcsr:int=0;phase:int=0;seed:int=0;connected:bool=False
def fixture(c):
    h=STACK+c.phase;m={h+i:(i*17+c.seed*13+165)&255 for i in range(-2048,256)}
    for p,n in[(a-16,844)for a in ACTORS]+[(p-16,96)for p in MATRICES]+[(MARK,16),(SLOT,4),(PAGE,1)]:m.update({p+i:(i*29+c.seed*11+90)&255 for i in range(n)})
    put(m,SLOT,ACTORS[0]);m[PAGE]=197
    vals=(0,0x80000000,1,0x80000001,0x007fffff,0x00800000,bits(1.),bits(-1.),bits(.1),0x7f7fffff)
    for j,a in enumerate(ACTORS):
        for at,v in((0x14,bits(10.+j)),(0x1c,bits(-30.-j)),(0x180,vals[c.pattern%len(vals)]),(0x14c,vals[(c.pattern+3)%len(vals)]),(0x1d4,MATRICES[j]if c.gate else 0)):put(m,a+at,v)
    for j,p in enumerate(MATRICES):
        for i in range(16):put(m,p+4*i,vals[(c.pattern+i+j)%len(vals)]if c.pattern>=4 else bits((i%5-2)*.25+j))
    return m
def public(m,c):
    h=STACK+c.phase;return{p:v for p,v in m.items()if not h-2048<=p<h+256}
def effects(m,c,n):
    if c.effects&1:put(m,SLOT,ACTORS[n&1])
    if c.effects&2:
        for j,a in enumerate(ACTORS):
            put(m,a+0x1d4,MATRICES[(n+j)&1]);put(m,a+0x180,bits(70.+n));put(m,a+0x14,bits(n*3.+j));put(m,a+0x1c,bits(-n*5.-j));put(m,a+0x14c,bits(n*.25+j))
        m[PAGE]=n
    if c.effects&4:put(m,MATRICES[n&1]+48,bits(n*.125))
def csr_effect(c,csr,n):return ((csr&~3)|((csr+n)&3))if c.effects&8 else csr
def calc(fn,a,b,csr):
    value,flags=fp32.operation(a,b,fn,csr&3)
    return value,csr if fn==7 else fp32.update_fcsr(csr,flags)
def transformed(m,a,csr):
    p,x,y,z=a[:4];out=[]
    for i in range(3):
        one,csr=calc(2,read(m,p+4*i),x,csr)
        two,csr=calc(2,read(m,p+16+4*i),y,csr)
        three,csr=calc(2,read(m,p+32+4*i),z,csr)
        one,csr=calc(0,one,two,csr);three,csr=calc(0,three,read(m,p+48+4*i),csr)
        value,csr=calc(0,one,three,csr);out.append(value)
    for p,v in zip(a[4:],out):put(m,p,v)
    return csr
def reference(initial,c,home=None):
    m=dict(initial);h=STACK+c.phase if home is None else home;frame=h-208;csr=c.fcsr;calls=[];observations=[]
    a=read(m,SLOT)
    if read(m,a+0x1d4):
        height=read(m,a+0x180)
        for i,(x,z)in enumerate(((100,100),(-100,100),(-100,-100),(100,-100))):
            a=(read(m,read(m,SLOT)+0x1d4),bits(float(x)),0,bits(float(z)),frame+204,frame+200,frame+196)
            calls.append((MATRIX,a));observations.append((m[PAGE],read(m,SLOT),csr))
            effects(m,c,i+1)
            # Opaque and connected paths share this separately written formula;
            # original helper executes the interleaved register implementation.
            csr=transformed(m,a,csr)
            if not c.connected:csr=csr_effect(c,csr,i+1)
            for k,v in enumerate((read(m,a[4]),height,read(m,a[6]))):put(m,frame+132+12*i+4*k,v)
        a=read(m,SLOT);scale,csr=calc(2,read(m,a+0x14c),bits(.5),csr)
        args=(frame+132,read(m,a+0x14),read(m,a+0x1c),5,scale,0,4,4,255,0)
        quad=tuple(read(m,args[0]+4*i)for i in range(12));calls.append((PARTICLES,args));observations.append((quad,m[PAGE],read(m,SLOT),csr))
        put(m,MARK,read(m,MARK)^sum(quad)&0xffffffff);put(m,args[0],quad[0]^1)
        csr=csr_effect(c,csr,5)
    return dict(public=public(m,c),calls=calls,observations=observations,fcsr=csr)
class Oracle(FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,connected=None,arguments=None):
        self.c=c;self.matrix_count=0;self.fp=[];self.call_observations=[]
        code={}if connected is None else dict(connected)
        if c.connected:code.update(zip(range(MATRIX,MATRIX+160,4),struct.unpack('>40I',(O/'func_150A7960-original.bin').read_bytes())))
        super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,arguments=(0x95,)if arguments is None else arguments,connected=code)
        self.fcsr=c.fcsr;self.condition=bool(c.fcsr&0x800000);self.initial=dict(self.memory);self.initial_gpr=self.r[:];self.initial_fpr=self.f[:]
    def execute(self,w):
        op,fmt,ft,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and fmt==16 and fn in(0,1,2,7):
            a,b=self.f[fs],self.f[ft];v,self.fcsr=calc(fn,a,b,self.fcsr);self.f[fd]=v
            self.fp.append((fn,a)if fn==7 else(fn,a,b));self.r[0]=0
        else:super().execute(w)
    def record_call(self,t):
        assert t in(MATRIX,PARTICLES,ENTRY,0x1506de84)
        a=tuple(map(U,self.arguments(7 if t==MATRIX else 10 if t==PARTICLES else 1)))
        self.calls.append((t,a));self.events.append(('CALL',t,a))
        if t==MATRIX:
            self.matrix_count+=1;self.call_observations.append((self.memory[PAGE],read(self.memory,SLOT),self.fcsr))
            if self.c.connected:effects(self.memory,self.c,self.matrix_count)
        elif t==PARTICLES:self.call_observations.append((tuple(read(self.memory,a[0]+4*i)for i in range(12)),self.memory[PAGE],read(self.memory,SLOT),self.fcsr))
    def hook(self,t):
        a=self.calls[-1][1]
        if t==MATRIX:
            assert not self.c.connected;effects(self.memory,self.c,self.matrix_count)
            self.fcsr=transformed(self.memory,a,self.fcsr);self.fcsr=csr_effect(self.c,self.fcsr,self.matrix_count)
        else:
            assert t==PARTICLES;quad=self.call_observations[-1][0]
            put(self.memory,MARK,read(self.memory,MARK)^sum(quad)&0xffffffff);put(self.memory,a[0],quad[0]^1);self.fcsr=csr_effect(self.c,self.fcsr,5)
        for j in range(4):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j+self.matrix_count*256
        self.f[:20]=[0x3f000000+j+self.matrix_count*31 for j in range(20)]
        self.hi=0xa5000010+self.matrix_count;self.lo=0xa5000011+self.matrix_count;self.condition=bool(self.fcsr&0x800000)
def state(m):return(m.r,m.f,m.fcsr,m.condition,m.hi,m.lo,m.calls,m.call_observations,m.fp)
def check(words,c):
    m=Oracle(words,c).run();want=reference(m.initial,c)
    assert public(m.memory,c)==want['public'],(c,'public',[(hex(p),v,want['public'].get(p))for p,v in public(m.memory,c).items()if v!=want['public'].get(p)],m.call_observations,want['observations'])
    assert m.calls==want['calls'],(c,'calls',m.calls,want['calls'])
    assert m.call_observations==want['observations'],(c,'observations',m.call_observations,want['observations'])
    assert m.fcsr==want['fcsr'],(c,'FCSR',hex(m.fcsr),hex(want['fcsr']))
    assert all(m.r[i]==m.initial_gpr[i]for i in(*range(16,24),26,27,28,29,30,31))and m.f[20:]==m.initial_fpr[20:]
    return m
def cases():
    for i,(connected,gate,rm,effect,pattern)in enumerate(itertools.product((False,True),(0,1),range(4),(0,1,2,3,4,7,8,15),range(10))):
        yield Case(connected=connected,gate=gate,fcsr=rm,effects=effect,pattern=pattern,seed=i%7,phase=8*(i&1))
def main():
    target_packet.prepare()
    fp32.prepare();programs=streams();covered=set();helper=set();count=0
    for c in cases():
        ms=[check(w,c)for w in programs]
        assert state(ms[0])==state(ms[1]),(c,'raw complete state')
        assert ms[0].memory==ms[1].memory,(c,'raw same physical final memory')
        assert state(ms[0])==state(ms[2])and ms[0].memory==ms[2].memory and ms[0].trace==ms[2].trace,(c,'normalized literal state')
        covered|={p for p in ms[0].visits if ENTRY<=p<ENTRY+416};helper|={p for p in ms[0].visits if MATRIX<=p<MATRIX+160};count+=1
    assert covered==set(range(ENTRY,ENTRY+416,4))and helper==set(range(MATRIX,MATRIX+160,4))
    q=dict(cases=count,executions=count*3,streams=3,rounding_modes=4,all104_leaf_and40_original_matrix_words_executed=True,
      independent_model_checks_public_memory_callbacks_quad_order_cached_height_fresh_actor_matrix_and_scale=True,
      raw_complete_final_memory_and_registers_equal=True,raw_physical_access_prefix_order_equal_claimed=False,
      normalized_literal_memory_registers_and_ordered_accesses_equal=True,particle_implementation_executed=False,
      R4300_hardware_NaN_or_trap_acceptance_claimed=False,matching_credit=0)
    (O/'guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
