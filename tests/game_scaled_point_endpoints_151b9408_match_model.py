"""Compare semantic C's instructions to complete original retail instructions."""
from tools.experiments.game_scaled_point_endpoints_151b9408_match import *
from dataclasses import dataclass,replace
from tools.tests.game_owner_float_payload_oracle import FactoryOracle,data
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
import itertools,math

ENTRY,ROTATE,POINT=0x151b9408,0x150a8050,0x150a7960
ROOT,STATE_A,STATE_B,RENDER_A,RENDER_B,SEG_A,SEG_B=0x30000,0x80000,0x80200,0x50000,0x50100,0x60000,0x60100
GAIN,CLOCK,MARK=0x800aa568,0x800be9e4,0x70000
REGIONS=((ROOT,64),(STATE_A,0x190),(STATE_B,0x190),(RENDER_A,64),(RENDER_B,64),(SEG_A,96),(SEG_B,96),(GAIN,4),(CLOCK,4),(MARK,4))
WIRE_BYTES=sum(n for _,n in REGIONS)
U=lambda x:x&0xffffffff

@dataclass(frozen=True)
class Case:
    seed:int=0
    mutation:int=0
    phase:int=0
    point_index:int=0

def corpus():
    for seed,mutation in itertools.product(range(8),range(64)):
        yield Case(seed,mutation,(seed&1)*8,(seed+mutation)%10)
    for point_index in range(10):
        for mutation in(0,1,2,4,8,16,32,63):yield Case(point_index+11,mutation,(point_index&1)*8,point_index)

def matrix_seed(c):return tuple(bits(((i*5+c.seed*3)%29-14)*0.125)for i in range(16))
def point_values(c):
    values=(-0.0,0.0,0.75,-0.75,32767.75,-32768.75,40000.5,-40000.5,2147483520.0,-2147483648.0)
    return tuple(bits(values[(c.point_index+i*3)%10])for i in range(3))

def state_values(seed,stage=0):
    if stage:
        return {0x18:bits((seed%3-1)*0.5*(stage+1)),0x1c:bits((seed%4-2)*0.25*(stage+1)),
          0x38:bits((seed+stage)*-2.25),0x3c:bits((seed-stage)*1.75),0x40:bits((seed%5-2)*3.5*(stage+1)),0x170:bits(99.0+stage)}
    return {0x18:bits((0.0,-0.5,1.25,-2.0)[seed&3]),0x1c:bits((2.0,0.25,-1.5,-0.0)[seed&3]),
      0x38:bits((seed-7)*1.25),0x3c:bits((9-seed)*-0.75),0x40:bits((seed%5-2)*3.5),0x170:bits((seed%13-6)*0.125)}

def fixture(c):
    for i,(base,n)in enumerate(REGIONS):
        assert base+n<=STACK-0x600 or base>=STACK+0x188,('Heap/stack overlap',hex(base),n)
        for other,size in REGIONS[:i]:assert base+n<=other or other+size<=base
    m={STACK+i:(i*17+c.seed*13+0xa5)&255 for i in range(-0x600,0x180)}
    for base,n in REGIONS:m.update({base+i:(i*29+c.seed*11+base//256)&255 for i in range(n)})
    m[ROOT+0xe]=0;m[ROOT+0xf]=7;put(m,ROOT+0x10,200,2)
    put(m,ROOT+0x14,RENDER_A);put(m,ROOT+0x18,STATE_A);put(m,ROOT+0x1c,0 if c.seed%3==0 else SEG_A)
    put(m,ROOT+0x20,bits((0.5,-0.25,1.0,-0.0)[c.seed&3]))
    for base,seed in((STATE_A,c.seed),(STATE_B,c.seed+37)):
        for at,value in state_values(seed).items():put(m,base+at,value)
    for base in(SEG_A,SEG_B):
        for i,at in enumerate(range(0x34,0x4c,4)):put(m,base+at,bits((i+c.seed-4)*0.375))
    put(m,GAIN,0xbbda740e);put(m,CLOCK,1);put(m,MARK,0)
    return m

def effects(m,c,stage):
    if c.mutation&1:
        for at,value in state_values(c.seed,stage).items():put(m,STATE_A+at,value)
    if c.mutation&2:put(m,ROOT+0x18,STATE_B)
    if c.mutation&4:put(m,ROOT+0x14,RENDER_B if stage==1 else RENDER_A)
    if c.mutation&8:put(m,ROOT+0x1c,SEG_B if stage==1 else SEG_A if c.seed&1 else 0)
    if c.mutation&16:
        put(m,ROOT+0x20,bits((c.seed%5-2)*(0.75 if stage==1 else -0.5)))
        put(m,GAIN,(0x3b83126f,0xbc23d70a,0x80000000,0x3c23d70a)[(c.seed+stage)&3])
    if c.mutation&32:
        m[ROOT+3]^=0x55;m[RENDER_B+5]^=stage*7;m[SEG_A+7]^=stage*13;m[STATE_B+0x30]^=stage*3

def wire(m):return b''.join(data(m,p,n)for p,n in REGIONS)
def public(m):return wire(m)

def trunc(value):
    if not math.isfinite(value)or value<-2147483648 or value>=2147483648:return 0x80000000
    return U(math.trunc(value))

class Machine(FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,arguments=None,connected=None):
        self.observations=[];self.after_effects=[];self.call_arguments=[]
        super().__init__(words,dict(fixture(c)if memory is None else memory),c,entry=entry,arguments=(ROOT,)if arguments is None else arguments,connected=connected)
        self.before_r=self.r[:];self.before_f=self.f[:]
    def execute(self,w):
        if w>>26==17 and(w>>21&31)==16 and w&63==7:
            self.f[w>>6&31]=self.f[w>>11&31]^0x80000000;return
        if w>>26==17 and(w>>21&31)==16 and w&63==13:
            self.f[w>>6&31]=trunc(floating(self.f[w>>11&31]));return
        return super().execute(w)
    def record_call(self,target):
        assert target in(ROTATE,POINT),hex(target)
        args=tuple(map(U,self.arguments(4 if target==ROTATE else 7)))
        assert args[0]==U(self.r[29]+0x54),('matrix private address',target,args)
        if target==ROTATE:
            assert args[1:3]==(0,0);event=(0,*args[1:]);matrix=(0,)*16
        else:
            assert args[1:4]==(0,0xc3160000,0)and args[4:]==tuple(U(self.r[29]+i)for i in(0x94,0x98,0x9c)),args
            event=(0,*args[1:4],0,1,2);matrix=tuple(read(self.memory,args[0]+i*4)for i in range(16))
        self.call_arguments.append(args);self.calls.append((target,event));self.events.append(('CALL',target,event));self.observations.append((wire(self.memory),matrix))
    def hook(self,target):
        args=self.call_arguments[-1]
        if target==ROTATE:
            for i,value in enumerate(matrix_seed(self.case)):put(self.memory,args[0]+i*4,value)
            effects(self.memory,self.case,1)
        else:
            effects(self.memory,self.case,2)
            for address,value in zip(args[4:],point_values(self.case)):put(self.memory,address,value)
        self.after_effects.append(wire(self.memory))
        for i in range(4 if target==ROTATE else 7):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=0xdeadbeef

def words(version=17):return tuple(bound_blob(*payload(O/('candidate-v%d-owner.o'%version),FN),SYMBOLS))
def original_words():return struct.unpack('>150I',(O/'original-target.bin').read_bytes())
def preserved(m):return m.r[16:24]==m.before_r[16:24]and m.r[28:]==m.before_r[28:]and m.f[20:]==m.before_f[20:]
def public_state(m):return wire(m.memory),m.calls,m.observations,m.after_effects,m.r[2]
def full_state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.observations,m.trace,m.current_pc,m.delay_of,m.all_accesses)
def reference(c):
    m=Machine(original_words(),c);m.run();assert preserved(m)and m.r[2]==1;return m
