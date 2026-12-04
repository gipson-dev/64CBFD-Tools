"""Independent full quad/effect contract, original matrix and mutable callbacks."""
from dataclasses import dataclass,replace
from functools import lru_cache
import itertools,json,struct
from tools.experiments import game_actor_corner_burst_1506e0ec_match as p
from tools.tests.game_actor_corner_burst_1506e0ec_programs import streams,ENTRY,MATRIX,BURST,PARTICLES
from tools.tests import game_actor_corner_quad_1506e2cc_reference as old
from tools.tests import game_actor_corner_quad_1506e2cc_fp32 as fp32
put,read,STACK,bits=old.put,old.read,old.STACK,fp32.bits
ACTORS,MATRICES,MARK,SLOT,PAGE=old.ACTORS,old.MATRICES,old.MARK,old.SLOT,old.PAGE
COEFFICIENTS=(0x80099d98,0x80099d9c)
VALUES=(0,0x80000000,1,0x80000001,0x3e5b6db7,0xbf000000,0x7f800000,0xff800000,0x7fc12345,0x7fa12345)
@dataclass(frozen=True)
class Case(old.Case):neg_clear:bool=False

def prepare():
    source=p.TOOLROOT/'tests/fixtures/game_actor_corner_quad_1506e2cc_f32_sse.c';assert p.sha(source)==json.loads((p.TOOLROOT/'experiments/game_actor_corner_burst_1506e0ec_manifest.json').read_bytes())['fixture_files'][source.relative_to(p.TOOLROOT).as_posix()]
    if fp32._library is None:
        fp32.O=p.O/'fp-backend';fp32.O.mkdir(exist_ok=True);dst=fp32.O/'f32_sse.c'
        if dst.exists():assert dst.read_bytes()==source.read_bytes()
        else:dst.write_bytes(source.read_bytes())
        receipt=fp32.O/'native64/backend.json';library=fp32.O/'native64/fp32.so'
        if receipt.exists():
            record=json.loads(receipt.read_bytes());assert record['source_sha256']==p.sha(dst)and record['library_sha256']==p.sha(library)
            fp32._library=fp32.ctypes.CDLL(str(library));fp32._library.f32_operation.argtypes=[fp32.ctypes.c_uint32]*4;fp32._library.f32_operation.restype=fp32.ctypes.c_uint64
        else:fp32.prepare()
    rompath=p.R/'conker/conker.us.bin';assert p.sha(rompath)==json.loads((p.B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin'];rom=rompath.read_bytes()
    for name,entry,count in(('matrix',MATRIX,40),('parent',0x1506de84,154),('byte-bridge',0x1507b884,28),('word-bridge',0x15071d38,16)):
        off=entry-0x15000000+0x2d4b0;data=rom[off:off+4*count];dst=p.O/('original-'+name+'.bin')
        if dst.exists():assert dst.read_bytes()==data
        else:dst.write_bytes(data)

def fixture(c):
    m=old.fixture(c)
    for i,address in enumerate(COEFFICIENTS):put(m,address,VALUES[(c.pattern+3*i)%len(VALUES)])
    return m
public=old.public
def effects(m,c,n):
    if c.effects&1:put(m,SLOT,ACTORS[(n//2+c.seed)&1])
    if c.effects&2:
        for j,a in enumerate(ACTORS):
            put(m,a+0x1d4,MATRICES[((n+1)//2+j)&1]);put(m,a+0x180,bits(70.+n));put(m,a+0x14,bits(n*3.+j));put(m,a+0x1c,bits(-n*5.-j));put(m,a+0x14c,bits(n*.25+j))
        for i,address in enumerate(COEFFICIENTS):put(m,address,VALUES[(c.pattern+n+5*i)%len(VALUES)])
        m[PAGE]=n
    if c.effects&4:put(m,MATRICES[n&1]+48,bits(n*.125))
def reference(initial,c,home=None):
    m=dict(initial);h=STACK+c.phase if home is None else home;frame=h-224;csr=c.fcsr;calls=[];observations=[]
    actor=read(m,SLOT)
    if read(m,actor+0x1d4):
        height=read(m,actor+0x180);coefficients=tuple(read(m,a)for a in COEFFICIENTS)
        for i,(x,z)in enumerate(((270,270),(-270,270),(-270,-270),(270,-270))):
            args=(read(m,read(m,SLOT)+0x1d4),bits(float(x)),0,bits(float(z)),frame+220,frame+216,frame+212)
            calls.append((MATRIX,args));observations.append((m[PAGE],read(m,SLOT),csr));effects(m,c,2*i+1)
            csr=old.transformed(m,args,csr)
            if not c.connected:csr=old.csr_effect(c,csr,2*i+1)
            for k,value in enumerate((read(m,args[4]),height,read(m,args[6]))):put(m,frame+148+12*i+4*k,value)
            burst=(read(m,args[4]),read(m,args[5]),read(m,args[6]),30,20,7,coefficients[1],coefficients[0]);calls.append((BURST,burst));observations.append((m[PAGE],read(m,SLOT),csr));effects(m,c,2*i+2)
            for j,address in enumerate(args[4:]):put(m,address,0x3f000000+(2*i+2)*16+j)
            csr=old.csr_effect(c,csr,2*i+2)
            if i<3 and c.neg_clear:csr&=~0x3f000
        actor=read(m,SLOT);args=(frame+148,read(m,actor+0x14),read(m,actor+0x1c),4,read(m,actor+0x14c),0,4,4,255,0)
        quad=tuple(read(m,args[0]+4*i)for i in range(12));calls.append((PARTICLES,args));observations.append((quad,m[PAGE],actor,csr));put(m,MARK,read(m,MARK)^sum(quad)&0xffffffff);put(m,args[0],quad[0]^1);csr=old.csr_effect(c,csr,9)
    return dict(public=public(m,c),calls=calls,observations=observations,fcsr=csr)

@lru_cache(None)
def matrix_words():return tuple(struct.unpack('>40I',(p.O/'original-matrix.bin').read_bytes()))
class Oracle(old.Oracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,connected=None,arguments=None):
        code={}if connected is None else dict(connected)
        if c.connected:code.update(zip(range(MATRIX,MATRIX+160,4),matrix_words()))
        # Suppress the older target's private helper-file read; use the new bank's
        # ROM-qualified matrix words, while reusing the stable machine backend.
        super().__init__(words,replace(c,connected=False),memory=fixture(c)if memory is None else memory,entry=entry,connected=code,arguments=arguments)
        self.c=self.case=c;self.negations=0;self.ordinal=0;self.exposed_outputs=()
    def execute(self,word):
        if word>>26==17 and word>>21&31==16 and word&63==7:
            fs,fd=word>>11&31,word>>6&31;assert self.f[fs]==bits(270.);self.f[fd]=bits(-270.);self.negations+=1
            if self.c.neg_clear:self.fcsr&=~0x3f000
            self.r[0]=0;return
        super().execute(word)
    def record_call(self,target):
        if target in(ENTRY,0x1506de84):
            args=()if target==ENTRY else tuple(self.arguments(1));self.calls.append((target,args));self.events.append(('CALL',target,args));return
        assert target in(MATRIX,BURST,PARTICLES),hex(target)
        count=7 if target==MATRIX else 8 if target==BURST else 10;args=tuple(self.arguments(count))
        if target==BURST:args=(self.f[12],self.f[14],*args[2:])
        self.calls.append((target,args));self.events.append(('CALL',target,args));self.ordinal+=1
        if target==MATRIX:
            self.matrix_count+=1;self.exposed_outputs=args[4:];self.call_observations.append((self.memory[PAGE],read(self.memory,SLOT),self.fcsr))
            if self.c.connected:effects(self.memory,self.c,self.ordinal)
        elif target==BURST:self.call_observations.append((self.memory[PAGE],read(self.memory,SLOT),self.fcsr))
        else:self.call_observations.append((tuple(read(self.memory,args[0]+4*i)for i in range(12)),self.memory[PAGE],read(self.memory,SLOT),self.fcsr))
    def hook(self,target):
        args=self.calls[-1][1];n=self.ordinal
        if target==MATRIX:
            assert not self.c.connected;effects(self.memory,self.c,n);self.fcsr=old.transformed(self.memory,args,self.fcsr);self.fcsr=old.csr_effect(self.c,self.fcsr,n)
        elif target==BURST:
            effects(self.memory,self.c,n)
            for i,address in enumerate(self.exposed_outputs):put(self.memory,address,0x3f000000+n*16+i)
            self.fcsr=old.csr_effect(self.c,self.fcsr,n)
        else:
            assert target==PARTICLES;quad=self.call_observations[-1][0];put(self.memory,MARK,read(self.memory,MARK)^sum(quad)&0xffffffff);put(self.memory,args[0],quad[0]^1);self.fcsr=old.csr_effect(self.c,self.fcsr,n)
        for j in range(4):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j+n*256
        self.f[:20]=[0x3f000000+j+n*31 for j in range(20)];self.hi=0xa5000010+n;self.lo=0xa5000011+n;self.condition=bool(self.fcsr&0x800000)

def state(m):return(m.r,m.f,m.fcsr,m.condition,m.hi,m.lo,m.calls,m.call_observations,m.fp)
def check(words,c):
    m=Oracle(words,c).run();want=reference(m.initial,c)
    assert public(m.memory,c)==want['public'],(c,'public')
    assert m.calls==want['calls'],(c,'calls',m.calls,want['calls'])
    assert m.call_observations==want['observations'],(c,'observations',m.call_observations,want['observations'])
    assert m.fcsr==want['fcsr'],(c,'FCSR',hex(m.fcsr),hex(want['fcsr']))
    assert all(m.r[i]==m.initial_gpr[i]for i in(*range(16,24),26,27,28,29,30,31))and m.f[20:]==m.initial_fpr[20:]
    return m
def cases():
    for i,(connected,gate,rm,effect,pattern,neg)in enumerate(itertools.product((False,True),(0,1),range(4),(0,1,2,3,4,7,8,15),range(10),(False,True))):yield Case(connected=connected,gate=gate,fcsr=rm,effects=effect,pattern=pattern,seed=i%7,phase=8*(i&1),neg_clear=neg)
def main():
    prepare();programs=streams();covered=set();helper=set();count=0
    for c in cases():
        machines=[check(w,c)for w in programs]
        assert state(machines[0])==state(machines[1])==state(machines[2]),(c,'complete final state')
        assert machines[0].memory==machines[1].memory==machines[2].memory,(c,'physical final RAM')
        assert machines[0].trace==machines[2].trace,(c,'normalized literal trace')
        covered|={v for v in machines[0].visits if ENTRY<=v<ENTRY+480};helper|={v for v in machines[0].visits if MATRIX<=v<MATRIX+160};count+=1
    assert len(covered)==120 and len(helper)==40
    record=dict(cases=count,executions=count*3,all120_leaf_and40_original_matrix_words_reached=True,all4_corners_and9_helper_calls=True,arbitrary_callback_public_and_retained_output_mutations=True,captured_height_and_effect_coefficients_fresh_actor_matrix_origin_scale=True,raw_complete_physical_memory_registers_and_modeled_FCSR_equal=True,normalized_literal_trace_equal=True,rounding_modes=4,finite_NEG_status_models=2,hardware_NaN_traps_timing_and_raw_fault_prefix_parity_not_claimed=True,source_installed=False,matching_credit=0)
    (p.O/'guest-qualification.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record),flush=True)
if __name__=='__main__':main()
