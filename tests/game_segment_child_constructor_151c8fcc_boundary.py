from tools.experiments import game_segment_child_constructor_151c8fcc_packet as target_packet
"""Bound the constructor's real factory/copy chain and copied incoming-home tail.

This remains private screening evidence. No source, guards or matching credit
are installed by this module. The lower allocator remains an explicit provider.
"""
from dataclasses import dataclass, replace
from pathlib import Path
import hashlib, itertools, json, struct, sys
R = target_packet.ROOT
O = target_packet.OUT
from tools.tests.test_game_actor_triangle_transform_match import TriangleOracle
from tools.tests.test_game_table_range_loader import STACK
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import symbol_rows

ENTRY, FACTORY, LOWER, COPY = 0x151C8FCC, 0x151407D0, 0x1513D524, 0x10022EC0
COUNTER, P0, P1, OBJECT = 0x800DC9F0, 0x20000, 0x21000, 0x24000
u32 = lambda v: v & 0xFFFFFFFF

def put(m, p, v, n=4):
    m.update({p+i: b for i, b in enumerate((v & ((1 << (8*n))-1)).to_bytes(n, "big"))})

def get(m, p, n=4):
    return int.from_bytes(bytes(m[p+i] for i in range(n)), "big")

def bytes_at(m, p, n):
    return bytes(m[p+i] for i in range(n))

def public(m):
    return {p: v for p, v in m.items() if not STACK-0x800 <= p < STACK+0x100}

@dataclass(frozen=True)
class Case:
    values: tuple = (0x87654321, 0xABCDEF12, 0xBEEF0080, 0xA50000FF,
                     0x12345678, 0xFACE0001, 0xDEAD00FE, 0x80000000)
    success: int = 1
    alias: int = 0
    phase: int = 0
    pattern: int = 0
    mutation: int = 0

def args(c):
    owner, red, green, blue, leaf, flag, channel, context = c.values
    first = OBJECT+0x20 if c.alias == 2 else P0
    second = first if c.alias == 1 else OBJECT+0x34 if c.alias == 3 else P1
    return tuple(map(u32, (owner, first, second, red, green, blue, leaf, flag, channel, context)))

def fixture(c):
    m = {STACK+c.phase+i: (i*37+83+c.pattern*29)&255 for i in range(-0x800,0x100)}
    for base, n in ((P0-16,64),(P1-16,64),(OBJECT-16,0x220),(COUNTER-8,20)):
        m.update({base+i:(i*19+41+c.pattern*71)&255 for i in range(n)})
    a = args(c)
    patterns = ((0,0x80000000,0x3F800000),(0x7FC12345,0x7F800001,0xFF800000),
        (1,0x80000001,0x7F7FFFFF),(0x12345678,0x87654321,0xFFFFFFFF),
        (0x3F000000,0xBF800000,0x42200000),(0x7F800000,0xFFC54321,0x00800000))
    for i, v in enumerate(patterns[c.pattern%len(patterns)]): put(m,a[1]+i*4,v)
    for i, v in enumerate(patterns[(c.pattern+1)%len(patterns)]): put(m,a[2]+i*4,v)
    for i, v in enumerate(a[4:]): put(m,STACK+c.phase+0x10+i*4,v)
    for i, v in enumerate((0x41F0CCCD,0x3E99999A,0x358637BD)): put(m,0x800AAC70+i*4,v)
    put(m,COUNTER,(0,0x7FFFFFFF,0xFFFFFFFF)[c.pattern%3])
    return m

def lower_effect(m,c,a):
    # This provider may change public inputs/counter after their values were
    # captured. It does not inspect or mutate unpassed private frame bytes.
    if c.mutation:
        put(m,args(c)[1],0xDEADBEEF)
        put(m,COUNTER,0xFFFFFFFF)

def reference(initial,c,raw):
    m = dict(initial); a=args(c); frame=STACK+c.phase-240
    desc=bytearray(bytes_at(m,frame+0x38,88))
    source=bytearray(bytes_at(m,frame+0x90,100))
    def set_at(b,o,v,n=4): b[o:o+n]=(v&((1<<(8*n))-1)).to_bytes(n,"big")
    desc[0:2]=bytes((0x15,3))
    set_at(desc,2,0x3403,2); set_at(desc,4,300,2)
    set_at(desc,8,0);set_at(desc,12,0)
    desc[16:20]=bytes((a[3]&255,a[4]&255,a[5]&255,255))
    set_at(desc,20,0);set_at(desc,24,0)
    desc[28:40]=bytes_at(m,a[1],12);desc[40:52]=bytes_at(m,a[2],12)
    for off in (52,56,60):set_at(desc,off,0x3F800000)
    set_at(desc,64,0x424D2006 | (0x01000000 if a[7]&255 else 0))
    desc[68:72]=bytes((255,255,0,6));set_at(desc,72,a[6])
    for off,v in ((0,0x41F0CCCD),(4,0x41F0CCCD),(8,0x42200000),(12,0x42200000),
        (16,0),(20,0),(24,0x3F800000),(28,0x3E99999A),(32,0x358637BD),(72,0x3F800000)):
        set_at(source,off,v)
    source[84:89]=b"\0"*5
    if raw:set_at(source,96,a[0])
    lower=(0,0,0,1,0,100,a[8]&255,a[9])
    if c.success:
        for i,b in enumerate(desc):m[OBJECT+0x18+i]=b
    lower_effect(m,c,lower)
    if c.success:
        for i,b in enumerate(source):m[OBJECT+0x110+i]=b
        put(m,OBJECT+0x154,0);put(m,OBJECT+0x169,1,1)
        put(m,COUNTER,get(m,COUNTER)+1)
        put(m,OBJECT+0x170,a[0])
    return public(m),bytes(desc),bytes(source),lower,OBJECT if c.success else 0

def load():
    rom=(R/"conker/conker.us.bin").read_bytes()
    pins=json.loads((O/"baseline/fingerprints.json").read_bytes())["inputs"]
    assert hashlib.sha256(rom).hexdigest()==pins["conker/conker.us.bin"]
    original=tuple(struct.unpack(">115I",(O/"original-function.bin").read_bytes()))
    elf=(O/"baseline/conker/build/conker.us.elf").read_bytes()
    symbols={n:row[1] for _,n,row,_ in symbol_rows(elf) if n}
    data,refs=payload(O/"selected-snapshot-owner.o","func_151C8FCC")
    raw=tuple(bound_blob(data,refs,symbols));assert len(raw)==115
    helpers={}
    for name,entry,off,n in (("factory",FACTORY,0x16DC80,53),("copy",COPY,0x22EC0,11)):
        words=struct.unpack_from(">"+str(n)+"I",rom,off)
        helpers.update(zip(range(entry,entry+n*4,4),words))
        (O/("replay-boundary-original-"+name+".bin")).write_bytes(rom[off:off+n*4])
    return original,raw,helpers

class Oracle(TriangleOracle):
    def __init__(self,words,c,helpers,unsafe_tail=False):
        self.case=c;self.observed=[];self.unsafe_tail=unsafe_tail
        super().__init__(words,fixture(c),entry=ENTRY,arguments=args(c),phase=c.phase,connected=helpers)
        self.initial_gpr=self.r[:];self.initial_fpr=self.f[:]
    def execute(self,w):
        if w>>26==32:
            rs,rt=w>>21&31,w>>16&31;off=w&65535
            if off&0x8000:off-=65536
            self.r[rt]=u32((self.get(u32(self.r[rs]+off),1)^128)-128);self.r[0]=0
        else:super().execute(w)
    def record_call(self,t):
        if t==FACTORY:
            a=self.arguments(10)
            if self.unsafe_tail:put(self.memory,a[0]+96,0xD15EA5ED)
            record=(t,tuple(a[1:2]+a[3:]),bytes_at(self.memory,a[2],88),bytes_at(self.memory,a[0],100))
        elif t==LOWER:
            a=self.arguments(9)
            record=(t,tuple(a[1:]),bytes_at(self.memory,a[0],88))
        else:
            assert t==COPY,hex(t)
            dst,src,n=self.r[4:7]
            assert n in(4,100)
            record=(t,dst,n,bytes_at(self.memory,src,n))
        self.calls.append(record);self.events.append(("CALL",t,record[1:]))
    def hook(self,t):
        assert t==LOWER,hex(t)
        a=self.arguments(9)
        if self.case.success:
            desc=bytes_at(self.memory,a[0],88)
            for i,b in enumerate(desc):self.put(OBJECT+0x18+i,b,1)
        lower_effect(self.memory,self.case,a)
        for i in range(4):self.put(self.r[29]+i*4,0xB5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+i for i in range(20)]
        self.r[2]=OBJECT if self.case.success else 0

def check(words,c,helpers,raw=False,unsafe=False):
    initial=fixture(c);wanted,desc,src,lower,result=reference(initial,c,raw)
    m=Oracle(words,c,helpers,unsafe_tail=unsafe).run()
    assert m.r[2]==result,(c,raw,"return")
    actual=public(m.memory)
    assert actual==wanted,(c,raw,"public",[(hex(p),actual.get(p),v)for p,v in wanted.items()if actual.get(p)!=v][:12])
    assert m.r[29]==STACK+c.phase
    assert m.f[20:]==m.initial_fpr[20:]
    factory=m.calls[0]
    a=args(c)
    assert factory[1]==(100,0,0,0,0,1,a[8]&255,a[9])
    assert factory[2]==desc and factory[3]==src,(c,raw,"factory buffers")
    assert m.calls[1]==(LOWER,lower,desc)
    if c.success:
        assert m.calls[2]==(COPY,OBJECT+0x110,100,src)
        assert m.calls[3]==(COPY,OBJECT+0x170,4,a[0].to_bytes(4,"big"))
    else:assert len(m.calls)==2
    return m

def cases():
    for field in(1,2,3,5,6):
        for byte,success in itertools.product(range(256),(0,1)):
            vals=list(Case().values);vals[field]=0xABCDEF00|byte
            yield Case(tuple(vals),success,byte%4,8 if byte&2 else 0,byte%6,byte&1)
    for pattern,alias,phase,success,mutation in itertools.product(range(6),range(4),(0,8),(0,1),(0,1)):
        vals=list(Case().values);vals[0]=(0,0x80000000,0xFFFFFFFF)[pattern%3]
        vals[4]=(0,0x80000000,0xFFFFFFFF)[(pattern+1)%3]
        vals[7]=(0,0x80000000,0xFFFFFFFF)[(pattern+2)%3]
        yield Case(tuple(vals),success,alias,phase,pattern,mutation)
