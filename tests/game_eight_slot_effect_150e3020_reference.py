"""Independent initialization, first-free-slot and provider mutation contract."""
from dataclasses import dataclass
from functools import lru_cache
import struct
from tools.tests.game_animation_timeline_oracle import bits,floating,signed
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_view_render_pass_oracle import STACK

ENTRY,ALLOCATE = 0x150E3020,0x15167A68
EFFECT,OTHER,MARK = 0x30000,0x60000,0x70000
TABLE,COEFFICIENT = 0x800D99D0,0x800A1030
U=lambda v:v&0xFFFFFFFF
H=lambda v:((v&65535)^32768)-32768
INTEGER_VALUES=(0,1,0xFFFFFFFF,0x7FFFFFFF,0x80000000,16777215,16777216,16777217,0xFEFFFFFF,0xFF000000)
FLOAT_VALUES=(0,0x80000000,1,0x80000001,0x3E800000,0xBF000000,0x7F800000,0xFF800000,0x7FC12345,0x3F800000)

@dataclass(frozen=True)
class Case:
    seed:int=0
    mask:int=0
    outcome:int=1
    mutation:int=0
    phase:int=0
    alias:int=0

@lru_cache(None)
def constant():
    from tools.experiments import game_eight_slot_effect_150e3020_match as p
    from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
    data=(p.B/'conker/build/conker.us.elf').read_bytes()
    return struct.unpack_from('>I',data,elf_slot_offset(data,COEFFICIENT,4))[0]

def arguments(c):
    integers=[INTEGER_VALUES[(c.seed+i*3)%len(INTEGER_VALUES)]for i in range(7)]
    floats=[FLOAT_VALUES[(c.seed+i*3)%len(FLOAT_VALUES)]for i in range(4)]
    selector=(0,1,0x7FFF,0x8000,0xFFFF,0xABCDEF80)[c.seed%6]
    return tuple(U(v)for v in (*integers[:7],floats[0],integers[c.seed%7],*floats[1:],INTEGER_VALUES[(c.seed+7)%len(INTEGER_VALUES)],selector))

def effect_address(c):
    return (EFFECT,STACK+c.phase+0x10,STACK+c.phase+0x40)[c.alias]

def fixture(c,args=None):
    m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-512,768)}
    for base,length in ((EFFECT-32,192),(OTHER-32,0x900),(MARK,16),(TABLE-16,64)):
        m.update({base+i:(i*29+c.seed*11+90)&255 for i in range(length)})
    for i in range(8):put(m,TABLE+4*i,OTHER+0x100*i if c.mask>>i&1 else 0)
    put(m,COEFFICIENT,constant());put(m,MARK,0)
    for i,value in enumerate(arguments(c)if args is None else args):put(m,STACK+c.phase+4*i,value)
    return m

def service(m,c):
    put(m,MARK,1)
    if c.mutation==1:
        for i in range(8):put(m,TABLE+4*i,OTHER+0x100*i if(c.mask^0xA5)>>i&1 else 0)
        put(m,COEFFICIENT,read(m,COEFFICIENT)^0x00800000)
    elif c.mutation==2:
        for i in range(8):put(m,TABLE+4*i,0 if i==(c.seed&7)else OTHER+0x100*i)
        put(m,COEFFICIENT,0x80000000 if c.seed&1 else 0x7FC12345)
    if c.outcome:
        base=effect_address(c);m[base]=0x27;m[base+1]=0;m[base+12]=255
        put(m,base+0x58,0xA5C30000+c.seed)

def reference(initial,c,args=None):
    assert c.alias==0
    a=arguments(c)if args is None else args
    m=dict(initial);calls=[(ALLOCATE,(39,0,128,1,255,1))];service(m,c)
    if not c.outcome:return m,calls,0
    base=effect_address(c)
    for offset,value,size in ((0x4C,0,4),(0x50,0,4),(0x54,read(m,COEFFICIENT),4),(0x6C,0,4),(0x70,0,1),(0x71,0,1),(0x74,0,4),(0x7C,a[13],2),(0x78,a[12],4)):
        put(m,base+offset,value,size)
    for i in range(6):put(m,base+0x10+4*i,bits(float(signed(a[i]))))
    for offset,index in ((0x28,9),(0x2C,10),(0x30,11),(0x34,7),(0x3C,8),(0x40,6)):
        put(m,base+offset,a[index])
    put(m,base+0x38,bits(float(signed(a[1]))));put(m,base+0x44,0);put(m,base+0x4A,0,2)
    for slot in range(8):
        if read(m,TABLE+4*slot)==0:
            put(m,TABLE+4*slot,base);m[base+0x48]=slot;break
    else:m[base+0x48]=0
    return m,calls,base

def public(m):return{a:b for a,b in m.items()if not STACK-512<=a<STACK+768}

def cases():
    for seed in range(16):
        for mask in tuple((1<<i)-1 for i in range(9))+(0x55,0xAA,0xFE):
            for outcome in (0,1):
                for mutation in (0,1,2):yield Case(seed,mask,outcome,mutation,8*(seed&1))
