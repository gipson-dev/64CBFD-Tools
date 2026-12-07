"""Independent finite-FP trigger reference, with the original callback route."""
from tools.experiments.game_actor_distance_trigger_1515fc60_match import *
from dataclasses import dataclass,replace
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
ENTRY=0x1515fc60;DISPATCH=0x1515f270;ACTOR=0x30000;DESC=0x60000;GATE=0x50000
SCALE=0x800a6534;TABLE=0x8008b090;QUERY=0x150ad960;EVENT=0x1505d024;CONFIG=0x15136c3c;RESET=0x15145a50;ANIMATE=0x1507cd64
U=lambda n:n&0xffffffff
S=lambda n:((n&0xffffffff)^0x80000000)-0x80000000
H=lambda n:((n&65535)^32768)-32768
F=lambda n:struct.unpack('>f',struct.pack('>f',float(n)))[0]
BITS=lambda n:struct.unpack('>I',struct.pack('>f',n))[0]
FLOAT=lambda n:struct.unpack('>f',struct.pack('>I',U(n)))[0]
SCALE_BITS=0x3c23d70a
image=(B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(image,TABLE,48);TABLE_WORDS=struct.unpack_from('>12I',image,at);assert TABLE_WORDS[6]==ENTRY
assert struct.unpack_from('>I',image,elf_slot_offset(image,SCALE,4))[0]==SCALE_BITS

@dataclass(frozen=True)
class Case:
    gate:int=1
    units:int=100
    threshold:int=1
    offset:int=0
    result:int=1
    xbits:int=0xbfc00000
    zbits:int=0x3fa00000
    origin_x:int=0
    origin_z:int=0
    mutation:int=0
    missing:int=0
    caller:int=0
    index:int=6
    phase:int=0
    seed:int=1

def arguments(c):return ACTOR,0 if c.missing else DESC

def fixture(c):
    home=STACK+c.phase;m={home+i:(i*17+c.seed*13+165)&255 for i in range(-160,256)}
    for p,n in((ACTOR,0x320),(DESC,32),(GATE,0x121),(SCALE,4),(TABLE,48)):m.update({p+i:0xa5 for i in range(n)})
    put(m,ACTOR+0x31c,0 if c.gate==0 else GATE);m[GATE+0x120]=0 if c.gate==1 else 1 if c.gate==2 else 128
    put(m,ACTOR+0x14,c.xbits);put(m,ACTOR+0x1c,c.zbits);put(m,ACTOR+0xe4,c.offset,2)
    put(m,DESC,c.origin_x,2);put(m,DESC+4,c.origin_z,2);put(m,DESC+6,c.threshold,2);put(m,DESC+24,c.index);put(m,DESC+28,c.units);put(m,SCALE,SCALE_BITS)
    for i,p in enumerate(TABLE_WORDS):put(m,TABLE+4*i,p)
    return m

def effect(m,c,t):
    if t==QUERY:
        if c.mutation==1:
            put(m,ACTOR+0x14,0x42c60000);put(m,ACTOR+0x1c,0xc2c60000);put(m,ACTOR+0xe4,1,2);put(m,DESC+6,3,2)
            put(m,ACTOR+0x31c,0);m[GATE+0x120]=1
        if c.mutation in(1,2):put(m,DESC+28,0);put(m,SCALE,0x3f000000)
    if t==EVENT and c.mutation==3:put(m,ACTOR+0x31c,0);m[GATE+0x120]=1

def unsigned_float(value):
    converted=F(S(value))
    return F(converted+4294967296.0)if S(value)<0 else converted

def reference(initial,c):
    m=dict(initial);calls=[]
    def call(t,args):calls.append((t,tuple(map(U,args))));effect(m,c,t);return S(c.result)if t==QUERY else 0x12345678
    if c.caller:
        index=S(read(m,DESC+24))
        if index<0 or index>=12:return m,calls
        pointer=read(m,TABLE+4*index)
        if not pointer:return m,calls
        assert pointer==ENTRY,('Out-of-scope other callback',index)
        call(ENTRY,arguments(c))
    condition=read(m,ACTOR+0x31c)
    if not condition or m[condition+0x120]:return m,calls
    descriptor=arguments(c)[1];assert descriptor
    units=read(m,descriptor+28)
    if units:
        scale=F(unsigned_float(units)*FLOAT(read(m,SCALE)))
        query=call(QUERY,(H(read(m,descriptor,2)),H(read(m,descriptor+4,2)),int(FLOAT(read(m,ACTOR+0x14))),int(FLOAT(read(m,ACTOR+0x1c)))))
        threshold=F(F(F(H(read(m,descriptor+6,2)))*scale)-F(H(read(m,ACTOR+0xe4,2))))
        if F(query)<threshold:return m,calls
    call(EVENT,(ACTOR,0x2f,0,0xffffffff));call(CONFIG,(ACTOR,1,1,1,1,0,255,1));call(RESET,(ACTOR,));call(ANIMATE,(ACTOR,6))
    return m,calls

def external(m,c):
    home=STACK+c.phase;return{p:v for p,v in m.items()if not home-160<=p<home+256}

class Machine(FactoryOracle):
    def __init__(self,words,c):
        self.c=c
        if c.caller:
            text=(B/'conker/asm/18A8F0.s').read_text();a=text.index('glabel func_1515F270\n');z=text.index('endlabel func_1515F270',a)
            caller=tuple(int(m[1],16)for m in __import__('re').finditer(r'/\*\s+[0-9A-F]+\s+[0-9A-F]+\s+([0-9A-F]{8})\s+\*/',text[a:z]));assert len(caller)==18
            super().__init__(caller,fixture(c),c,entry=DISPATCH,s={},connected=dict(zip(range(ENTRY,ENTRY+312,4),words)),arguments=arguments(c))
        else:super().__init__(words,fixture(c),c,entry=ENTRY,s={},arguments=arguments(c))
    def record_call(self,t):
        count={ENTRY:2,QUERY:4,EVENT:4,CONFIG:8,RESET:1,ANIMATE:2};assert t in count,hex(t)
        a=tuple(map(U,self.arguments(count[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
    def hook(self,t):
        assert t!=ENTRY;effect(self.memory,self.c,t)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011
        self.r[2]=U(self.c.result)if t==QUERY else 0x12345678
    def verify(self):
        expected,calls=reference(fixture(self.c),self.c)
        assert external(self.memory,self.c)==external(expected,self.c),('public memory',self.c)
        assert self.calls==calls,('calls',self.c,self.calls,calls)
        return self

def corpus():
    seed=0
    for gate in range(4):
        for units in(0,1,100,255,65535,0x7fffffff,0x80000000,0x80000081,0xffffffff):
            for threshold in(-32768,-1,0,1,3,32767):
                for offset in(-32768,0,32767):
                    for result in(-2147483648,-1,0,1,64424508,2147483647):
                        seed+=1;origin=((-32768,32767),(1,-1),(0,0),(-1,128))[seed%4]
                        yield Case(gate,units,threshold,offset,result,origin_x=origin[0],origin_z=origin[1],mutation=seed%4,phase=8*(seed%2),seed=seed)
    for missing_gate in(0,2,3):
        yield Case(gate=missing_gate,missing=1)
    for mutation in range(4):
        for result in(0,1,64424508):yield Case(units=0x80000081,threshold=3,result=result,mutation=mutation)
    for index in(-1,6,12):
        for gate in range(4):
            for units in(0,100,0x80000081):yield Case(gate=gate,units=units,caller=1,index=index)

def main():
    assert not(O/'fc60-guest-v19.json').exists();original=tuple(struct.unpack('>78I',(O/'original-fc60-v8.bin').read_bytes()))
    d,refs=payload(O/'selected-fc60-v35-owner.o',FN);raw=tuple(bound_blob(d,refs,{n:SYMBOLS[n]for rows in refs.values()for _,n in rows}));assert raw==original
    n=0;coverage=set();callers=0
    for c in corpus():
        a,b=[Machine(w,c).run().verify()for w in(original,raw)]
        assert(a.memory,a.r,a.f,a.hi,a.lo,a.condition,a.calls)==(b.memory,b.r,b.f,b.hi,b.lo,b.condition,b.calls)
        n+=1;callers+=c.caller;coverage|=a.visits
        if n%1000==0:print(json.dumps(dict(guest_cases=n)),flush=True)
    result=dict(passed=True,cases=n,executions=2*n,real_dispatcher_cases=callers,target_words_covered=len(set(range(ENTRY,ENTRY+312,4))&coverage),raw_code_and_relocations_literal_original=True,entire_RAM_GPR_FPR_HILO_condition_and_calls_identical=True,independent_finite_RNE_reference_and_opaque_provider_mutations=True,unsigned_high_bit_double_rounding_preserved=True,caller='Original 18-word func_1515F270, table slot6 at 0x8008B0A8; V0 is not consumed',other_callbacks_or_geometry_implementation_claimed=False,NaN_traps_or_arbitrary_escaped_stack_aliases_claimed=False,source_installed=False,matching_credit=0)
    (O/'fc60-guest-v19.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
