"""Original 18/25-word RNG, 218-word point, 216-word emit and 11-word copy.

Normalization/trigonometry/rotation/allocation remain typed bounded services.
Finite valid initialized fixtures are not raw private-padding/fault identities.
"""
from pathlib import Path
import itertools,json,struct,sys
from functools import lru_cache
from tools.experiments import game_linked_emitter_150faaec_match as p
R,O=p.R,p.O
from tools.tests import game_linked_emitter_150faaec_models as e
from tools.tests.game_random_colored_effect_descriptor_oracle import Oracle as Instructions
from tools.tests.test_game_random_selector_outputs_match import next_seed
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
SEED=0x800885b0;RNGSCALE=0x8009f740;OUTPUT=0x90000;NORM=0x15145128;SINE=0x151423d8;ROTATE=0x151436b4;COSF=0x15047c00;SINF=0x15047d60;FACTORY=0x1513264c;COPY=0x10022ec0
HELPERS=((e.RNG,0xdaed0,18),(e.FRNG,0xdaf18,25),(e.POINT,0x171bbc,218),(e.EMIT,0x121a20,216),(COPY,0x22ec0,11))
def data(m,a,n):return bytes(m[a+j]for j in range(n))
@lru_cache(maxsize=1)
def original_helpers():
    rom=(p.R/'conker/conker.us.bin').read_bytes();out={}
    for entry,off,n in HELPERS:out.update(zip(range(entry,entry+4*n,4),struct.unpack_from('>%dI'%n,rom,off)))
    return out
class Connected(e.Oracle,Instructions):
    def __init__(self,words,c,mode,gate,allocated):
        e.FactoryOracle.__init__(self,words,e.fixture(c),c,entry=e.ENTRY,s={},arguments=(e.RECORD,),connected=original_helpers())
        self.c=c;self.mode=mode;self.gate=gate;self.allocated=allocated;self.fcsr=c.rm;self.condition=False;self.counts={e.RNG:0,e.FRNG:0,e.POINT:0,e.EMIT:0};self.physical_calls=[];self.logical=[]
        h=e.STACK+c.phase;self.memory.update({h+j:0xa5 for j in range(-2048,1024)})
        self.memory.update({OUTPUT+j:0xa5 for j in range(512)})
        elf=(p.B/'conker/build/conker.us.elf').read_bytes()
        for address,n in ((RNGSCALE,4),(0x800a1a64,32),(0x800a56a0,4)):
            at=elf_slot_offset(elf,address,n);self.memory.update({address+j:v for j,v in enumerate(elf[at:at+n])})
        e.put(self.memory,SEED,0x123456789abcdef0^c.seed,8);e.put(self.memory,e.STEP,e.bits(0.))
        for d in(e.FIRST,e.SECOND):
            for at,value in ((0,10),(2,-20),(4,30),(6,3),(8,5),(10,7)):e.put(self.memory,d+at,value&65535,2)
            self.memory[d+0x15]=mode
            for at,value in ((0x24,1.),(0x28,0.),(0x2c,1.),(0x30,0.)):e.put(self.memory,d+at,e.bits(value))
        self.initial=dict(self.memory);self.initial_gpr=self.r[:];self.initial_fpr=self.f[:]
    def execute(self,w):
        op,rs,rt,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and rs in(16,20)and fn in(0,1,2,3,7,32,60):
            if fn==7:self.f[fd]=self.f[fs]^0x80000000;return
            value,flags=e.fp.operation(self.f[fs],self.f[rt],fn,self.fcsr&3);self.fcsr=e.fp.update_fcsr(self.fcsr,flags,condition=bool(value)if fn==60 else None)
            if fn==60:self.condition=bool(value)
            else:self.f[fd]=value
        else:Instructions.execute(self,w)
    def record_call(self,t):
        arity={e.RNG:0,e.FRNG:0,e.POINT:2,e.EMIT:10,NORM:4,SINE:1,ROTATE:4,COSF:0,SINF:0,FACTORY:7,COPY:3};assert t in arity,hex(t)
        args=tuple(map(e.U,self.arguments(arity[t])));self.calls.append((t,args));self.events.append(('CALL',t,args))
        if t in self.counts:self.counts[t]+=1
        if t==e.EMIT:self.logical.append((t,tuple(e.read(self.memory,args[k]+4*j)for k in(0,1)for j in range(3)),args[2:]))
        elif t==NORM:self.logical.append((t,tuple(e.read(self.memory,args[0]+4*j)for j in range(3))))
        elif t==FACTORY:
            # Exclude only unspecified descriptor padding from the raw source
            # contract. Literal original/normalized compares every physical byte.
            padding={0x59,0x5a,0x5b,0x71,0x76,0x77}
            self.logical.append((t,tuple(v for j,v in enumerate(data(self.memory,args[0],124))if j not in padding),args[1:]))
        elif t in(COSF,SINF):self.logical.append((t,self.f[12]))
        elif t==ROTATE:self.logical.append((t,self.f[12],self.f[14],e.U(self.r[6])))
        elif t==COPY:self.logical.append((t,args[0],args[2],data(self.memory,args[1],args[2])[:37]))
        elif t==e.POINT:self.logical.append((t,args[0]))
        else:self.logical.append((t,args))
    def hook(self,t):
        args=self.calls[-1][1];value=0;fvalue=None
        if t==NORM:
            for j,v in enumerate((1.,0.,0.)):e.put(self.memory,args[1]+4*j,e.bits(v))
            e.put(self.memory,args[2],e.bits(2.));e.put(self.memory,args[3],e.bits(.5));value=self.gate
        elif t==SINE:fvalue=e.bits(.5)
        elif t==ROTATE:
            for j,v in enumerate((1.,2.,3.)):e.put(self.memory,args[3]+4*j,e.bits(v))
        elif t in(COSF,SINF):fvalue=e.bits(.5 if t==SINF else .75)
        elif t==FACTORY:value=OUTPUT if self.allocated else 0
        else:raise AssertionError(('Original helper unexpectedly opaque',hex(t)))
        for j in range(4):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j
        self.f[:20]=[0xa5000000+j for j in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=value
        if fvalue is not None:self.f[0]=fvalue
def observable(q):
    m=e.public(q.memory,q.c)
    # The original emission service copies three unspecified payload-padding
    # bytes at OUTPUT+0x195..0x197. The finite raw-C contract leaves them open.
    for j in range(0x195,0x198):m.pop(OUTPUT+j,None)
    return m,q.logical,q.fcsr,q.condition
def complete(q):return q.memory,q.r,q.f,q.hi,q.lo,q.fcsr,q.condition,q.trace,q.calls,q.current_pc,q.delay_of
def main():
    e.prepare_fp();blob,refs=p.payload(p.O/'selected-owner.o',p.FN);normal,nrefs=p.payload(p.O/'selected-generated.o',p.FN)
    programs=(struct.unpack('>126I',(p.O/'original-target.bin').read_bytes()),tuple(p.bound_blob(blob,refs,p.SYMBOLS)),tuple(p.bound_blob(normal,nrefs,p.SYMBOLS)))
    count=0;seen=set();padding_differences=0
    for seed,mode,gate,allocated,rm,phase in itertools.product(range(2),range(4),range(2),range(2),range(4),(0,8)):
        c=e.Case(1.125+(seed&1),seed,0,rm,phase);ms=[Connected(w,c,mode,gate,allocated).run()for w in programs]
        assert e.public(ms[0].memory,c)==e.public(ms[1].memory,c)and observable(ms[0])==observable(ms[1]),('Raw connected finite contract',seed,mode,gate,allocated,rm,phase)
        assert complete(ms[0])==complete(ms[2]),('Normalized complete literal state',seed,mode,gate,allocated,rm,phase)
        for q in ms:
            assert all(e.U(q.r[j])==e.U(q.initial_gpr[j])for j in(*range(16,24),26,27,28,29,30,31))and q.f[20:]==q.initial_fpr[20:]
            value=0x123456789abcdef0^seed
            for j in range(q.counts[e.RNG]+q.counts[e.FRNG]):value=next_seed(value)
            assert e.read(q.memory,SEED,8)==value
        padding_differences+=int(e.public(ms[0].memory,c)!=e.public(ms[1].memory,c));seen|=ms[0].visits&set(original_helpers());count+=1
    assert set(original_helpers())-seen=={0x151447d0,0x150f45ec,0x150f45f4,0x150f4600}
    missing={hex(entry):[hex(a)for a in range(entry,entry+4*n,4)if a not in seen]for entry,off,n in HELPERS}
    row=dict(cases=count,executions=count*3,original_connected_helper_words=sum(n for _,_,n in HELPERS),visited_original_helper_words=len(seen),unvisited_helper_addresses=missing,all_four_position_descriptor_modes=True,emission_normalizer_skip_and_allocation_success_and_failure=True,real_shared_64_bit_RNG_seed_and_draw_counts_checked=True,raw_finite_defined_public_fields_calls_and_status_equal=True,raw_unspecified_payload_padding_bytes=3,raw_public_padding_difference_cases=padding_differences,normalized_every_physical_memory_register_call_access_and_PC_state_equal=True,normalizer_trigonometry_rotation_and_factory_typed_opaque=True,hardware_or_raw_private_fault_identity_claimed=False,source_installed=False,matching_credit=0)
    (p.O/'connected-helper-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
