"""Independent vertex/UV contract, complete memory and actual three guest streams."""
from pathlib import Path
from dataclasses import dataclass,replace
import json,struct,sys
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path.cwd())]
from tools.experiments import game_vertex_uv_initializer_1511d9e4_match as p
from tools.tests import game_vertex_uv_initializer_1511d9e4_fp as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
U=lambda v:v&0xffffffff
S=lambda v:((v&0xffffffff)^0x80000000)-0x80000000
H=lambda v:((v&65535)^32768)-32768
EFFECT,SOURCE,BANK0,BANK1,UVNEW,UVOLD,MARK=0x200000,0x210000,0x220000,0x230000,0x240000,0x250000,0x260000
TICKS,PAGE,COEFFICIENT=(p.SYMBOLS[n]for n in('D_800BE9E4','D_800BE9C0','D_800A3208'))
ALLOCATE,UPDATE=(p.SYMBOLS[n]for n in('allocate_memory','func_15094AB8'))
ARITY={ALLOCATE:4,UPDATE:6}
REGIONS=((EFFECT,160),(SOURCE,256),(BANK0,256),(BANK1,256),(UVNEW,64),(UVOLD,64),(MARK,16),(TICKS,4),(PAGE,1),(COEFFICIENT,8))
PUBLIC_BYTES=sum(n for _,n in REGIONS);assert PUBLIC_BYTES==1085
@dataclass(frozen=True)
class Case:
    seed:int=0;phase:int=0;rm:int=0;mutation:int=0;cached:int=0;count:int=3;page:int=0;alias:int=0
    packed:int=0x027F03E9;ticks:int=3;initial_phase:int=0x3F000000;null_alloc:int=0
def corpus():
    counts=(0,1,2,3,5,8);rates=(0,1,0xffff,0x7fff,0x8000,12345);spans=(0,1,127,128,255)
    phases=(0,0x80000000,fp.bits(.5),fp.bits(-1.),fp.bits(65536.),1,0x7f7fffff,0xbf000000)
    ticks=(0,1,3,0xffffffff,0x7fffffff,0x80000000)
    for seed in range(288):
        packed=(spans[seed//6%5]<<24)|(spans[seed//30%5]<<16)|rates[seed%6]
        for phase in(0,8):yield Case(seed,phase,(seed//144*2+seed//18%2)%4,seed|(((seed>>3)&1)<<9),seed//6%2,counts[seed%6],seed//72%2,seed//12%6,packed,ticks[seed//6%6],phases[seed//4%8])
    for bit in range(11):
        for rm in range(4):
            for phase in(0,8):yield Case(seed=301+bit,phase=phase,rm=rm,mutation=1<<bit,count=1,page=1,alias=bit%6,packed=0x817f8001,initial_phase=fp.bits(-.25))
    for count in(0x7fff,0x8000,0xffff):
        for rm in range(4):yield Case(seed=400+rm,rm=rm,cached=1,count=count,packed=0xfffeffff,ticks=0x7fffffff)
    for phase in(0,8):
        for rm in range(4):yield Case(seed=500+rm,phase=phase,rm=rm,count=0,null_alloc=1)
def home(c):return STACK+c.phase
def initial_csr(c):return c.rm|((c.seed&31)<<2)|((c.seed&8)<<20)
def public(memory):return bytes(memory[a+i]for a,n in REGIONS for i in range(n))
def fixture(c):
    m={home(c)+i:(i*17+c.seed*13+165)&255 for i in range(-2048,512)}
    for a,n in REGIONS:m.update({a+i:(i*29+c.seed*11+90)&255 for i in range(n)})
    for base in(SOURCE,BANK0,BANK1):
        for i in range(16):
            for k,offset in enumerate((0,2,4,6,8,10)):put(m,base+16*i+offset,((c.seed+1)*901+i*37+k*17003)&65535,2)
    for i in range(32):put(m,UVNEW+i*2,(c.seed*701+i*997)&65535,2);put(m,UVOLD+i*2,(c.seed*1021+i*503)&65535,2)
    for k,v in enumerate((0x7fff,0x8000,(c.seed*7919)&65535)):put(m,EFFECT+0x10+2*k,v,2)
    put(m,EFFECT+0x16,c.count,2);a,b=BANK0,BANK1
    if c.alias==1:a=SOURCE
    elif c.alias==2:b=SOURCE+16
    elif c.alias==4:a=BANK1
    elif c.alias==5:a=BANK1+16
    for offset,value in((0x20,a),(0x24,b),(0x28,SOURCE),(0x38,p.ENTRY),(0x3c,c.packed),(0x7c,(SOURCE+8 if c.alias==3 and c.count==1 else UVOLD)if c.cached else 0),(0x80,c.initial_phase)):put(m,EFFECT+offset,value)
    m[EFFECT+0x6e]=0;m[EFFECT+0x6f]=0x40
    put(m,TICKS,c.ticks);m[PAGE]=c.page;put(m,COEFFICIENT,0x3f847ae147ae147b,8)
    for i in range(4):put(m,MARK+i*4,0)
    return m
def allocator_result(m,c):return 0 if c.null_alloc else SOURCE+8 if c.alias==3 and read(m,EFFECT+0x16,2)==1 else UVNEW
def observe(m,t,args,csr):return(t,tuple(args),public(m),csr)
def effects(m,c,t,args,csr):
    put(m,MARK,U(read(m,MARK)+1));put(m,MARK+4,U(t^sum(args)))
    if t==ALLOCATE:
        if c.mutation&1:put(m,EFFECT+0x16,(read(m,EFFECT+0x16,2)+2)%9,2)
        if c.mutation&2:put(m,EFFECT+0x28,BANK1)
        if c.mutation&4:
            for k in range(3):put(m,EFFECT+0x10+2*k,read(m,EFFECT+0x10+2*k,2)^((0x8001+k*173)&65535),2)
        if c.mutation&8:put(m,EFFECT+0x3c,c.packed^0x82ff1234)
        if c.mutation&16:put(m,EFFECT+0x80,fp.bits(-16.25))
        if c.mutation&32:put(m,TICKS,c.ticks^0x80000001)
        if c.mutation&64:m[PAGE]^=1
        if c.mutation&128:csr=(csr&~3)|((csr+1)&3)
        if c.mutation&256:put(m,COEFFICIENT,0xbfe0000000000000,8)
        return allocator_result(m,c),csr
    assert t==UPDATE
    if args[2]:
        put(m,args[0],read(m,args[0],2)+(args[4]&255)-(args[5]&255),2)
        if args[1]:put(m,args[1],read(m,args[1],2)^0x55aa,2)
    if c.mutation&512:
        put(m,EFFECT+0x80,read(m,EFFECT+0x80)^0x80000000);put(m,EFFECT+0x7c,UVOLD);put(m,EFFECT+0x3c,read(m,EFFECT+0x3c)^0x02010001);m[PAGE]^=1
    if c.mutation&1024:csr=(csr&~3)|((csr+2)&3)
    put(m,MARK+8,U(args[2]));put(m,MARK+12,U(args[3]));return 0,csr
def reference(initial,c,wrong=None):
    m=dict(initial);csr=initial_csr(c);observations=[];calls=[]
    def call(t,args):
        nonlocal csr
        calls.append((t,tuple(args)));observations.append(observe(m,t,args,csr));v,csr=effects(m,c,t,args,csr);return v
    existing=read(m,EFFECT+0x7c)
    if existing==0:
        created=call(ALLOCATE,(U(read(m,EFFECT+0x16,2)*4),1,0,0));put(m,EFFECT+0x7c,created)
        i=0
        while i<read(m,EFFECT+0x16,2):
            source=read(m,EFFECT+0x28);put(m,created+i*4,read(m,source+i*(8 if wrong=='UV-source-stride'else 16)+8,2)-(0 if wrong=='UV-bias'else 0x2000),2)
            source=read(m,EFFECT+0x28);put(m,created+i*4+2,read(m,source+i*(8 if wrong=='UV-source-stride'else 16)+10,2)-0x2000,2);i+=1
        i=0
        while i<read(m,EFFECT+0x16,2):
            for k in range(3):
                source=read(m,EFFECT+0x28);v=H(read(m,source+i*16+2*k,2))+H(read(m,EFFECT+0x10+2*k,2))
                if wrong=='translation'and k==1:v-=1
                for offset in(0x24,0x20):put(m,read(m,EFFECT+offset)+i*16+2*k,v,2)
            i+=1
        coordinates=created
    else:coordinates=existing
    packed=read(m,EFFECT+0x3c);rate=H(packed)
    a,csr=fp.calc(32,U(rate),0,csr);a,csr=fp.calc(64,a,0,csr)
    coeff=fp.double_bits(.01)if wrong=='stale-double'else read(m,COEFFICIENT,8)
    if wrong=='float-coefficient':
        v,csr=fp.calc(32,U(rate),0,csr);step,csr=fp.calc(2,v,fp.bits(.01),csr)
    else:
        a,csr=fp.calc(65,a,coeff,csr);step,csr=fp.calc(66,a,0,csr)
    ticks,csr=fp.calc(32,read(m,TICKS),0,csr);step,csr=fp.calc(2,step,ticks,csr);phase,csr=fp.calc(0,read(m,EFFECT+0x80),step,csr);put(m,EFFECT+0x80,phase)
    count=read(m,EFFECT+0x16,2);count=U(H(count))if wrong=='signed-count'else count
    bank=0x20+4*(m[PAGE]^int(wrong=='page'))
    span=packed>>24;span=span if span<128 else span-256
    if wrong=='unsigned-S-span':span=packed>>24
    args=tuple(map(U,(read(m,EFFECT+bank),coordinates,count,phase,span,(packed>>16)&255)))
    call(UPDATE,args);return m,calls,observations,csr
class Machine(FactoryOracle):
    def __init__(self,words,c,entry=None,memory=None,arguments=None,connected=None):
        super().__init__(words,fixture(c)if memory is None else memory,c,entry=p.ENTRY if entry is None else entry,s=p.SYMBOLS,arguments=(EFFECT,)if arguments is None else arguments,connected=connected)
        self.c=c;self.initial=dict(self.memory);self.fcsr=initial_csr(c);self.condition=bool(self.fcsr&0x800000);self.before_f=self.f[:];self.observations=[];self.entry_states=[]
    def execute(self,w):
        op,fmt,ft,fs,fd,fn=w>>26,(w>>21)&31,(w>>16)&31,(w>>11)&31,(w>>6)&31,w&63
        if op==53 or op==17:
            prior=self.own_instruction;self.own_instruction=True;self.dispatched_word=w
            try:
                if op==53:
                    at=U(self.r[fmt]+(((w&65535)^32768)-32768));assert ft%2==0 and at%8==0;v=self.get(at,8);self.f[ft],self.f[ft+1]=U(v),v>>32
                elif fmt==4:self.f[fs]=U(self.r[ft])
                elif fmt==0:self.r[ft]=U(self.f[fs])
                else:
                    a=self.f[fs];b=self.f[ft]
                    if fmt==20 and fn==32:operation=32
                    elif fmt==16 and fn in(0,1,2):operation=fn
                    elif fmt==16 and fn==33:operation=64
                    elif fmt==17 and fn in(2,32):
                        a|=self.f[fs+1]<<32;b|=self.f[ft+1]<<32;operation=65 if fn==2 else 66
                    else:raise AssertionError(('Unknown target FP',hex(w)))
                    self.trace.append(('FP',fmt,fn,a,b,self.fcsr));v,self.fcsr=fp.calc(operation,a,b,self.fcsr);self.f[fd]=U(v)
                    if operation in(64,65):self.f[fd+1]=v>>32
                self.r[0]=0
            finally:self.own_instruction=prior
        else:super().execute(w)
    def record_call(self,t):
        assert t in ARITY,hex(t);a=tuple(map(U,self.arguments(ARITY[t])));self.calls.append((t,a));self.events.append(('CALL',t,a));self.observations.append(observe(self.memory,t,a,self.fcsr));self.entry_states.append((t,tuple(self.r),tuple(self.f),self.hi,self.lo,self.fcsr,self.condition,dict(self.memory)))
    def hook(self,t):
        value,self.fcsr=effects(self.memory,self.c,t,self.calls[-1][1],self.fcsr)
        for i in range(max(4,ARITY[t])):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):
            if t==UPDATE and self.c.seed&1 and reg in(2,3,8,9):continue
            self.r[reg]=U(0xa5000000+reg+self.c.seed*0x100)
        self.f[:20]=[U(0xa5000000+i+self.c.seed*0x100)for i in range(20)]
        if t==ALLOCATE:self.r[2]=value
        self.hi,self.lo=0xa5000010,0xa5000011;self.condition=bool(self.fcsr&0x800000)
    def verify(self):
        m,calls,obs,csr=reference(self.initial,self.c)
        assert self.calls==calls and self.observations==obs,(self.c,'calls/observations')
        assert public(self.memory)==public(m),(self.c,'public memory')
        assert self.fcsr==csr,(self.c,'FCSR',hex(self.fcsr),hex(csr))
        assert self.r[29]==home(self.c)and self.r[16:24]==self.before[16:24]and self.r[28:]==self.before[28:]and self.f[20:]==self.before_f[20:]
def main():
    original=struct.unpack('>120I',(p.O/'original-target.bin').read_bytes());b,r=p.payload(p.O/'selected-owner-v29.o',p.FN);raw=tuple(p.bound_blob(b,r,p.SYMBOLS));b,r=p.payload(p.O/'selected-v30-generated.o',p.FN);padded=tuple(p.bound_blob(b,r,p.SYMBOLS));assert padded==original
    cases=list(corpus());quiet=[replace(c,initial_phase=0x7fc12345)for c in cases[-8:]];cases+=quiet
    seen=[set(),set(),set()];differences=set();controls=set();call_kinds=set()
    for c in cases:
        qs=[]
        for i,w in enumerate((original,raw,padded)):
            q=Machine(w,c).run();q.verify();qs.append(q);seen[i].update((pc-p.ENTRY)//4 for pc in q.visits if p.ENTRY<=pc<p.ENTRY+480);call_kinds.add(tuple(t for t,_ in q.calls))
        a,b,z=qs
        def whole(q):return q.memory,q.r,q.f,q.hi,q.lo,q.fcsr,q.condition,q.calls,q.observations,q.trace,q.entry_states
        assert whole(a)==whole(z),(c,'literal padded complete state')
        assert(a.memory,a.f,a.hi,a.lo,a.fcsr,a.condition,a.calls,a.observations,a.trace)==(b.memory,b.f,b.hi,b.lo,b.fcsr,b.condition,b.calls,b.observations,b.trace),(c,'raw instruction state/access/FP stream')
        assert len(a.entry_states)==len(b.entry_states)
        for x,y in zip(a.entry_states,b.entry_states):
            assert x[0]==y[0]and x[2:]==y[2:],(c,'helper FP/RAM state')
            demanded=range(32)if x[0]==ALLOCATE else(4,5,6,7,16,29,31)
            assert all(x[1][i]==y[1][i]for i in demanded),(c,'actual callee demanded GPR')
        diff={i for i,(x,y)in enumerate(zip(a.r,b.r))if x!=y};assert diff<={1,2,3,*range(4,16),24,25},(c,'raw preserved return register',diff);differences|=diff
        if c not in quiet:
            expected=reference(a.initial,c)
            for wrong in('UV-bias','translation','UV-source-stride','stale-double','float-coefficient','signed-count','page','unsigned-S-span'):
                if wrong not in controls and reference(a.initial,c,wrong)!=expected:controls.add(wrong)
    expected=set(range(120))-{82};assert all(s==expected for s in seen),(list(map(len,seen)),[sorted(expected-s)for s in seen]);assert len(controls)==8 and differences and len(call_kinds)==2,(controls,differences,call_kinds)
    row=dict(function=p.FN,cases=len(cases),executions=len(cases)*3,finite_native_cases=len(cases)-len(quiet),reachable_original_raw_and_padded_words=119,retained_unreachable_compiler_spill_word=82,complete_return_RAM_FPR_HILO_FP_call_and_instruction_access_streams_equal=True,actual_padded_all_return_GPR_and_helper_states_literal_exact=True,raw_helper_GPR_equality_at_actual_complete_callee_demand_sets=True,raw_all_return_GPR_identity_claimed=False,raw_volatile_return_differences_observed=sorted(differences),public_bytes=PUBLIC_BYTES,rounding_modes=4,stack_phases=2,typed_pointer_alias_and_live_mutation_cases=True,both_banks_and_cached_new_zero_count_paths=True,unsigned_halfword_high_counts_checked=True,quiet_NaN_cases_guest_only=len(quiet),effective_contract_controls=sorted(controls),bounded_providers_only=True,source_installed=False,matching_credit=0)
    path=p.O/'guest-qualification-v32.json';assert not path.exists();path.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
