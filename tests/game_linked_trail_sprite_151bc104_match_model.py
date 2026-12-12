"""Original-instruction cases for three requests, allocation paths and retained copies."""
from tools.experiments.game_linked_trail_sprite_151bc104_match import *
from dataclasses import dataclass
from tools.tests.game_owner_float_payload_oracle import FactoryOracle,data
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
import itertools
ENTRY,FIRST,TRAIL,CHILD,COPY=0x151bc104,0x15134908,0x15147a80,0x15163414,0x10022ec0
ROOT,OUT_FIRST,OUT_TRAIL,PAY_A,PAY_B,OUT_CHILD,MARK=0x30000,0x50000,0x54000,0x58000,0x59000,0x60000,0x70000
GLOBAL_NAMES=('D_80082FA0','D_8008FD8C','D_800AA830','D_800DCA24')
GLOBAL_SIZES=(4,1,4,4)
REGIONS=((ROOT,128),(OUT_FIRST,256),(OUT_TRAIL,256),(PAY_A,64),(PAY_B,64),(OUT_CHILD,128),(MARK,16))+tuple((SYMBOLS[n],size)for n,size in zip(GLOBAL_NAMES,GLOBAL_SIZES))
WIRE_BYTES=sum(n for _,n in REGIONS)
GATES=((0,0),(1,4),(2,0),(0,5),(-1,-1),(-2147483648,-128),(2147483647,127),(1,127))
PRIORITIES=(0xabcdef00,0x87,0xff,0x12345680)
CONTEXTS=(0,1,0x7fffffff,0xffffffff)
U=lambda v:v&0xffffffff
@dataclass(frozen=True)
class Case:
    gate:int=0
    outcome:int=7
    mutation:int=0
    phase:int=0
    seed:int=0
def corpus():
    for gate,outcome,mutation,phase in itertools.product(range(8),range(8),range(8),(0,8)):
        yield Case(gate,outcome,mutation,phase,(gate+outcome)%4)
    for gate,outcome,phase in itertools.product((0,4),range(8),(0,8)):
        yield Case(gate,outcome,16,phase,1)
def fixture(c,uniform=False):
    m={STACK+i:(0xa5 if uniform else(i*17+c.seed*13+0xa5)&255)for i in range(-0x700,0x200)}
    for j,(base,n)in enumerate(REGIONS):
        assert base+n<=STACK-0x700 or base>=STACK+0x208
        for other,size in REGIONS[:j]:assert base+n<=other or other+size<=base
        m.update({base+i:(i*29+c.seed*11+base//256)&255 for i in range(n)})
    for off,values in((0x14,(0x3f800000,0xc0200000,0x80000000,0x00800000)),(0x18,(0,0x3f000000,0xc0000000,0x3f800001)),(0x1c,(0x7f7fffff,0xbf400000,0x00000001,0x3fc00000))):put(m,ROOT+off,values[c.seed%4])
    m[ROOT+0x3b]=(0,0x7f,0x80,0xff)[c.seed%4]
    count,mode=GATES[c.gate];put(m,SYMBOLS['D_80082FA0'],count);put(m,SYMBOLS['D_8008FD8C'],mode,1)
    put(m,SYMBOLS['D_800AA830'],(0x3f800000,0xbf000000,0x80000000,0x3f800001)[c.seed%4]);put(m,SYMBOLS['D_800DCA24'],(0x40000000,0,1,0x3fc00000)[c.seed%4]);return m
def wire(m):return b''.join(data(m,base,n)for base,n in REGIONS)
class Machine(FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,arguments=None,connected=None):
        self.requests=[];self.headers=[];self.copy_packets=[];self.boundary_wires=[];self.after_wires=[];self.root_home=STACK+c.phase;self.copy_count=0
        args=(ROOT,PRIORITIES[c.seed%4],CONTEXTS[c.seed%4])if arguments is None else arguments
        super().__init__(words,dict(fixture(c)if memory is None else memory),c,entry=entry,s={},arguments=args,connected=connected)
        self.before_r=self.r[:];self.before_f=self.f[:]
    def record_call(self,target):
        assert target in(FIRST,TRAIL,CHILD,COPY),hex(target);count={FIRST:4,TRAIL:11,CHILD:15,COPY:3}[target];args=tuple(map(U,self.arguments(count)))
        self.calls.append((target,args));self.events.append(('CALL',target,args));self.boundary_wires.append(wire(self.memory))
        if target in(FIRST,TRAIL):self.requests.append((target,data(self.memory,args[0],28)))
        elif target==CHILD:self.headers.append(data(self.memory,args[0],6))
        else:
            assert args[2]in(8,36),args;self.copy_packets.append(data(self.memory,args[1],args[2]))
    def hook(self,target):
        c=self.case;a=self.calls[-1][1]
        if target==FIRST:
            success=bool(c.outcome&1)
            if success:
                self.memory[a[0]+0x16]|=2;packet=data(self.memory,a[0],28)
                for i,b in enumerate(packet):self.memory[OUT_FIRST+0x10+i]=b
            if c.mutation&1:
                self.memory[a[0]+0x19]^=0x55;self.memory[ROOT+0x3b]^=0x55
                for off,value in((0x14,0xc0000000),(0x18,0x40600000),(0x1c,0x3f400000)):put(self.memory,ROOT+off,value)
                put(self.memory,SYMBOLS['D_80082FA0'],0x7fffffff);put(self.memory,SYMBOLS['D_8008FD8C'],127,1)
            if c.mutation&16:put(self.memory,self.root_home+4,0x88776655);put(self.memory,self.root_home+8,0xa1234567)
            put(self.memory,MARK,1);answer=OUT_FIRST if success else 0
        elif target==TRAIL:
            success=bool(c.outcome&2);output=OUT_FIRST if c.mutation&2 else OUT_TRAIL;payload=PAY_B if c.mutation&2 else PAY_A
            if success:
                packet=data(self.memory,a[0],28)
                for i,b in enumerate(packet):self.memory[output+0x10+i]=b
                put(self.memory,output+0x98,payload)
            if c.mutation&2:
                self.memory[a[0]]^=0x80;self.memory[ROOT+0x3b]^=0x33;put(self.memory,ROOT+0x14,0x3e800000)
            if c.mutation&16:put(self.memory,self.root_home+4,0x765432e1);put(self.memory,self.root_home+8,0x81223344)
            put(self.memory,MARK+4,1);answer=output if success else 0
        elif target==CHILD:
            success=bool(c.outcome&4)
            if success:
                packet=data(self.memory,a[0],6)
                for i,b in enumerate(packet):self.memory[OUT_CHILD+i]=b
            if c.mutation&4:self.memory[a[0]+4]^=0x11;self.memory[ROOT+0x3b]^=0x0f
            put(self.memory,MARK+8,1);answer=OUT_CHILD if success else 0
        else:
            packet=data(self.memory,a[1],a[2])
            for i,b in enumerate(packet):self.memory[a[0]+i]=b
            self.copy_count+=1;put(self.memory,MARK+12,self.copy_count);answer=a[0]
        for i in range(4):put(self.memory,U(self.r[29]+i*4),0xb5000000+i)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(answer);self.after_wires.append(wire(self.memory))
def original_words():return struct.unpack('>155I',(O/'original-target.bin').read_bytes())
def raw_words():return tuple(bound_blob(*payload(O/'candidate-v32-owner.o',FN),SYMBOLS))
def normal_words():return tuple(bound_blob((O/'derived-v33.bin').read_bytes(),{int(k):v for k,v in json.loads((O/'derived-v33-relocations.json').read_bytes()).items()},SYMBOLS))
def preserved(m):return m.r[16:24]==m.before_r[16:24]and m.r[28:]==m.before_r[28:]and m.f[20:]==m.before_f[20:]
def public_state(m):return(wire(m.memory),m.calls,m.requests,m.headers,m.copy_packets,m.boundary_wires,m.after_wires,m.r[2])
def full_state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.requests,m.headers,m.copy_packets,m.boundary_wires,m.after_wires,m.trace,m.current_pc,m.delay_of,m.all_accesses)
