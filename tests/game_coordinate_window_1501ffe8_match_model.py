"""Independent signed-coordinate window model with sequential public aliases."""
from tools.experiments.game_coordinate_window_1501ffe8_match import *
from dataclasses import dataclass,replace
from functools import lru_cache
import itertools
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_animation_timeline_oracle import bits
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_view_render_pass_oracle import STACK

ENTRY=0x1501FFE8;KEYS=0x128000;KEY_PTR=KEYS+256;OUTPUT=0x12C000
REGIONS=((KEYS,768),(OUTPUT,96));WIRE_BYTES=864
SAVED=(*range(16,24),28,29,30,31)
u32=lambda x:x&0xFFFFFFFF
s32=lambda x:((x&0xFFFFFFFF)^0x80000000)-0x80000000
s16=lambda x:((x&65535)^32768)-32768
PALETTE=(-32768,-32767,-1024,-257,-256,-129,-128,-1,0,1,127,128,255,256,257,1024,32766,32767)
@dataclass(frozen=True)
class Case:
    seed:int=0
    frame:int=0
    count:int=4
    pattern:int=0
    phase:int=0
    alias:int=0

def cases():
    seed=0
    for frame,count,pattern,phase,alias in itertools.product((-3,0,1,2,4,7),(0,1,2,4,8,0x80000000,0xFFFFFFFF,0x7FFFFFFF),range(3),(0,8),range(4)):
        seed+=1;yield Case(seed,frame,count,pattern,phase,alias)
    for frame,count,phase in itertools.product((0x7FFFFFFD,0x7FFFFFFE,0x7FFFFFFF,0x80000000,0x80000001),(0,0x7FFFFFFF,0x80000000,0xFFFFFFFF),(0,8)):
        seed+=1;yield Case(seed,frame,count,seed%3,phase,0)

def destination(c):return(OUTPUT,KEY_PTR,KEY_PTR+4,KEY_PTR+16)[c.alias]
def native_ordinary(c):return c.alias==0 and -3<=s32(c.frame)<=7
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+0xA5)&255 for i in range(-256,512)}
    for p,n in REGIONS:m.update({p+i:(i*29+c.seed*11+0x5A)&255 for i in range(n)})
    for k in range(96):
        for axis in range(3):put(m,KEYS+8*k+2*axis,PALETTE[(k*5+axis+c.seed+c.pattern*7)%len(PALETTE)],2)
    return m
def public(m):return{p:v for p,v in m.items()if not STACK-256<=p<STACK+512}
def wire(m):return b''.join(bytes(m[p+i]for i in range(n))for p,n in REGIONS)
def reference(initial,c,output=None,key_pointer=KEY_PTR):
    m=dict(initial);out=destination(c)if output is None else output
    previous=s32(c.frame-1)
    if previous>=0:first=previous;flags=7;length=3;dst=0
    else:first=s32(c.frame);flags=6;length=2;dst=1
    if s32(c.frame+2)<s32(c.count):flags|=8;length+=1
    limit=s32(first+length)
    if first<limit:
        for j in range(length):
            for axis in range(3):
                p=u32(key_pointer+8*(first+j)+2*axis)
                put(m,u32(out+12*(dst+j)+4*axis),bits(float(s16(read(m,p,2)))))
    if not flags&1:
        for axis in range(3):put(m,u32(out+4*axis),read(m,u32(out+12+4*axis)))
    if not flags&8:
        for axis in range(3):put(m,u32(out+36+4*axis),read(m,u32(out+24+4*axis)))
    return m,flags

class Oracle(FactoryOracle):
    def __init__(self,words,memory,c,entry=ENTRY,connected=None,arguments=None):
        args=(destination(c),KEY_PTR,u32(c.frame),u32(c.count))if arguments is None else arguments
        super().__init__(words,memory,c,entry=entry,s={},connected=connected,arguments=args)
        self.c=c;self.initial=dict(self.memory);self.before=self.r[:];self.before_f=self.f[:]
    def record_call(self,target):raise AssertionError(('unexpected leaf call',hex(target)))
    def hook(self,target):raise AssertionError(('unexpected leaf hook',hex(target)))

@lru_cache(None)
def roots():
    original=struct.unpack('>232I',(O/'original-target.bin').read_bytes())
    raw=tuple(bound_blob(*payload(O/'candidate-v12c-owner.o',FN),SYMBOLS))
    fitted=tuple(bound_blob(*payload(O/'selected-v16-generated.o',FN),SYMBOLS));assert original==fitted
    return original,raw,fitted

def run(words,c):
    m=Oracle(words,fixture(c),c);m.run();expected,answer=reference(m.initial,c)
    assert public(m.memory)==public(expected),(c,'public model')
    assert m.r[2]==answer,(c,'return',m.r[2],answer)
    assert all(m.r[i]==m.before[i]for i in SAVED)and m.f[20:]==m.before_f[20:],(c,'saved ABI')
    return m

def main():
    dest=O/'model-smoke-v18.json';assert not dest.exists()
    for c in itertools.islice(cases(),12):
        a,b,f=[run(w,c)for w in roots()];assert a.memory==b.memory==f.memory
    row=dict(passed=True,smoke_cases=12,wire_bytes=WIRE_BYTES,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
