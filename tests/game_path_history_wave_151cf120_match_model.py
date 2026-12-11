"""Original-MIPS-derived history fixtures and private raw-C execution checks."""
from tools.experiments.game_path_history_wave_151cf120_match import *
from dataclasses import dataclass
from tools.tests.game_owner_float_payload_oracle import FactoryOracle,data
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
import itertools
ENTRY,SINE=0x151cf120,0x15047d60
ROOT,STATE_A,STATE_B,RECORDS_A,RECORDS_B=0x30000,0x80000,0x80200,0x50000,0x51000
PHASE_SCALE,AMPLITUDE_SCALE,RATE,CLOCK,MARK=0x800ab014,0x800ab018,0x800ab01c,0x800be9a4,0x70000
REGIONS=((ROOT,160),(STATE_A,64),(STATE_B,64),(RECORDS_A,1000),(RECORDS_B,1000),(PHASE_SCALE,4),(AMPLITUDE_SCALE,4),(RATE,4),(CLOCK,4),(MARK,4))
WIRE_BYTES=sum(n for _,n in REGIONS);U=lambda x:x&0xffffffff
SCENARIOS=((1,-128,0,0,0.0),(2,-1,1,1,1.0),(3,0,2,2,4.0),(4,1,0,1,8.0),(4,2,0,2,100.0),(4,3,3,2,1.25),(8,8,5,5,2.5),(8,127,2,3,-1.0),(1,2,0,0,-1.0),(2,2,0,0,-1.0),(8,7,7,-1,0.0),(8,7,0,0,0.125),(8,2,0,6,100.0),(8,2,6,7,-0.25),(8,3,0,3,-10.0),(8,3,2,0,4.0),(8,7,7,4,-1.0),(25,25,24,24,3.0),(25,25,7,7,1000.0))
@dataclass(frozen=True)
class Case:
    seed:int=0
    mutation:int=0
    phase:int=0
    scenario:int=0
def corpus():
    for scenario in range(len(SCENARIOS)):
        masks=range(64)if scenario<17 else(0,1,2,4,8,16,32,63)
        for mask in masks:yield Case(scenario+11,mask,(scenario&1)*8,scenario)
def fixture(c):
    for i,(base,n)in enumerate(REGIONS):
        assert base+n<=STACK-0x600 or base>=STACK+0x188,('Heap/stack overlap',base,n)
        for other,size in REGIONS[:i]:assert base+n<=other or other+size<=base
    m={STACK+i:(i*17+c.seed*13+0xa5)&255 for i in range(-0x600,0x180)}
    for base,n in REGIONS:m.update({base+i:(i*29+c.seed*11+base//256)&255 for i in range(n)})
    cap,count,first,last,limit=SCENARIOS[c.scenario]
    m[ROOT+0x25]=cap;m[ROOT+0x2c]=count&255;m[ROOT+0x2d]=first&255;m[ROOT+0x2e]=last&255
    put(m,ROOT+0x1e,0x10,2);m[ROOT+0x24]=3;m[ROOT+0x2f]=m[ROOT+0x30]=0
    put(m,ROOT+0x94,RECORDS_A);put(m,ROOT+0x98,STATE_A)
    for base,seed in ((STATE_A,c.seed),(STATE_B,c.seed+37)):
        put(m,base+0x20,bits(limit if base==STATE_A else limit+3.5));put(m,base+0x24,bits((seed%9-4)*0.375))
    lengths=(0.0,0.25,1.0,2.0,-0.5,-0.0,4.0,0.75)
    for base in (RECORDS_A,RECORDS_B):
        for i in range(25):
            for component in range(3):put(m,base+i*40+component*4,bits((i*3+component+c.seed-15)*(0.5 if base==RECORDS_A else -0.25)))
            length=0.0 if c.scenario==9 else lengths[(i+c.seed)%8]
            put(m,base+i*40+0xc,bits(length));put(m,base+i*40+0x14,bits(7.25+i+c.seed))
    for at,value in ((PHASE_SCALE,0x3c47e282),(AMPLITUDE_SCALE,0x3d199999),(RATE,0xbf358107),(CLOCK,bits(1.0)),(MARK,0)):put(m,at,value)
    return m
def wire(m):return b''.join(data(m,p,n)for p,n in REGIONS)
def sine_value(c,stage):return bits(((c.seed+stage*3)%19-9)*0.125)
def effects(m,c,stage):
    cap=SCENARIOS[c.scenario][0]
    if stage==1:
        if c.mutation&1:put(m,ROOT+0x98,STATE_B)
        if c.mutation&2:put(m,ROOT+0x94,RECORDS_B)
        if c.mutation&4:m[ROOT+0x2d]=(m[ROOT+0x2d]+1)%cap
    if c.mutation&8:put(m,STATE_A+0x24,bits((stage+c.seed%7)*-0.625));m[ROOT+3]=(m[ROOT+3]^(stage*7))&255
    if c.mutation&16:put(m,RECORDS_A+((c.seed+stage)%cap)*40+0xc,bits((stage%4-1)*0.75))
    if c.mutation&32:
        put(m,PHASE_SCALE,bits(0.5));put(m,AMPLITUDE_SCALE,bits(-0.25));put(m,RATE,bits((stage%5-2)*0.5));put(m,CLOCK,bits(-0.75));put(m,MARK,stage)
        m[STATE_B+3]=(m[STATE_B+3]^(stage*11))&255;m[RECORDS_B+0x10]=(m[RECORDS_B+0x10]^(stage*13))&255
class Machine(FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,arguments=None,connected=None):
        self.observations=[];self.after_effects=[]
        super().__init__(words,dict(fixture(c)if memory is None else memory),c,entry=entry,arguments=(ROOT,)if arguments is None else arguments,connected=connected)
        self.before_r=self.r[:];self.before_f=self.f[:]
    def record_call(self,target):
        assert target==SINE,hex(target);args=(self.f[12],);self.calls.append((target,args));self.events.append(('CALL',target,args));self.observations.append(wire(self.memory))
    def hook(self,target):
        assert target==SINE;stage=len(self.calls);assert stage<=25,('Unbounded history',self.case)
        effects(self.memory,self.case,stage);self.after_effects.append(wire(self.memory))
        for i in range(4):self.put(self.r[29]+i*4,0xb5000000+i,4)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.f[:20]=[0xa5000000+i for i in range(20)];self.f[0]=sine_value(self.case,stage);self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=0xdeadbeef
def original_words():return struct.unpack('>152I',(O/'original-target.bin').read_bytes())
def raw_words(version):return tuple(bound_blob(*payload(O/('candidate-v%d-owner.o'%version),FN),SYMBOLS))
def preserved(m):return m.r[16:24]==m.before_r[16:24]and m.r[28:]==m.before_r[28:]and m.f[20:]==m.before_f[20:]
def public_state(m):return wire(m.memory),m.calls,m.observations,m.after_effects,m.r[2]
def full_state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.observations,m.trace,m.current_pc,m.delay_of,m.all_accesses)
def reference(c):
    m=Machine(original_words(),c);m.run();assert preserved(m)and m.r[2]==1;return m
