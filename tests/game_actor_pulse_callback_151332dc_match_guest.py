"""Independent pulse reference with literal trig/copy providers and return poisoning."""
from tools.experiments.game_actor_pulse_callback_151332dc_match import *
from dataclasses import dataclass,replace
import itertools,math
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.test_game_actor_burst_consumer_match import TrackedCode
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating
ENTRY=0x151332dc;TRIG=0x151423d8;COPY=0x10022ec0;ACTOR=0x50000;TABLE=0x8009a220;STEP=0x800be9a4;TICKS=0x800be9e4;U=lambda x:x&0xffffffff
PROGRAMS={n:struct.unpack('>'+str(row['words'])+'I',(O/'interfaces-v3'/(n+'.bin')).read_bytes()) for n,row in json.loads((O/'interfaces-v3.json').read_bytes())['captures'].items()}
TABLE_WORDS=struct.unpack('>65I',(O/'interfaces-v3/trig65.bin').read_bytes())
@dataclass(frozen=True)
class Case:
    rotation:int=0;pulse:int=24;initial_phase:int=0;heading:int=0;rate:int=0;tick:int=1;step:int=0x3f000000;field14:int=0x3e000000;radius:int=0x40500000;real:int=1;mutation:int=0;after_flags:int=24;seed:int=0;phase:int=0
def data(m,p,n):return bytes(m[p+i] for i in range(n))
def fop(op,a,b):
    a,b=floating(a),floating(b)
    return bits(a+b if op=='+' else a-b if op=='-' else a*b)
def public(m,c):return {p:v for p,v in m.items() if not STACK+c.phase-512<=p<STACK+c.phase+128}
def fixture(c):
    home=STACK+c.phase;m={home+i:(i*17+c.seed*13+165)&255 for i in range(-512,128)}
    m.update({ACTOR-32+i:(i*29+c.seed*11+90)&255 for i in range(32+0x180+32)})
    for off,value in ((0x10,c.radius),(0x14,c.field14),(0x20,bits(3.25)),(0x24,bits(-2)),(0x28,bits(.125)),(0x2c,bits(2)),(0x30,bits(3)),(0x34,bits(4)),(0x38,bits(-9)),(0x3c,bits(2.5)),(0x40,0x80000000),(0x50,bits(.125)),(0x54,bits(-.25)),(0x58,bits(.5)),(0x60,0x08001234|(c.rotation&0x40)),(0x134,bits(1.25)),(0x138,bits(3.5)),(0x13c,bits(-4.75)),(0x144,c.rate)):
        put(m,ACTOR+off,U(value))
    m[ACTOR+0x148]=c.pulse&255;m[ACTOR+0x149]=c.initial_phase&255;m[ACTOR+0x14a]=c.heading&255
    put(m,STEP,c.step);put(m,TICKS,U(c.tick))
    for i,w in enumerate(TABLE_WORDS):put(m,TABLE+4*i,w)
    return m
def snapshot(m):return data(m,ACTOR-32,32+0x180+32),read(m,STEP),read(m,TICKS),tuple(read(m,TABLE+4*i) for i in range(65))
def effect(m,c,ordinal):
    if not (c.mutation>>ordinal&1):return
    for i,off in enumerate((0x10,0x14,0x20,0x24,0x28,0x2c,0x30,0x34,0x38,0x3c,0x40,0x50,0x54,0x58,0x134,0x138,0x13c,0x144)):
        put(m,ACTOR+off,bits(((i+ordinal*3+c.seed)%19-9)*.125))
    m[ACTOR+0x148]=c.after_flags&255;m[ACTOR+0x149]^=0x3a;m[ACTOR+0x14a]=(c.heading+73+ordinal*11)&255
    put(m,STEP,bits(-.25));put(m,TICKS,0x87654321)
    for i in range(65):put(m,TABLE+4*i,bits(((i+ordinal)%17-8)*.125))
def trig(m,angle):
    a=angle&255;idx=64-(a&63) if a&64 else a&63;value=read(m,TABLE+4*idx)
    return value if a&192 in (0,192) else value^0x80000000
def mock_sample(c,ordinal):return (bits(.75),bits(-.5),0x80000000,bits(1.25))[(c.seed+ordinal)%4]
def reference(initial,c):
    m=dict(initial);calls=[];observations=[];copies=[];ordinal=0
    def call(angle):
        nonlocal ordinal
        a=(angle&255,);calls.append((TRIG,a));observations.append((TRIG,a,snapshot(m)))
        value=trig(m,angle) if c.real else mock_sample(c,ordinal)
        effect(m,c,ordinal);ordinal+=1;return value
    for off in (0x2c,0x30,0x34):put(m,ACTOR+off,0x3f800000)
    if read(m,ACTOR+0x60)&64:
        for r,v in ((0x20,0x50),(0x24,0x54),(0x28,0x58)):put(m,ACTOR+r,fop('+',read(m,ACTOR+r),fop('*',read(m,ACTOR+v),read(m,STEP))))
    product=fop('*',0x44100000,read(m,ACTOR+0x144));assert math.isfinite(floating(product)) and -(1<<31)<=math.trunc(floating(product))<(1<<31)
    phase=(m[ACTOR+0x149]+U(math.trunc(floating(product)))*read(m,TICKS))&255;m[ACTOR+0x149]=phase
    if phase>=128:
        a=(ACTOR+0x38,ACTOR+0x134,12);calls.append((COPY,a));observations.append((COPY,a,snapshot(m)));blob=data(m,a[1],12);copies.append((*a,blob))
        for i,b in enumerate(blob):m[a[0]+i]=b
        m[ACTOR+0x149]=0;m[ACTOR+0x148]&=0xe7
    else:
        sample=call(phase-64);wave=fop('*',fop('*',fop('-',0x3f800000,read(m,ACTOR+0x14)),fop('-',0x3f800000,read(m,ACTOR+0x144))),sample)
        if m[ACTOR+0x148]&8:
            plus,minus=fop('+',0x3f800000,wave),fop('-',0x3f800000,wave)
            for off,weight in ((0x2c,plus),(0x30,minus),(0x34,plus)):put(m,ACTOR+off,fop('*',read(m,ACTOR+off),weight))
            put(m,ACTOR+0x3c,fop('-',read(m,ACTOR+0x138),fop('*',wave,read(m,ACTOR+0x10))))
        if m[ACTOR+0x148]&16:
            plus,minus=fop('+',0x3f800000,wave),fop('-',0x3f800000,wave)
            quarter=call(m[ACTOR+0x14a]-64);sample=call(m[ACTOR+0x14a])
            for off,weight in ((0x2c,minus),(0x30,plus),(0x34,minus)):put(m,ACTOR+off,fop('*',read(m,ACTOR+off),weight))
            displacement=fop('*',wave,read(m,ACTOR+0x10))
            put(m,ACTOR+0x38,fop('-',read(m,ACTOR+0x134),fop('*',displacement,sample)))
            put(m,ACTOR+0x40,fop('+',read(m,ACTOR+0x13c),fop('*',displacement,quarter)))
    return m,calls,observations,copies,1
class ProviderCode(TrackedCode):
    def __getitem__(self,pc):
        if pc in self.owner.provider_returns:
            target,ordinal=self.owner.provider_returns.pop(pc);self.owner.provider_return(target,ordinal)
        return super().__getitem__(pc)
class Machine(FactoryOracle):
    def __init__(self,words,c):
        self.c=c;self.provider_returns={};self.copies=[];self.trig_ordinal=0;code={}
        for name,t in (('memcpy',COPY),*([('func_151423D8',TRIG)] if c.real else [])):code.update(zip(range(t,t+4*len(PROGRAMS[name]),4),PROGRAMS[name]))
        super().__init__(words,fixture(c),c,entry=ENTRY,s=SYMBOLS,arguments=(ACTOR,),connected=code)
        self.before=self.r[:];self.before_f=self.f[:];self.initial=dict(self.memory);self.code=ProviderCode(self.code,self)
    def execute(self,w):
        if w>>26==17 and w>>21&31==16 and w&63==7:
            self.f[w>>6&31]=self.f[w>>11&31]^0x80000000;return
        return super().execute(w)
    def record_call(self,t):
        assert t in (TRIG,COPY),hex(t);a=tuple(map(U,self.arguments(1 if t==TRIG else 3)));self.calls.append((t,a));self.events.append(('CALL',t,a));self.observations.append((t,a,snapshot(self.memory)))
        if t==COPY:
            self.copies.append((*a,data(self.memory,a[1],a[2])));self.provider_returns[self.r[31]]=(t,0)
        elif self.c.real:self.provider_returns[self.r[31]]=(t,self.trig_ordinal);self.trig_ordinal+=1
    def provider_return(self,t,ordinal):
        value=self.f[0] if t==TRIG else self.r[2]
        if t==TRIG:effect(self.memory,self.c,ordinal)
        for r in (1,2,3,*range(4,16),24,25,31):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+r for r in range(20)];self.hi,self.lo,self.condition=0xa5000010,0xa5000011,True
        if t==TRIG:self.f[0]=value
        else:self.r[2]=value
    def hook(self,t):
        assert t==TRIG and not self.c.real;ordinal=self.trig_ordinal;self.trig_ordinal+=1;effect(self.memory,self.c,ordinal)
        for r in (1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+r for r in range(20)];self.f[0]=mock_sample(self.c,ordinal);self.hi,self.lo,self.condition=0xa5000010,0xa5000011,True
    def verify(self):
        m,calls,observations,copies,result=reference(self.initial,self.c)
        assert public(self.memory,self.c)==public(m,self.c),('public',self.c)
        assert self.calls==calls and self.observations==observations and self.copies==copies,('calls',self.c)
        assert self.r[2]==result and not self.provider_returns
        assert self.r[16:24]==self.before[16:24] and self.r[26:]==self.before[26:] and self.f[20:]==self.before_f[20:]
        return self
def streams():return (struct.unpack('>141I',(O/'original-target.bin').read_bytes()),tuple(bound_blob(*payload(O/'selected-v13-owner.o',FN),SYMBOLS)),tuple(bound_blob(*payload(O/'selected-v13-generated.o',FN),SYMBOLS)))
def state(m):return (m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.observations,m.copies,m.trace)
def corpus():
    for i,(rot,pulse,phase,real,mutation,frame) in enumerate(itertools.product((0,64),(0,8,16,24),(0,63,64,127,128,129,255),(0,1),(0,7),(0,8))):
        yield Case(rotation=rot,pulse=pulse,initial_phase=phase,heading=i&255,real=real,mutation=mutation,after_flags=(0,8,16,24)[(i//3)%4],seed=i,phase=frame)
    for h in range(256):yield Case(rotation=64,pulse=24,initial_phase=h&127,heading=h,real=1,seed=h)
    for i,(rate,tick,phase) in enumerate(itertools.product((bits(-2097152),bits(2097152),bits(-1),bits(-.5),0,0x80000000,bits(.125),bits(.5),bits(1)),(0,1,0x7fffffff,0x80000000,0xffffffff),(0,127,255))):
        yield Case(rotation=64,pulse=24,rate=rate,tick=tick,initial_phase=phase,heading=i&255,seed=i,step=(0,0x80000000,bits(-.25),bits(3))[i%4],field14=(0,bits(1),bits(-1))[i%3])
def main():
    dest=O/'guest-v15.json';assert not dest.exists();programs=streams();seen=set();provider_seen={TRIG:set(),COPY:set()};count=0
    for c in corpus():
        models=[Machine(words,c).run().verify() for words in programs];assert state(models[0])==state(models[2])
        seen|={p for p in models[0].visits if ENTRY<=p<ENTRY+564}
        for t,n in ((TRIG,27),(COPY,11)):provider_seen[t]|={p for p in models[0].visits if t<=p<t+4*n}
        count+=1
        if count%300==0:print(json.dumps(dict(guest_cases=count)),flush=True)
    assert len(seen)==141 and len(provider_seen[TRIG])==27 and len(provider_seen[COPY])==11
    q=dict(passed=True,cases=count,executions=count*3,all141_root27_trig11_copy_words_visited=True,all_actor_guard_bytes_globals_table_calls_and_returns_match_independent_reference=True,normalized_complete_states_equal=True,
        actual_provider_return_ABI_poisoning=True,full_heading_byte_sweep=True,phase_boundary_and_wrap_edges=True,finite_truncation_limits_checked=True,all_pulse_flags_and_live_helper_mutations_checked=True,actual_trig_table_and_pure_provider_cases=True,
        mutation_and_mock_trig_cases_are_explicit_extensions=True,raw_private_spill_physical_identity_not_claimed=True,no_hardware_FCSR_acceptance_claimed=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
