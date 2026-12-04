"""Independent four-call contract and complete 80-byte preset representation."""
from dataclasses import dataclass
import struct
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_view_render_pass_oracle import STACK
ENTRY,CHANNEL,PROVIDER,AUDIO,CALLBACK=0x1500E8C0,0x15195AA8,0x15189900,0x1000FA64,0x1000EF40
FIRST,SECOND,RESOURCE,COEFFICIENT,SCENE,OUTPUT=0x800B0E00,0x800B0E04,0x800902E8,0x80096210,0x800BE9F0,0x70000
VALUES=(0,0x80000000,1,0x80000001,0x3E5B6DB7,0xBF000000,0x7F800000,0xFF800000,0x7FC12345,0x7FA12345,0x3F800000,0x7F7FFFFF)
U=lambda v:v&0xffffffff
@dataclass(frozen=True)
class Case:
    seed:int=0
    mutation:int=0
    scene:int=6
    phase:int=0

def fixture(c):
    m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-512,768)}
    for i in range(112):m[OUTPUT-16+i]=(i*29+c.seed*11+90)&255
    for addr,value in((FIRST,0x80000000+c.seed),(SECOND,0xffffffff-c.seed),(RESOURCE,0x81012340+4*c.seed),(SCENE,c.scene)):
        put(m,addr,value)
    for i in range(4):put(m,COEFFICIENT+4*i,VALUES[(c.seed+3*i)%len(VALUES)])
    return m

def service(m,c,index):
    if c.mutation&1 and index in(0,1):
        put(m,SECOND,read(m,SECOND)^0x01010101);put(m,RESOURCE,read(m,RESOURCE)^0x13570000)
        for i in range(4):put(m,COEFFICIENT+4*i,VALUES[(c.seed+index+5*i+1)%len(VALUES)])
    if c.mutation&2 and index==2:put(m,SCENE,7 if c.scene==6 else 6)

def packet(m):
    raw=bytearray(80)
    for offset,value in((0,0x34),(2,0x12),(4,0xffd8),(6,15),(56,155),(58,100),(68,41),(70,41)):struct.pack_into('>H',raw,offset,value)
    fixed={8:0x44480000,16:0x43c80000,20:0,24:0,28:0x43fa0000,32:0x41000000,36:0x40e00000,44:0,48:0x40a00000,52:0x40c00000,72:3,76:2}
    fixed.update({40:read(m,COEFFICIENT),60:read(m,COEFFICIENT+4),64:read(m,COEFFICIENT+8),12:read(m,COEFFICIENT+12)})
    for off,value in fixed.items():struct.pack_into('>I',raw,off,value)
    return bytes(raw)

def reference(initial,c):
    m=dict(initial);calls=[]
    for i,slot in enumerate((FIRST,SECOND)):
        calls.append((CHANNEL,tuple(map(U,(read(m,slot),read(m,RESOURCE),0,-1,0,i,0,-6)))))
        service(m,c,i)
    raw=packet(m);payload=STACK+c.phase-144+64
    calls.append((PROVIDER,(payload,1)))
    for i,v in enumerate(raw):m[OUTPUT+i]=v
    service(m,c,2)
    calls.append((AUDIO,(0x61f,52 if read(m,SCENE)==6 else 7,0,0,12000,1000,400,CALLBACK,0,0,72,0)))
    return m,calls,raw

def public(m):return{a:b for a,b in m.items()if not STACK-512<=a<STACK+768}
def cases():
    for seed in range(len(VALUES)):
        for mutation in range(4):
            for scene in (6,7,0,0xffffffff,0x80000006):yield Case(seed,mutation,scene,8*(seed&1))
