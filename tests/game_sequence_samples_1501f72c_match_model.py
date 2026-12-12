"""Independent ordered float32 lookup/interpolation model and controlled providers."""
from tools.experiments.game_sequence_samples_1501f72c_match import *
from dataclasses import dataclass,replace
from functools import lru_cache
import itertools,math
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.game_paired_float_approach_1505a250_oracle import divide
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_view_render_pass_oracle import STACK

ENTRY,UPDATE,MATRIX=0x1501F72C,0x15020878,0x1501FFE8
COUNT_TABLE,RUNTIME_TABLE,KEY_TABLE,SCALE=0x800C35C8,0x800C3A50,0x800C3868,0x800969D0
ROWS=(0x120000,0x121000);ALTROWS=0x122000
RUNTIMES=(0x124000,0x125000);ALTRUNTIME=0x126000
KEYS,ALTKEYS,FIRST,ALTFIRST,CUBIC,ALTCUBIC,OUTPUT,FRAME,MARK=(0x128000,0x129000,0x12A000,0x12B000,0x130000,0x131000,0x12C000,0x12C040,0x12D000)
REGIONS=(*[(p,64)for p in(*ROWS,ALTROWS)],*[(p,30*64)for p in(*RUNTIMES,ALTRUNTIME)],(KEYS,256),(ALTKEYS,256),(FIRST,512),(ALTFIRST,512),(CUBIC,512),(ALTCUBIC,512),(OUTPUT,48),(FRAME,16),(MARK,16),(0x800C3500,0x700),(SCALE,32))
WIRE_BYTES=sum(n for _,n in REGIONS)
SAVED=(*range(16,24),28,29,30,31)
S={n:SYMBOLS[n]for n in('D_800C35C8','D_800C3A50','D_800C3868','D_800969D0','func_15020878','func_1501FFE8')}
PALETTE=(0,0x80000000,0x3F800000,0xBF800000,0x7FC12345,0x7F812345,0x7F800000,0xFF800000)
@dataclass(frozen=True)
class Case:
    seed:int=0
    group:int=0
    index:int=0
    count:int=4
    time:int=0x3FC00000
    flag:int=0
    cached:int=255
    mode:int=0
    alias:int=0
    pattern:int=0
    phase:int=0

def cases():
    seed=0
    values=tuple(bits(v)for v in(-1.,-0.,0.5,3.,12.,math.inf))+(0x7FC12345,)
    for group,index,count,time,flag,cached in itertools.product(range(2),(0,1,29),(1,2,8),values,(0,1),(0,255)):
        seed+=1;yield Case(seed,group,index,count,time,flag,cached,phase=8*(seed&1))
    for flag,mode,alias,pattern in itertools.product((0,1,0x8000,0xFFFF),range(8),range(5),range(2)):
        seed+=1;yield Case(seed,seed&1,(0,1,29)[seed%3],(1,2,8)[seed%3],(bits(1.5),bits(3.))[seed&1],flag,255,mode,alias,pattern,8*(seed&1))
    for count,time,flag in itertools.product((0,0x7FFF,0x8000,0xFFFF),(bits(1.5),0x7FC12345),(0,1)):
        seed+=1;yield Case(seed,seed&1,1,count,time,flag,255,phase=8*(seed&1))

def destination(c):
    return(OUTPUT,OUTPUT+4,RUNTIMES[c.group]+64*c.index+8,SCALE,FIRST)[c.alias]

def native_ordinary(c):
    return c.count in(1,2,8)and c.flag==0 and c.alias in(0,2)

def matrix_values(c):
    return tuple(PALETTE[(c.seed+i)%8]if c.pattern and i%4==0 else bits(float((c.seed+3*i)%19-9))for i in range(12))

def fill_first(m,p,count,time):
    for i in range(128):put(m,p+4*i,bits(float(i)))
    # Additional width probes map precisely the read addresses in a valid large
    # sorted table. They are guest-only and excluded from the native wire corpus.
    low,high=0,count-1
    for _ in range(20):
        if high<low:break
        middle=(low+high)//2
        for k in(middle,middle+1):put(m,p+4*k,bits(float(k)))
        value=floating(time)
        if value<float(middle):high=middle-1
        else:low=middle+1
        if float(middle)<=value<=float(middle+1):break
    else:raise AssertionError('Fixture search not bounded')

def fixture(c):
    m={STACK+i:(i*17+c.seed*13+0xA5)&255 for i in range(-1024,1024)}
    for p,n in REGIONS:m.update({p+i:(i*29+c.seed*11+0x5A)&255 for i in range(n)})
    for group in range(2):
        put(m,COUNT_TABLE+4*group,ROWS[group]);put(m,RUNTIME_TABLE+4*group,RUNTIMES[group])
        for index in range(30):put(m,KEY_TABLE+120*group+4*index,KEYS)
    for table in(*ROWS,ALTROWS):
        for i in range(30):put(m,table+2*i,c.count,2)
    for runtime in(*RUNTIMES,ALTRUNTIME):
        for index in range(30):
            record=runtime+64*index;put(m,record+4,ALTFIRST if runtime==ALTRUNTIME else FIRST);put(m,record+56,ALTCUBIC if runtime==ALTRUNTIME else CUBIC);m[record+60]=c.cached
            for i in range(12):put(m,record+8+4*i,PALETTE[(c.seed+i)%8]if c.pattern and i%5==0 else bits(float((c.seed+7*i)%17-8)))
    fill_first(m,FIRST,c.count,c.time);fill_first(m,ALTFIRST,c.count,c.time)
    for p in(CUBIC,ALTCUBIC):
        for i in range(128):put(m,p+4*i,bits(float(i)/10.))
    for p in(KEYS,ALTKEYS):
        for i in range(32):put(m,p+8*i+6,c.flag,2)
        # The unordered-time high-count probe can choose its final large key.
        if c.count>32:put(m,p+8*(c.count-1)+6,c.flag,2)
    put(m,SCALE,0x3C23D70A);put(m,MARK,0);put(m,MARK+4,0)
    put(m,STACK+c.phase+16,FRAME);put(m,STACK+c.phase-4,0)
    return m

def public(m):return{p:v for p,v in m.items()if not STACK-1024<=p<STACK+1024}
def wire(m):return b''.join(bytes(m[p+i]for i in range(n))for p,n in REGIONS)
def op(which,a,b):
    x,y=floating(a),floating(b)
    return bits(x+y if which=='add'else x-y if which=='sub'else x*y if which=='mul'else divide(x,y))

def effect(m,c,target,args):
    ordinal=read(m,MARK)+1;put(m,MARK,ordinal)
    put(m,MARK+4,(read(m,MARK+4)^target^sum(args))&0xFFFFFFFF)
    if target==UPDATE and c.mode&1:
        put(m,RUNTIME_TABLE+4*c.group,ALTRUNTIME);put(m,COUNT_TABLE+4*c.group,ALTROWS);put(m,KEY_TABLE+120*c.group+4*c.index,ALTKEYS)
        put(m,ALTROWS+2*c.index,(2,8,0xFFFF)[c.seed%3],2)
    if target==MATRIX:
        for i,value in enumerate(matrix_values(c)):put(m,args[0]+4*i,value)
        if c.mode&2:
            put(m,RUNTIME_TABLE+4*c.group,ALTRUNTIME)
            record=ALTRUNTIME+64*c.index;put(m,record+56,ALTCUBIC)
            put(m,KEYS+8*args[2]+6,c.flag^1,2);put(m,ALTKEYS+8*args[2]+6,c.flag^1,2)
            put(m,SCALE,0xBC23D70A)
            for i in range(12):put(m,record+8+4*i,bits(float((i+c.seed)%11-5)))
        if c.mode&4:
            for p in(FIRST,ALTFIRST):put(m,p+4*args[2],bits(2.));put(m,p+4*(args[2]+1),bits(2. if c.seed&1 else -2.))

def search(m,p,time,high):
    low=0;middle=None;value=floating(time)
    for _ in range(32):
        if high<low:break
        middle=(low+high)//2;begin=floating(read(m,p+4*middle));end=floating(read(m,p+4*(middle+1)))
        if value<begin:high=middle-1
        else:low=middle+1
        if begin<=value<=end:break
    else:raise AssertionError('Reference search not bounded')
    return middle

def reference(initial,c):
    m=dict(initial);calls=[];home=STACK+c.phase
    count=read(m,read(m,COUNT_TABLE+4*c.group)+2*c.index,2)
    record=read(m,RUNTIME_TABLE+4*c.group)+64*c.index
    selected=search(m,read(m,record+4),c.time,count-1)
    if selected is None:selected=read(m,home-4)
    put(m,FRAME,selected)
    if selected!=m[record+60]:
        args=(c.index,selected,c.group);calls.append((UPDATE,args));effect(m,c,UPDATE,args)
    key=read(m,KEY_TABLE+120*c.group+4*c.index)
    flag=read(m,key+8*selected+6,2)
    args=(home-64,key,selected,read(m,read(m,COUNT_TABLE+4*c.group)+2*c.index,2))
    calls.append((MATRIX,args));effect(m,c,MATRIX,args)
    record=read(m,RUNTIME_TABLE+4*c.group)+64*c.index
    if flag==0:
        interval=search(m,read(m,record+56),c.time,100);assert interval is not None
        scale=read(m,SCALE)
        for step in range(2):
            fraction=op('mul',bits(float(interval+step)),scale)
            for axis in range(3):
                record=read(m,RUNTIME_TABLE+4*c.group)+64*c.index
                value=op('mul',read(m,record+44+4*axis),fraction)
                value=op('add',value,read(m,record+32+4*axis))
                value=op('mul',value,fraction);value=op('add',value,read(m,record+20+4*axis))
                value=op('mul',value,fraction);value=op('add',read(m,record+8+4*axis),value)
                put(m,destination(c)+12*step+4*axis,value)
        answer=interval
    else:
        times=read(m,record+4);begin=read(m,times+4*selected);end=read(m,times+4*(selected+1))
        span=op('sub',end,begin);numerator=op('sub',c.time,begin)
        fraction=op('div',numerator,span)if floating(span)!=0. else 0
        for step in range(2):
            for axis in range(3):
                a=read(m,home-64+12+4*axis);b=read(m,home-64+24+4*axis)
                value=op('add',a,op('mul',op('sub',b,a),fraction));put(m,destination(c)+12*step+4*axis,value)
        answer=read(m,home-16)
    return m,calls,answer,selected,flag

class Oracle(FactoryOracle):
    def __init__(self,ws,memory,c,entry=ENTRY,connected=None,arguments=None):
        args=(c.index,c.time,destination(c),c.group)if arguments is None else arguments
        super().__init__(ws,memory,c,entry=entry,s=S,connected=connected,arguments=args)
        self.c=c;self.initial=dict(self.memory);self.before=self.r[:];self.before_f=self.f[:];self.observations=[];self.private=[]
    def execute(self,w):
        op_,fmt,ft,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op_==17 and fmt==16 and fn in(0,1,2,3,6,50,60,62):
            a,b=floating(self.f[fs]),floating(self.f[ft])
            if fn in(0,1,2,3):self.f[fd]=op(('add','sub','mul','div')[fn],self.f[fs],self.f[ft])
            elif fn==6:self.f[fd]=self.f[fs]
            elif fn==50:self.condition=a==b
            elif fn==60:self.condition=a<b
            else:self.condition=a<=b
        else:super().execute(w)
    def record_call(self,target):
        assert target in(UPDATE,MATRIX),hex(target)
        args=tuple(self.arguments(3 if target==UPDATE else 4));self.calls.append((target,args));self.observations.append((target,args,wire(self.memory)))
        if target==MATRIX:
            assert args[0]==STACK+self.c.phase-64
            self.private.append((args[0],48))
    def hook(self,target):
        effect(self.memory,self.c,target,self.calls[-1][1])
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo,self.condition=0xA5000010,0xA5000011,True;self.r[2]=0xBAD00000|len(self.calls)

@lru_cache(None)
def roots():
    original=struct.unpack('>344I',(O/'original-target.bin').read_bytes())
    raw=tuple(bound_blob(*payload(O/'candidate-v12c-owner.o',FN),SYMBOLS))
    fitted=tuple(bound_blob(*payload(O/'selected-v16-generated.o',FN),SYMBOLS));assert original==fitted
    return original,raw,fitted

def run(words,c):
    machine=Oracle(words,fixture(c),c);machine.run()
    expected,calls,answer,selected,flag=reference(machine.initial,c)
    assert public(machine.memory)==public(expected),(c,'public state')
    assert machine.calls==calls,(c,'calls',machine.calls,calls)
    assert machine.r[2]==answer,(c,'return',hex(machine.r[2]),hex(answer))
    assert all(machine.r[i]==machine.before[i]for i in SAVED)and machine.f[20:]==machine.before_f[20:],(c,'saved ABI')
    return machine

def main():
    dest=O/'model-smoke-v18.json';assert not dest.exists()
    counts=[0,0]
    for c in itertools.islice(cases(),12):
        machines=[run(words,c)for words in roots()];assert machines[0].memory==machines[1].memory==machines[2].memory
        counts[0]+=1;counts[1]+=len(machines[0].calls)
    row=dict(passed=True,smoke_cases=counts[0],events=counts[1],wire_bytes=WIRE_BYTES,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
