"""Independent selected-matrix model, exact guest stream and original helper."""
from dataclasses import dataclass,replace
from functools import lru_cache
import itertools,json,struct
from tools.experiments import game_actor_matrix_effect_150afe64_match as p
from tools.tests import game_actor_corner_quad_1506e2cc_reference as old
from tools.tests import game_actor_corner_quad_1506e2cc_fp32 as fp32
ENTRY=p.ENTRY;MATRIX=0x150a7960;FACTORY=0x150e1ab0;ATTACHED=0x150e2db4
put,read,STACK,bits=old.put,old.read,old.STACK,fp32.bits
ACTORS,MATRICES,MARK,SLOT,PAGE=old.ACTORS,old.MATRICES,old.MARK,old.SLOT,old.PAGE
@dataclass(frozen=True)
class Case(old.Case):selector:int=0;opaque_native:bool=False
OPAQUE_VALUES=(0,0x80000000,1,0x80000001,0x3e5b6db7,0xbf000000,0x7f800000,0xff800000,0x7fc12345,0x7fc56789)
def prepare():
    source=p.TOOLROOT/'tests/fixtures/game_actor_corner_quad_1506e2cc_f32_sse.c';assert p.sha(source)==json.loads((p.TOOLROOT/'experiments/game_actor_matrix_effect_150afe64_manifest.json').read_bytes())['fixture_files'][source.relative_to(p.TOOLROOT).as_posix()]
    if fp32._library is None:
        fp32.O=p.O/'fp-backend';fp32.O.mkdir(exist_ok=True);dst=fp32.O/'f32_sse.c'
        if dst.exists():assert dst.read_bytes()==source.read_bytes()
        else:dst.write_bytes(source.read_bytes())
        receipt=fp32.O/'native64/backend.json';library=fp32.O/'native64/fp32.so'
        if receipt.exists():
            record=json.loads(receipt.read_bytes());assert record['source_sha256']==p.sha(dst)and record['library_sha256']==p.sha(library);fp32._library=fp32.ctypes.CDLL(str(library));fp32._library.f32_operation.argtypes=[fp32.ctypes.c_uint32]*4;fp32._library.f32_operation.restype=fp32.ctypes.c_uint64
        else:fp32.prepare()
    rom=p.R/'conker/conker.us.bin';assert p.sha(rom)==json.loads((p.B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin'];blob=rom.read_bytes()
    for name,entry,count in(('matrix',MATRIX,40),('parent',0x1506de84,154),('byte-bridge',0x1507b884,28),('word-bridge',0x15071d38,16)):
        at=entry-0x15000000+0x2d4b0;dst=p.O/('original-'+name+'.bin');data=blob[at:at+count*4]
        if dst.exists():assert dst.read_bytes()==data
        else:dst.write_bytes(data)
def streams():
    original=list(struct.unpack('>118I',(p.O/'original-target.bin').read_bytes()));blob,refs=p.payload(p.O/'selected-owner.o',p.FN);raw=p.bound_blob(blob,refs,{n:int(n.rsplit('_',1)[1],16)for rr in refs.values()for _,n in rr});assert raw==original;return original,raw
def fixture(c):
    m=old.fixture(c);values=(0,0x80000000,1,0x80000001,0x3e5b6db7,0xbf000000,0x7f800000,0xff800000,0x7fc12345,0x7fa12345)
    for j,base in enumerate(MATRICES):
        for i in range(64):put(m,base+4*i,values[(c.pattern+i+j)%10]if c.pattern>=4 else bits((i%5-2)*.25+j+(i//16)*.5))
    for j,actor in enumerate(ACTORS):m[actor+0x3b]=197+17*j
    return m
public=old.public
def effects(m,c,n,outputs=()):
    if c.effects&1:put(m,SLOT,ACTORS[n&1])
    if c.effects&2:
        for j,actor in enumerate(ACTORS):put(m,actor+0x1d4,MATRICES[(n+j)&1]);m[actor+0x3b]=(n*37+j*71)&255
        m[PAGE]=n
    if c.effects&4:
        for base in MATRICES:
            for slot in range(4):put(m,base+slot*64+48,bits(n*.125+slot))
    if c.effects&8:
        for i,address in enumerate(outputs):put(m,address,0x3f000000+n*16+i)
def reference(initial,c,home=None):
    m=dict(initial);h=STACK+c.phase if home is None else home;frame=h-168;csr=c.fcsr;calls=[];observations=[];outputs=[];actor=read(m,SLOT);base=read(m,actor+0x1d4)
    if base:
        slot=3 if c.selector==0 else 2;matrix=base+slot*64
        for n,(x,y,z)in enumerate(((164,160,156),(152,148,144)),1):
            for off,value in((x,0),(y,0),(z,bits(-20. if n==1 else -150.))):put(m,frame+off,value)
            args=(matrix,0,0,bits(-20. if n==1 else -150.),frame+x,frame+y,frame+z);calls.append((MATRIX,args));observations.append((m[PAGE],read(m,SLOT),csr));outputs.extend(args[4:]);effects(m,c,n,outputs)
            if c.opaque_native:
                assert not c.connected
                for i,address in enumerate(args[4:]):put(m,address,OPAQUE_VALUES[(c.pattern+n+i)%len(OPAQUE_VALUES)])
            else:csr=old.transformed(m,args,csr)
            if not c.connected:csr=old.csr_effect(c,csr,n)
        first=[read(m,frame+v)for v in(164,160,156)];second=[read(m,frame+v)for v in(152,148,144)]
        args=(0,*first,*second,bits(40.),0,bits(2.),bits(120.),60,35,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0);assert len(args)==28
        calls.append((FACTORY,args));observations.append((m[PAGE],read(m,SLOT),csr));effects(m,c,3,outputs);put(m,MARK,read(m,MARK)^sum(args)&0xffffffff);csr=old.csr_effect(c,csr,3)
        actor=read(m,SLOT);args=(actor,m[actor+0x3b],slot,0xffffffff,0,0,bits(-39.),0,0,bits(-150.),3,255,4,0);calls.append((ATTACHED,args));observations.append((m[PAGE],actor,csr));effects(m,c,4,outputs);put(m,MARK+4,read(m,MARK+4)^sum(args)&0xffffffff);csr=old.csr_effect(c,csr,4)
    return dict(public=public(m,c),calls=calls,observations=observations,fcsr=csr)
@lru_cache(None)
def matrix_words():return tuple(struct.unpack('>40I',(p.O/'original-matrix.bin').read_bytes()))
class Oracle(old.Oracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,connected=None,arguments=None):
        code={}if connected is None else dict(connected)
        if c.connected:code.update(zip(range(MATRIX,MATRIX+160,4),matrix_words()))
        super().__init__(words,replace(c,connected=False),memory=fixture(c)if memory is None else memory,entry=entry,connected=code,arguments=(c.selector,)if arguments is None else arguments);self.c=self.case=c;self.ordinal=0;self.exposed_outputs=[]
    def record_call(self,target):
        if target in(ENTRY,0x1506de84):
            args=tuple(self.arguments(1));self.calls.append((target,args));self.events.append(('CALL',target,args));return
        assert target in(MATRIX,FACTORY,ATTACHED),hex(target);args=tuple(self.arguments(7 if target==MATRIX else 28 if target==FACTORY else 14));self.calls.append((target,args));self.events.append(('CALL',target,args));self.ordinal+=1;self.call_observations.append((self.memory[PAGE],read(self.memory,SLOT),self.fcsr))
        if target==MATRIX:
            self.matrix_count+=1;self.exposed_outputs.extend(args[4:])
            if self.c.connected:effects(self.memory,self.c,self.ordinal,self.exposed_outputs)
    def hook(self,target):
        args=self.calls[-1][1];n=self.ordinal
        if target==MATRIX:
            assert not self.c.connected;effects(self.memory,self.c,n,self.exposed_outputs);self.fcsr=old.transformed(self.memory,args,self.fcsr);self.fcsr=old.csr_effect(self.c,self.fcsr,n)
        else:
            assert target in(FACTORY,ATTACHED);effects(self.memory,self.c,n,self.exposed_outputs);mark=MARK if target==FACTORY else MARK+4;put(self.memory,mark,read(self.memory,mark)^sum(args)&0xffffffff);self.fcsr=old.csr_effect(self.c,self.fcsr,n)
        for j in range(4):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j+n*256
        self.f[:20]=[0x3f000000+j+n*31 for j in range(20)];self.hi=0xa5000010+n;self.lo=0xa5000011+n;self.condition=bool(self.fcsr&0x800000)
def state(m):return(m.r,m.f,m.fcsr,m.condition,m.hi,m.lo,m.calls,m.call_observations,m.fp)
def check(words,c):
    m=Oracle(words,c).run();want=reference(m.initial,c);assert public(m.memory,c)==want['public'],(c,'public');assert m.calls==want['calls'],(c,'calls',m.calls,want['calls']);assert m.call_observations==want['observations'],(c,'context');assert m.fcsr==want['fcsr'],(c,'FP',hex(m.fcsr),hex(want['fcsr']));assert all(m.r[i]==m.initial_gpr[i]for i in(*range(16,24),26,27,28,29,30,31))and m.f[20:]==m.initial_fpr[20:];return m
def cases():
    for i,(connected,gate,selector,rm,effect,pattern)in enumerate(itertools.product((False,True),(0,1),(0,1,0xffffffff,0x80000000),range(4),(0,1,2,3,4,7,8,15),range(10))):yield Case(connected=connected,gate=gate,selector=selector,fcsr=rm,effects=effect,pattern=pattern,seed=i%7,phase=8*(i&1))
def main():
    prepare();programs=streams();count=0;leaf=set();matrix=set()
    for c in cases():
        a,b=[check(w,c)for w in programs];assert state(a)==state(b)and a.memory==b.memory and a.trace==b.trace;leaf|={v for v in a.visits if ENTRY<=v<ENTRY+472};matrix|={v for v in a.visits if MATRIX<=v<MATRIX+160};count+=1
    assert len(leaf)==118 and len(matrix)==40;report=dict(cases=count,executions=count*2,raw_C_literal_state_memory_and_access_traces_equal=True,all118_leaf_and40_original_matrix_words_reached=True,all28_factory_and14_attached_lanes_qualified=True,cached_matrix_and_live_actor_id_after_callback=True,four_selector_patterns_four_rounding_modes=True,mutable_retained_output_homes=True,hardware_FP_traps_timing_and_factory_implementation_not_claimed=True,source_installed=False,matching_credit=0);(p.O/'guest-qualification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
