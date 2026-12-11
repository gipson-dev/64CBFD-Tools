"""Original-instruction vectors for paired construction and retained byte copies."""
from tools.experiments.game_phase_effect_pair_15108850_match import *
from dataclasses import dataclass
from tools.tests.game_owner_float_payload_oracle import FactoryOracle,data
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
import itertools
ENTRY,FACTORY,CHILD,COPY=0x15108850,0x1513b5e0,0x1516037c,0x10022ec0
OUT_A,OUT_B,CHILD_OUT,MARK=0x50000,0x54000,0x60000,0x70000
REGIONS=((OUT_A,0x1400),(OUT_B,0x1400),(CHILD_OUT,96),(MARK,8))
WIRE_BYTES=sum(n for _,n in REGIONS)
SOURCE_WORDS=(0,0x30000,0x7fffffff,0xffffffff)
BUFFER_BYTES=(0,4,0x120,0x1180)
U=lambda v:v&0xffffffff

@dataclass(frozen=True)
class Case:
    seed:int=0
    outcome:int=7
    mutation:int=0
    phase:int=0

def corpus():
    for seed,outcome,mutation,phase in itertools.product(range(4),range(8),range(8),(0,8)):yield Case(seed,outcome,mutation,phase)
    for outcome,phase in itertools.product(range(8),(0,8)):yield Case(1,outcome,8,phase)

def fixture(c,uniform=False):
    m={STACK+i:(0xa5 if uniform else(i*17+c.seed*13+0xa5)&255)for i in range(-0x600,0x180)}
    for base,n in REGIONS:
        assert base+n<=STACK-0x600 or base>=STACK+0x188
        m.update({base+i:(i*29+c.seed*11+base//256)&255 for i in range(n)})
    for i,(base,n)in enumerate(REGIONS):
        for other,size in REGIONS[:i]:assert base+n<=other or other+size<=base
    return m

def wire(memory):return b''.join(data(memory,base,n)for base,n in REGIONS)

class Machine(FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,arguments=None,connected=None):
        self.factory_count=0;self.descriptors=[];self.copy_packets=[];self.headers=[];self.boundary_wires=[];self.after_wires=[];self.root_home=STACK+c.phase
        super().__init__(words,dict(fixture(c)if memory is None else memory),c,entry=entry,s={},arguments=(SOURCE_WORDS[c.seed%4],)if arguments is None else arguments,connected=connected)
        self.before_r=self.r[:];self.before_f=self.f[:]
    def record_call(self,target):
        assert target in(FACTORY,CHILD,COPY),hex(target)
        args=tuple(map(U,self.arguments(3 if target==COPY else 5)));self.calls.append((target,args));self.events.append(('CALL',target,args));self.boundary_wires.append(wire(self.memory))
        if target==FACTORY:
            self.factory_count+=1;assert self.factory_count<=2
            assert args[1:]==(1,36,255,1),args
            self.descriptors.append(data(self.memory,args[0],60))
        elif target==CHILD:
            assert args[2:]==(4,255,1),args
            self.headers.append((data(self.memory,args[0],6),data(self.memory,U(args[0]-4),4)))
        else:
            assert args[2]in(4,36),args
            self.copy_packets.append(data(self.memory,args[1],args[2]))
    def hook(self,target):
        c=self.case;a=self.calls[-1][1]
        if target==FACTORY:
            which=self.factory_count;success=bool(c.outcome&(1 if which==1 else 4));out=OUT_A if which==1 or c.mutation&4 else OUT_B
            if success:
                packet=self.descriptors[-1]
                for i,b in enumerate(packet):self.memory[out+16+i]=b
                put(self.memory,out+0x50,BUFFER_BYTES[c.seed%4])
            if c.mutation&1:self.memory[a[0]]=self.memory[a[0]]^0x55
            if which==1 and c.mutation&8:put(self.memory,self.root_home,0x88776655)
            put(self.memory,MARK,which);answer=out if success else 0
        elif target==CHILD:
            if c.outcome&2:
                packet=data(self.memory,a[0],6)
                for i,b in enumerate(packet):self.memory[CHILD_OUT+i]=b
                answer=CHILD_OUT
            else:answer=0
            if c.mutation&2:
                put(self.memory,U(a[0]-4),OUT_B);self.memory[a[0]+4]^=0x11
            put(self.memory,MARK+4,a[1])
        else:
            packet=data(self.memory,a[1],a[2])
            for i,b in enumerate(packet):self.memory[a[0]+i]=b
            answer=a[0]
        for i in range(4):put(self.memory,U(self.r[29]+i*4),0xb5000000+i)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(answer);self.after_wires.append(wire(self.memory))

def original_words():return struct.unpack('>153I',(O/'original-target.bin').read_bytes())
def raw_words():return tuple(bound_blob(*payload(O/'candidate-v9-owner.o',FN),SYMBOLS))
def normal_words():return tuple(bound_blob((O/'derived-v10.bin').read_bytes(),{int(k):v for k,v in json.loads((O/'derived-v10-relocations.json').read_bytes()).items()},SYMBOLS))
def preserved(m):return m.r[16:24]==m.before_r[16:24]and m.r[28:]==m.before_r[28:]and m.f[20:]==m.before_f[20:]
def public_state(m):return(wire(m.memory),m.calls,m.descriptors,m.headers,m.copy_packets,m.boundary_wires,m.after_wires,m.r[2])
def full_state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.descriptors,m.headers,m.copy_packets,m.boundary_wires,m.after_wires,m.trace,m.current_pc,m.delay_of,m.all_accesses)
