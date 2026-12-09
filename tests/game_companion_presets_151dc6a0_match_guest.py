"""Independent descriptor/call reference and full original, C and normalized runs."""
from tools.experiments.game_companion_presets_151dc6a0_match import *
from dataclasses import dataclass,replace
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import TrackedCode
ENTRY=0x151dc6a0;INTEGER=0x150ada20;FLOAT=0x150ada68;POINT=0x15103254
BAND=0x15150178;SECONDARY=0x151d3f14;FLASH=0x15182670
INPUT=0x81100040;MARK=0x81300000;GLOBAL=0x800ab518
ARITY={INTEGER:0,FLOAT:0,POINT:7,BAND:5,SECONDARY:3,FLASH:8}
U=lambda n:n&0xffffffff
F=lambda n:struct.unpack('>I',struct.pack('>f',n))[0]
V=lambda n:struct.unpack('>f',struct.pack('>I',n))[0]
H=lambda n:((n&65535)^32768)-32768
@dataclass(frozen=True)
class Case:
    seed:int=0;group:int=0;context:int=0;mutation:int=0;phase:int=0;stack_input:int=0
def point(c):return STACK+c.phase+64 if c.stack_input else INPUT
def addresses(c):return tuple(sorted({p+i for p,n in ((point(c)-16,80),(MARK,36),(GLOBAL,16)) for i in range(n)}))
def public(m,c):return bytes(m[p] for p in addresses(c))
def data(m,p,n):return bytes(m[p+i] for i in range(n))
def rng(c,index):
    values=(0,1,4,5,50,51,55,56,65535,0x7fffffff,0x80000000,0xffffffff)
    return values[(c.seed//12+index*5)%len(values)] if c.seed%3==0 else U((c.seed+1)*(0x9e3779b1+index*0x10203)^index*0xfedcba98)
def floating(c):return F((0.,-0.,1./65536,.25,.5,65535./65536)[c.seed%6])
def fixture(c):
    m={STACK+c.phase+i:(i*17+c.seed*13+165)&255 for i in range(-1024,512)}
    m.update({p:(p*29+c.seed*11+90)&255 for p in addresses(c)})
    values=(0,0x80000000,0x7fc12345,0x7f800000,0xff800000,0xffffffff,F(1.25),F(-12.5))
    for index in range(3):
        put(m,point(c)+index*4,values[(c.seed+index)%len(values)])
        put(m,point(c)+32+index*4,values[(c.seed+index+3)%len(values)])
    for index,value in enumerate((F((1700.,-1700.,0.,1.5)[c.seed%4]),0xbf8c6a7f,0x3ebd70a4,0x3f19999a)):
        put(m,GLOBAL+index*4,value)
    if c.seed&1:
        for index in range(1,4):put(m,GLOBAL+index*4,values[(c.seed+index*2)%len(values)])
    return m
def service(m,c,target,args,home,ordinal,integer_index):
    put(m,MARK+(ordinal-1)*4,U(target^c.seed^(ordinal*0x1020304)))
    if target==FLOAT and c.mutation&1:
        for i in range(3):put(m,point(c)+i*4,U(0x7fc00001+c.seed+i))
        put(m,GLOBAL,F(-150.5));put(m,GLOBAL+4,0xff800000);put(m,GLOBAL+8,0x80000000);put(m,GLOBAL+12,0x7fc12345)
    if target==POINT:
        if c.mutation&2:
            for i in range(3):put(m,args[3]+i*4,U(0x87654321+c.seed+i*0x1020304))
            put(m,GLOBAL+4,0x80000000);put(m,GLOBAL+8,0x7f800000);put(m,GLOBAL+12,F(-7.25))
        if c.mutation&8:
            put(m,home,point(c)+32);put(m,home+4,0xabcdef80);put(m,home+8,0x87654321)
    if target==BAND and c.mutation&4:
        for i in range(72):m[args[0]+i]^=(c.seed+i)&255
        pointer=read(m,home)
        for i in range(3):put(m,pointer+i*4,U(0xa1b2c3d4+i))
    return rng(c,integer_index) if target==INTEGER else floating(c) if target==FLOAT else U(0xa5000000+ordinal+c.seed*0x10000)
def reference(initial,c,home=None):
    home=STACK+c.phase if home is None else home;m=dict(initial);calls=[];obs=[];integer_index=0
    put(m,home,point(c));put(m,home+4,c.group);put(m,home+8,c.context)
    def call(target,*args):
        nonlocal integer_index
        args=tuple(map(U,args));calls.append((target,args))
        obs.append((target,public(m,c),data(m,args[0],72) if target==BAND else None))
        value=service(m,c,target,args,home,len(calls),integer_index)
        if target==INTEGER:integer_index+=1
        return value
    first,second=call(INTEGER),call(INTEGER);fraction=call(FLOAT)
    speed=F(V(F(V(fraction)*600.0))+V(read(m,GLOBAL)))
    call(POINT,H(first%5+12),(second%56+200)&255,speed,read(m,home),255,read(m,home+4)&255,read(m,home+8))
    descriptor=home-72;source=read(m,home)
    for i in range(12):m[descriptor+8+i]=m[source+i]
    for offset,value in ((0,0),(2,255),(4,-64),(6,60),(0x14,12),(0x16,7),(0x20,36),(0x22,60)):
        put(m,descriptor+offset,value,2)
    for offset,value in ((0x18,F(8.)),(0x1c,F(10.)),(0x24,read(m,GLOBAL+4)),(0x28,read(m,GLOBAL+8)),
        (0x30,F(280.)),(0x34,F(390.)),(0x3c,read(m,GLOBAL+12)),(0x44,F(1.))):put(m,descriptor+offset,value)
    for offset,value in ((0x2c,200),(0x2d,55),(0x38,0),(0x39,12),(0x40,1)):put(m,descriptor+offset,value,1)
    call(BAND,descriptor,descriptor+8,0,read(m,home+4)&255,read(m,home+8))
    call(SECONDARY,read(m,home),read(m,home+4)&255,read(m,home+8))
    first,second=call(INTEGER),call(INTEGER)
    call(FLASH,255,255,255,(first%51+150)&255,H(second%5+8),0,read(m,home+4)&255,read(m,home+8))
    return m,calls,obs
class Machine(FactoryOracle):
    def __init__(self,words,c):
        self.c=c;self.home=STACK+c.phase;self.integer_index=0
        super().__init__(words,fixture(c),c,entry=ENTRY,s=SYMBOLS,arguments=(point(c),U(c.group),U(c.context)))
        self.initial=dict(self.memory);self.observations=[];self.call_states=[];self.code=TrackedCode(self.code,self)
        for reg in (*range(1,29),30):self.r[reg]=U(0x91827364+c.seed*0x10203+reg*0x1020304)
        self.r[4:7]=[point(c),U(c.group),U(c.context)];self.r[0]=0
        self.f[:]=[U(0xabc12345+i*0x1234567+c.seed) for i in range(32)]
        self.before=self.r[:];self.before_f=self.f[:];self.saved_f=self.f[20:]
    def record_call(self,target):
        assert target in ARITY,hex(target);args=tuple(map(U,self.arguments(ARITY[target])))
        self.calls.append((target,args));self.events.append(('CALL',target,args))
        self.observations.append((target,public(self.memory,self.c),data(self.memory,args[0],72) if target==BAND else None))
        if target==BAND:assert args[0]==self.home-72 and args[1]==args[0]+8
        self.call_states.append((dict(self.memory),self.r[:],self.f[:],self.hi,self.lo))
    def hook(self,target):
        value=service(self.memory,self.c,target,self.calls[-1][1],self.home,len(self.calls),self.integer_index)
        if target==INTEGER:self.integer_index+=1
        for i in range(4):self.put(self.r[29]+i*4,0xb5000000+i,4)
        for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=U(0xa5000000+reg+self.c.seed*0x10000)
        self.f[:20]=[0xa5000000+i for i in range(20)];self.r[2]=value
        if target==FLOAT:self.f[0]=value
        self.hi,self.lo,self.condition=0xa5000010,0xa5000011,True
    def verify(self,expected):
        m,calls,obs=expected
        assert public(self.memory,self.c)==public(m,self.c),('Public RAM',self.c)
        assert self.calls==calls,('Calls',self.c,self.calls,calls)
        assert self.observations==obs,('Observations',self.c)
        assert self.r[16:24]==self.before[16:24] and self.r[28:31]==self.before[28:31] and self.f[20:]==self.before_f[20:]
def corpus():
    for seed in range(256):yield Case(seed,0x12340000|seed,U(0x87654321+seed),(seed//32)%8,(seed&1)*8)
    for seed in range(32):
        for mutation in (0,1,2,4,7,8,15):yield Case(seed,(0xffffffff,0,0x80,0xff)[seed%4],(0,0xffffffff,0x80000000)[seed%3],mutation,(seed&1)*8)
    for seed in range(16):yield Case(seed,seed,0x87654321,15,0,1)
def streams():return [tuple(bound_blob(*payload(O/name,FN),SYMBOLS)) for name in ('original-v6.o','candidate-v20-owner.o','normalized-v9.o')]
def final_state(m):return (m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.observations,m.events,m.trace,m.call_states)
def main():
    dest=O/'guest-v15.json';assert not dest.exists();programs=streams();seen=[set(),set(),set()];count=0
    for c in corpus():
        first=Machine(programs[0],c);expected=reference(first.initial,c);models=[]
        for j,words in enumerate(programs):
            m=first if j==0 else Machine(words,c);m.run();m.verify(expected);models.append(m);seen[j]|=m.visits
        assert final_state(models[0])==final_state(models[1])==final_state(models[2]),('Complete legal states',c)
        count+=1
    assert all(visits==set(range(ENTRY,ENTRY+540,4)) for visits in seen)
    result=dict(passed=True,cases=count,executions=count*3,complete_words=135,every_original_raw_normalized_word_visited=True,
        independently_referenced_complete_calls=9,descriptor_bytes=72,initialized_descriptor_bytes=65,
        unwritten_padding_offsets=[0x2e,0x2f,0x3a,0x3b,0x41,0x42,0x43],
        entire_descriptor_and_all_padding_literal_in_guest=True,descriptor_payload_pointer_alias_qualified=True,
        all_256_group_bytes_and_high_incoming_words=True,unsigned_RNG_moduli=[5,56,51],
        copied_position_and_global_float_payloads_bitwise=True,default_RN_arithmetic_only=True,
        complete_memory_GP_FP_HI_LO_traces_and_legal_call_boundary_states_equal=True,
        original_services_bounded_not_transitively_executed=True,hardware_or_gameplay_acceptance_claimed=False,
        incoming_home_mutations_and_stack_inputs_guest_only=True,
        separate_effective_semantic_controls_and_native_caller_provider_image_gates_still_required=True,
        source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
