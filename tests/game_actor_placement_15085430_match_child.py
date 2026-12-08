"""Independent position reference with literal query wrapper and command queue.

Finite numeric operations use an IEEE single/RNE model. Raw byte/relocation
identity separately covers the retail FCSR, exception and fault schedule.
Geometry and the four setup services are explicit typed bounded providers.
"""
from tools.experiments.game_actor_placement_15085430_match import *
from dataclasses import dataclass
import itertools,math
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import TrackedCode
from tools.tests.game_animation_timeline_oracle import bits,floating,signed
ENTRY=0x15005818;QUERY=0x1510E7A4;WORLD=0x1510E950;QUEUE=0x1512D560
SERVICES=(0x15124B18,0x15125330,0x1512523C,0x15123070)
RECORDS,ACTORS,VECTOR,QUEUE_A,QUEUE_B=0x30000,0x60000,0x70020,0x90000,0xB0000
RECORD,ACTOR=0x9A0,0x32C
SIGNATURES={QUERY:14,WORLD:16,QUEUE:3,**dict.fromkeys(SERVICES,1)}
VOLATILE=(1,2,3,*range(4,16),24,25,31)
U=lambda n:n&0xFFFFFFFF
PATTERNS=(0,0x80000000,1,0x80000001,0x007FFFFF,0x00800000,0x3F800000,0xBF800000,
 0x7F7FFFFF,0xFF7FFFFF,0x7F800000,0xFF800000,0x7FC12345,0xFFC23456,0x7F812345,0xFF823456)
GLOBALS=(('D_800959F0',4),('D_800BE9F0',4),('D_800C35EA',1),('D_800C3600',0x60),('D_800DC2B0',4))
VECTOR_FIELDS=(0x27C,0x2A4,0x2B0,0x2BC,0x2E0,0x2EC,0x2F8,0x304)
@dataclass(frozen=True)
class Case:
    slot:int=0;cursor:int=0;gate:int=0;mutation:int=0;alias:int=0;phase:int=0;seed:int=0;actor_base:int=ACTORS
def record_address(c):return RECORDS+c.slot*RECORD
def actor_address(c):return c.actor_base+c.slot*ACTOR
def position_address(c):return VECTOR if not c.alias else record_address(c)+(0x27C,0x2F8,0x304,0x2A4,0x2EC)[c.alias-1]
def private(c,p):return STACK+c.phase-4096<=p<STACK+c.phase+256
def data(m,p,n):return bytes(m[p+i]for i in range(n))
def public_ranges(c=Case()):
    ranges=[(RECORDS-32,4*RECORD+64),(c.actor_base-32,4*ACTOR+64),(VECTOR-32,76),
            (QUEUE_A-32,4*0xB0+64),(QUEUE_B-32,4*0xB0+64)]
    ranges +=[(SYMBOLS[n]-16,size+32)for n,size in GLOBALS]
    points=sorted((p,p+n)for p,n in ranges);merged=[]
    for p,end in points:
        if merged and p<=merged[-1][1]:merged[-1]=(merged[-1][0],max(end,merged[-1][1]))
        else:merged.append((p,end))
    return tuple((p,end-p)for p,end in merged)
class PublicMemory(dict):
    def __init__(self,initial,c):
        super().__init__(initial);self.addresses=tuple(sorted(p for p in initial if not private(c,p)))
        self.positions={p:i for i,p in enumerate(self.addresses)}
        self.public_bytes=bytearray(initial[p]for p in self.addresses)
    def __setitem__(self,p,v):
        assert p in self,('Unmapped write',hex(p));v&=255
        if p in self.positions:self.public_bytes[self.positions[p]]=v
        super().__setitem__(p,v)
    def update(self,*args,**kw):
        for p,v in dict(*args,**kw).items():self[p]=v
    def validate_view(self):assert bytes(self[p]for p in self.addresses)==self.public_bytes,'Cached view drift'
    def snapshot(self):return hashlib.sha256(self.public_bytes).digest()
def xyz(seed,bias=0):
    return tuple(bits(v)for v in((seed%23-11)*0.25+bias,(seed%17-8)*0.5-bias,(seed%31-15)*0.75+bias))
def gate_values(gate):return ((0,0),(0x21,255),(0x80000000,1),(0x10021,255))[gate]
def fixture(c):
    home=STACK+c.phase;m={home+i:(i*17+c.seed*13+165)&255 for i in range(-4096,256)}
    for p,n in public_ranges(c):
        assert p+n<=home-4096 or p>=home+256
        m.update({p+i:((p+i)*29+c.seed*11+90)&255 for i in range(n)})
    for slot in range(4):
        r=RECORDS+slot*RECORD;a=c.actor_base+slot*ACTOR;m[r+0x23D]=slot
        for off in VECTOR_FIELDS:
            for j,value in enumerate(xyz(c.seed+slot+off,1.25)):put(m,r+off+4*j,value)
        for j,value in enumerate(xyz(c.seed+slot,23.5)):put(m,a+0x14+4*j,value)
        put(m,r+0x37C,PATTERNS[(c.seed+slot)&15]);put(m,r+0x5F0,U(0x10203041*c.seed+slot))
        for q in(QUEUE_A,QUEUE_B):put(m,q+slot*0xB0+0xAC,c.cursor)
    for j,value in enumerate(xyz(c.seed,-11.75)):put(m,position_address(c)+4*j,value)
    level,status=gate_values(c.gate);put(m,SYMBOLS['D_800BE9F0'],level);m[SYMBOLS['D_800C35EA']]=status
    put(m,SYMBOLS['D_800959F0'],bits(3.25));put(m,SYMBOLS['D_800DC2B0'],QUEUE_A)
    return m
def effect(m,c,t,args):
    r=record_address(c);a=actor_address(c)
    if t==WORLD:
        assert args[2]==args[6]==args[11]==args[12]==args[15]==0
        assert args[:2]==(r+0x644,r+0x648)and args[3:6]==(r+0x354,r+0x360,r+0x640)
        put(m,args[0],U(0x81234567+c.seed));put(m,args[3],bits((c.seed%19-9)*0.125))
        put(m,args[4],bits((c.seed%13-6)*0.25));put(m,args[5],U(0xF1234567^c.seed))
        for j,v in enumerate((0x8001+c.seed,0x7FFF-c.seed,0xFFFF-c.seed*17)):put(m,args[1]+2*j,v,2)
        if c.mutation&1:
            for j,v in enumerate(xyz(c.seed,99.25)):put(m,a+0x14+4*j,v)
        if c.mutation&2:
            for j,v in enumerate(xyz(c.seed,13.5)):put(m,r+0x2F8+4*j,v)
    elif t in SERVICES:
        assert args==(r,)
        if c.mutation&4:
            ordinal=SERVICES.index(t)
            put(m,r+0x37C,PATTERNS[(c.seed+ordinal*3)&15]);put(m,r+0x5F0,U(0x87654321+c.seed+ordinal))
            for j,off in enumerate((0x27C,0x2E0,0x2EC)):
                put(m,r+off,PATTERNS[(c.seed+j+ordinal)&15])
        if t==SERVICES[-1]and c.mutation&8:
            level,status=gate_values((c.gate+1)&3)
            put(m,SYMBOLS['D_800BE9F0'],level);m[SYMBOLS['D_800C35EA']]=status
            m[r+0x23D]=(c.slot+1)&3;put(m,SYMBOLS['D_800DC2B0'],QUEUE_B)
    else:raise AssertionError(('Unqualified service',hex(t)))
def query_arguments(m,r):
    x,y,z=(read(m,r+0x2F8+4*j)for j in range(3))
    return(r+0x644,r+0x648,r+0x354,r+0x360,r+0x640,0,x,y,z,y,0,0,read(m,SYMBOLS['D_800959F0']),y)
def queue_effect(m,args):
    r,command,payload=args
    def queue():return read(m,SYMBOLS['D_800DC2B0'])+m[r+0x23D]*0xB0
    q=queue();put(m,q+read(m,q+0xAC)*8,command)
    q=queue();put(m,q+read(m,q+0xAC)*8+4,payload)
    q=queue();put(m,q+0xAC,read(m,q+0xAC)+1)
    q=queue()
    if read(m,q+0xAC)==20:put(m,q+0xAC,0)
def reference(initial,c,observer=None):
    m=PublicMemory(initial,c);calls=[];observations=[];r=record_address(c);a=actor_address(c)
    def event(t,args):
        args=tuple(map(U,args));calls.append((t,args));observations.append((t,args,m.snapshot()))
        if observer:observer(t,args,m)
    m[r+0x23C]=1
    for j in range(3):put(m,r+0x2F8+4*j,read(m,position_address(c)+4*j))
    for dst in(0x27C,0x304):
        for j in range(3):put(m,r+dst+4*j,read(m,r+0x2F8+4*j))
    args=query_arguments(m,r);event(QUERY,args)
    world=args[:2]+(0,)+args[2:]+(0,);event(WORLD,world);effect(m,c,WORLD,world)
    for off in(0x358,0x35C):put(m,r+off,read(m,r+0x354))
    for j in range(3):put(m,r+0x2A4+4*j,read(m,a+0x14+4*j))
    for dst in(0x2BC,0x2B0):
        for j in range(3):put(m,r+dst+4*j,read(m,r+0x2A4+4*j))
    dx=bits(floating(read(m,r+0x2A4))-floating(read(m,r+0x2F8)))
    dz=bits(floating(read(m,r+0x2AC))-floating(read(m,r+0x300)))
    xx=bits(floating(dx)*floating(dx));zz=bits(floating(dz)*floating(dz))
    dy=bits(floating(read(m,r+0x2FC))-floating(read(m,r+0x354)))
    total=bits(floating(xx)+floating(zz));put(m,r+0x34C,dy);put(m,r+0x348,dy)
    put(m,r+0x374,bits(math.sqrt(floating(total))))
    for src,dst in((0x2BC,0x2E0),(0x2F8,0x2EC)):
        for j in range(3):put(m,r+dst+4*j,read(m,r+src+4*j))
    for t in SERVICES:event(t,(r,));effect(m,c,t,(r,))
    put(m,r+0x5F0,read(m,r+0x5F0)|4)
    if read(m,SYMBOLS['D_800BE9F0'])!=0x21 and m[SYMBOLS['D_800C35EA']]!=1:
        event(QUEUE,(r,5,0));queue_effect(m,(r,5,0))
        p=SYMBOLS['D_800C3600'];put(m,p+0xC,read(m,r+0x37C))
        event(QUEUE,(r,8,p));queue_effect(m,(r,8,p))
        event(QUEUE,(r,6,0));queue_effect(m,(r,6,0))
    m.validate_view();return m,calls,observations

# The caller supplies independent record, actor and private-vector pointers.
def record_address(c):return c.record
def actor_address(c):return c.actor
def position_address(c):return c.position
