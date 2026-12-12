"""Original-instruction constructor, ordered FP lanes and every retained public byte."""
from tools.experiments.game_textured_quad_factory_150e1ab0_match import *
from dataclasses import dataclass,replace
from tools.tests.game_owner_float_payload_oracle import FactoryOracle,data
from tools.tests.game_paired_float_approach_1505a250_oracle import Oracle as FloatOracle,bits,floating
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
import itertools
ENTRY,ALLOC,ANGLE,FREE=0x150e1ab0,0x15167a68,0x150484a0,0x1516979c
OUTA,OUTB,TEXA,TEXB,AUX,MARK=0x50000,0x51000,0x60000,0x61000,0x70000,0x71000
TABLE=SYMBOLS['D_8008CA4C'];POSITIVE_INDICES=(0,1,35,39,255);NEGATIVE_INDICES=(-32768,-32767,-1)
REGIONS=((OUTA,256),(OUTB,256),(TEXA,10),(TEXB,10),(AUX,32),(MARK,16))+tuple((TABLE+4*i,4)for i in POSITIVE_INDICES)
WIRE_BYTES=sum(n for _,n in REGIONS);PUBLIC_BYTES=WIRE_BYTES+4*len(NEGATIVE_INDICES)
DIMS=(0,1,2,31,255,256,32768,65535);MODES=(0,1,128,255);MUTATIONS=(0,1,2,4)
U=lambda v:v&0xffffffff
half=lambda v:((v&65535)^32768)-32768
FLOATS=tuple(tuple(bits(v)for v in row)for row in((1.,-2.,3.,-4.,5.,-6.),(-0.,0.,-0.,0.,-0.,0.),(0.,0.,0.,3.,4.,5.),(42.,-36.,.5,42.125,-36.25,.5000000596046448)))+((1,0x80000001,0x007fffff,0x00800000,0x00800001,0x807fffff),(0x7f7fffff,0xff7fffff,0x00800000,0xff7fffff,0x7f7fffff,0x00800001),(0x3f800001,0xbf800000,0x3f800000,0x3f800000,0xbf800001,0x3f800001),(0x80000000,1,0x80000001,0x80000001,0x00800000,0))
@dataclass(frozen=True)
class Case:
    pattern:int=0
    mode:int=0
    outcome:int=1
    mutation:int=0
    phase:int=0
    seed:int=0
    owner:int=AUX
    texture:int=0
    private:int=0

def root_args(c):
    p=c.pattern%8;a=[U(0x87654321+c.seed),*FLOATS[p],bits((p-3)*.25),0x80000000 if p&1 else 0,bits(2.+p*.125),bits(120.+p)]
    a +=[0xabcd0000|(0,1,0x7fff,0x8000,0xffff)[p%5],0x12340000|(c.texture&65535),0xabcdef00|(c.mode&255),0xabcd0000|(0x8000,1,0x7fff,0xffff)[p%4],0x56780000|(0x8000,0xffff,1,0x7fff)[p%4],c.owner,0xaabbcc00|((p*37+c.seed)&255),0x12345600|((p*71+c.seed)&255),(0,0x7fffffff,0x80000000,0xffffffff)[p%4],0xabcdef00|((p*19+128)&255),0x76543200|((p*29+255)&255)]
    forwarded=(0,0x80000000,1,0x80000001,0x3eaaaaab,0x7f7fffff);a +=[forwarded[(p+i)%6]for i in range(6)];assert len(a)==28;return tuple(map(U,a))

def corpus(native=False):
    for pattern,mode,outcome,mutation,phase in itertools.product(range(8),MODES,range(3),MUTATIONS,(0,8)):
        yield Case(pattern,mode,outcome,mutation,phase,(pattern+outcome)%4,(0,AUX,OUTA)[(pattern+mutation)%3],POSITIVE_INDICES[pattern%5])
    if native:return
    for mode in range(256):yield Case(2,mode,1,0,0,mode%4,AUX,255)
    for pattern,mode,outcome,phase,seed in itertools.product((0,4),(0,1),(1,2),(0,8),(0,1)):
        yield Case(pattern,mode,outcome,0,phase,seed,AUX,NEGATIVE_INDICES[seed],1)

def fixture(c,uniform=False):
    m={STACK+i:(0xa5 if uniform else(i*17+c.seed*13+165)&255)for i in range(-0x800,0x200)}
    regions=REGIONS+tuple((TABLE+4*i,4)for i in NEGATIVE_INDICES)
    for j,(base,n)in enumerate(regions):
        assert base+n<=STACK-0x800 or base>=STACK+0x208
        for prior,size in regions[:j]:assert base+n<=prior or prior+size<=base
        for i in range(n):m[base+i]=(i*29+c.seed*11+base//256)&255
    for i,index in enumerate(POSITIVE_INDICES+NEGATIVE_INDICES):put(m,TABLE+4*index,TEXA if(i+c.seed)%2==0 else TEXB)
    for tex,off in((TEXA,0),(TEXB,5)):
        put(m,tex+6,DIMS[(c.pattern+off)%8],2);put(m,tex+8,DIMS[(c.pattern+off+3)%8],2)
    return m

def wire(m):return b''.join(data(m,p,n)for p,n in REGIONS)
def public(m):return{a:v for a,v in m.items()if not STACK-0x800<=a<STACK+0x200}
class Machine(FloatOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,arguments=None,connected=None):
        self.root_home=STACK+c.phase;self.root_args=None;self.root_entries=[];self.boundary_wires=[];self.after_wires=[];self.angle_count=0;self.output=0
        args=root_args(c)if arguments is None else arguments
        FactoryOracle.__init__(self,words,dict(fixture(c)if memory is None else memory),c,entry=entry,s={},arguments=args,connected=connected)
        self.before_r=self.r[:];self.before_f=self.f[:]
        if entry==ENTRY:self.root_args=tuple(args);self.root_entries.append((self.root_args,wire(self.memory)))
    def record_call(self,target):
        if target==ENTRY:
            self.root_home=self.r[29];self.root_args=tuple(map(U,self.arguments(28)));self.root_entries.append((self.root_args,wire(self.memory)));self.events.append(('ROOT',target,self.root_args));return
        assert target in(ALLOC,ANGLE,FREE),hex(target)
        args=tuple(map(U,(self.f[12],self.f[14])))if target==ANGLE else tuple(map(U,self.arguments(6 if target==ALLOC else 1)))
        self.calls.append((target,args));self.events.append(('CALL',target,args));self.boundary_wires.append(wire(self.memory))
    def hook(self,target):
        c=self.case;a=self.calls[-1][1];assert self.root_args is not None
        if target==ALLOC:
            assert a==(11,0,256,1,255,1),a;self.output=(0,OUTA,OUTB)[c.outcome]
            if self.output:self.memory[self.output+1]=0;self.memory[self.output+12]=255
            if c.mutation&1:
                put(self.memory,TABLE+4*half(self.root_args[12]),TEXB);put(self.memory,TEXB+6,read(self.memory,TEXB+6,2)+7,2);self.memory[AUX+3]^=0x5a
            if c.private:
                put(self.memory,self.root_home+12*4,1);put(self.memory,self.root_home+16*4,0 if c.seed else AUX);put(self.memory,self.root_home+2*4,0x3e800000)
            put(self.memory,MARK,1);answer=self.output;fanswer=None
        elif target==ANGLE:
            self.angle_count+=1;assert self.angle_count in(1,2)
            if self.angle_count==1:
                if c.mutation&2:
                    put(self.memory,self.output+0x94,0x3f400000);put(self.memory,TEXA+8,read(self.memory,TEXA+8,2)^0x2222,2)
                if c.private:put(self.memory,self.root_home+5*4,0xc0800000);put(self.memory,self.root_home+2*4,0x3e800000)
            else:
                if c.mutation&4:
                    put(self.memory,self.output+0x98,0xc0a00000);put(self.memory,self.output+0xd4,0x6b2d,2);put(self.memory,TABLE+4*half(self.root_args[12]),TEXA)
                if c.private:
                    put(self.memory,self.root_home+13*4,0);put(self.memory,self.root_home+12*4,U(-1 if c.seed else -32768))
            put(self.memory,MARK+4,self.angle_count);fanswer=U((0x3f000000 if self.angle_count==1 else 0xbf000000)+c.seed*0x4000);put(self.memory,MARK+8,fanswer);answer=0xa5000002
        else:
            assert a==(self.output,),a;put(self.memory,MARK+12,a[0])
            if c.mutation&4:self.memory[self.output+0xdb]=0x7b
            answer=0x87654321;fanswer=None
        for i in range(4):put(self.memory,U(self.r[29]+4*i),0xb5000000+i)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(answer)
        if fanswer is not None:self.f[0]=fanswer
        self.after_wires.append(wire(self.memory))

def original_words():return struct.unpack('>153I',(O/'original-target.bin').read_bytes())
def raw_words():return tuple(bound_blob(*payload(O/'candidate-v16-owner.o',FN),SYMBOLS))
def normal_words():return tuple(bound_blob((O/'derived-v12.bin').read_bytes(),{int(k):v for k,v in json.loads((O/'derived-v12-relocations.json').read_bytes()).items()},SYMBOLS))
def preserved(m):return m.r[16:24]==m.before_r[16:24]and m.r[28:]==m.before_r[28:]and m.f[20:]==m.before_f[20:]
def public_state(m):return(public(m.memory),m.calls,m.boundary_wires,m.after_wires,m.root_entries,m.r[2])
def full_state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.boundary_wires,m.after_wires,m.root_entries,m.trace,m.current_pc,m.delay_of,m.all_accesses)
