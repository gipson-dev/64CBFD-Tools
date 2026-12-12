"""Independent float32 model, provider mutation, aliases and direct guest runs."""
from tools.experiments.game_sequence_position_1501fc8c_match import *
from dataclasses import dataclass,replace
from functools import lru_cache
import itertools,math,random
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.game_paired_float_approach_1505a250_oracle import divide,canonical
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_view_render_pass_oracle import STACK
ENTRY,PROVIDER=0x1501FC8C,0x1501F72C
ROWS=(0x120000,0x121000);RUNTIMES=(0x124000,0x125000);ALTRUNTIME=0x126000
KEYS,ALTKEYS,TIMES,ALTTIMES,OUTPUT,MARK=0x128000,0x129000,0x12A000,0x12B000,0x12C000,0x12D000
S={n:int(n.split('_')[1],16)for n in('D_800C35C8','D_800C3A50','D_800C3868','D_800969D4','func_1501F72C')}
REGIONS=(*[(p,64)for p in ROWS],*[(p,30*64)for p in(*RUNTIMES,ALTRUNTIME)],(KEYS,32),(ALTKEYS,32),(TIMES,32),(ALTTIMES,32),(OUTPUT,32),(MARK,16),(S['D_800C35C8'],8),(S['D_800C3A50'],8),(S['D_800C3868'],240),(S['D_800969D4'],4))
SAVED=(*range(16,24),28,29,30,31)
@dataclass(frozen=True)
class Case:
    seed:int=0
    group:int=0
    index:int=0
    count:int=2
    percentage:int=0x42480000
    duration:int=0x41200000
    flag:int=0
    frame:int=0
    interval:int=0
    begin:int=0
    end:int=0x41200000
    mode:int=0
    alias:int=0
    phase:int=0
def cases():
    values=tuple(bits(v)for v in(-math.inf,-1.,-0.,0.,1.,50.,100.,101.,math.inf))+(0x42C80001,0x42C7FFFF,0x7FC12345)
    seed=0
    for group,index,count,pct,flag in itertools.product(range(2),(0,1,29),(0,1,2,32767,32768,65535),values,(0,1)):
        seed+=1;yield Case(seed=seed,group=group,index=index,count=count,percentage=pct,flag=flag,frame=index&1,interval=seed%3,phase=8*(seed&1))
    for flag,mode,alias,span in itertools.product((0,1,32768,65535),range(8),range(6),((0,0),(2,2),(5,-5),(0,10))):
        seed+=1;yield Case(seed=seed,group=seed&1,index=(seed>>1)&1,flag=flag,frame=seed&1,interval=seed%3,begin=bits(span[0]),end=bits(span[1]),mode=mode,alias=alias,phase=8*(seed&1))
    for duration,pct,flag in itertools.product((0,0x80000000,1,0x00800000,0xBF800000,0x7F7FFFFF,0x7F800000,0x7FC12345),(0,0x42480000,0x42C80000),(0,1)):
        seed+=1;yield Case(seed=seed,duration=duration,percentage=pct,flag=flag,phase=8*(seed&1))
def points(c):return tuple(bits(v)for v in(8.+c.seed%5,-2.,15.,-3.,4.+c.seed%3,1.))
def destinations(c):
    if c.count<2:return(0,0,0)
    normal=(OUTPUT,OUTPUT+4,OUTPUT+8)
    return(normal,(OUTPUT,OUTPUT,OUTPUT),(OUTPUT+8,OUTPUT+4,OUTPUT),(TIMES+4*c.interval,OUTPUT+4,OUTPUT+8),(S['D_800969D4'],OUTPUT+4,OUTPUT+8),(RUNTIMES[c.group]+64*c.index,OUTPUT+4,OUTPUT+8))[c.alias]
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+0xA5)&255 for i in range(-2048,2048)}
    for p,n in REGIONS:m.update({p+i:(i*29+c.seed*11+0x5A)&255 for i in range(n)})
    for group in range(2):
        put(m,S['D_800C35C8']+4*group,ROWS[group]);put(m,S['D_800C3A50']+4*group,RUNTIMES[group])
        for index in range(30):
            put(m,S['D_800C3868']+120*group+4*index,KEYS);put(m,RUNTIMES[group]+64*index+56,TIMES)
    for index in range(30):put(m,ALTRUNTIME+64*index+56,ALTTIMES)
    put(m,ROWS[c.group]+2*c.index,c.count,2);put(m,RUNTIMES[c.group]+64*c.index,c.duration)
    put(m,KEYS+8*c.frame+6,c.flag,2);put(m,ALTKEYS+8*c.frame+6,c.flag^1,2)
    put(m,TIMES+4*c.interval,c.begin);put(m,TIMES+4*c.interval+4,c.end)
    put(m,ALTTIMES+4*c.interval,bits(-2.));put(m,ALTTIMES+4*c.interval+4,bits(20.))
    put(m,S['D_800969D4'],0x3C23D70A)
    if c.count<2:put(m,S['D_800C3A50']+4*c.group,0);put(m,S['D_800C3868']+120*c.group+4*c.index,0)
    put(m,STACK+c.phase+16,destinations(c)[2]);put(m,STACK+c.phase+20,c.group)
    return m
def public(m):return{p:v for p,v in m.items()if not STACK-2048<=p<STACK+2048}
def wire(m,c):
    regions=(*[(p,64)for p in ROWS],(RUNTIMES[c.group]+64*c.index,64),(ALTRUNTIME+64*c.index,64),(KEYS,32),(ALTKEYS,32),(TIMES,32),(ALTTIMES,32),(OUTPUT,32),(MARK,16),(S['D_800969D4'],4))
    return b''.join(bytes(m[p+i]for i in range(n))for p,n in regions)
def mutation(m,c):
    if c.mode&1:put(m,S['D_800C3868']+120*c.group+4*c.index,ALTKEYS)
    if c.mode&2:put(m,S['D_800C3A50']+4*c.group,ALTRUNTIME)
    if c.mode&4:put(m,S['D_800969D4'],bits(-2.));put(m,RUNTIMES[c.group]+64*c.index,bits(777.))
    put(m,MARK,0x13572468)
def op(fn,a,b):return bits(fn(floating(a),floating(b)))
def reference(initial,c):
    m=dict(initial);calls=[]
    if read(m,read(m,S['D_800C35C8']+4*c.group)+2*c.index,2)<2:return m,calls,None
    percentage=floating(c.percentage)
    if percentage>100.:percentage=100.
    if percentage<0.:percentage=0.
    time=op(lambda a,b:a*b,op(lambda a,b:a*b,read(m,RUNTIMES[c.group]+64*c.index),bits(percentage)),read(m,S['D_800969D4']))
    calls.append((PROVIDER,(c.index,time,c.group)));mutation(m,c)
    key=read(m,S['D_800C3868']+120*c.group+4*c.index);values=points(c)
    if read(m,key+8*c.frame+6,2)==0:
        runtime=read(m,S['D_800C3A50']+4*c.group)+64*c.index;times=read(m,runtime+56)
        begin=read(m,times+4*c.interval);end=read(m,times+4*c.interval+4);span=op(lambda a,b:a-b,end,begin)
        fraction=0 if floating(span)==0. else bits(divide(floating(op(lambda a,b:a-b,time,begin)),floating(span)))
        values=tuple(op(lambda a,b:a+b,op(lambda a,b:a*b,op(lambda a,b:a-b,values[i+3],values[i]),fraction),values[i])for i in range(3))
    for pointer,value in zip(destinations(c),values):put(m,pointer,value)
    return m,calls,time
class Oracle(FactoryOracle):
    def __init__(self,ws,memory,c,entry=ENTRY,connected=None,arguments=None):
        args=(c.index,c.percentage,*destinations(c)[:2])if arguments is None else arguments
        self.c=c;super().__init__(ws,memory,c,entry=entry,s=S,connected=connected,arguments=args)
        self.initial=dict(self.memory);self.before=self.r[:];self.before_f=self.f[:];self.logical=[];self.private=[];self.wires=[]
    def execute(self,w):
        op_,fmt,ft,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op_==17 and fmt==16 and fn in(0,1,2,3,6,50,60):
            a,b=floating(self.f[fs]),floating(self.f[ft])
            if fn in(0,1,2):self.f[fd]=bits((lambda:a+b,lambda:a-b,lambda:a*b)[fn]())
            elif fn==3:self.f[fd]=bits(divide(a,b))
            elif fn==6:self.f[fd]=self.f[fs]
            elif fn==50:self.condition=a==b
            else:self.condition=a<b
        else:super().execute(w)
    def record_call(self,target):
        assert target==PROVIDER,hex(target);a=tuple(self.arguments(5));self.logical.append((target,(a[0],a[1],a[3])));self.private.append((a[2],a[4]));self.wires.append(wire(self.memory,self.c));self.calls.append((target,a))
    def hook(self,target):
        a=self.calls[-1][1];c=self.c
        for i,v in enumerate(points(c)):put(self.memory,a[2]+4*i,v)
        put(self.memory,a[4],c.frame);mutation(self.memory,c)
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo,self.condition=0xA5000010,0xA5000011,True;self.r[2]=c.interval
@lru_cache(None)
def roots():
    original=struct.unpack('>119I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/'candidate-v8-owner.o',FN),SYMBOLS));fitted=tuple(bound_blob(*payload(O/'selected-v16-generated.o',FN),SYMBOLS));assert original==fitted
    return original,raw,fitted
def check(machine,c):
    expected,calls,time=reference(machine.initial,c);assert len(calls)==len(machine.logical)
    for(a,aa),(b,bb)in zip(machine.logical,calls):assert a==b and all(canonical(x)==canonical(y)for x,y in zip(aa,bb)),(c,'provider arguments',aa,bb)
    left,right=public(expected),public(machine.memory);assert left.keys()==right.keys()
    changed=set(p+i for p in destinations(c)for i in range(4))if calls else set()
    for p,v in left.items():
        if p not in changed:assert v==right[p],(c,'public byte',hex(p),v,right[p])
    if calls:
        for p in set(destinations(c)):assert canonical(read(expected,p))==canonical(read(machine.memory,p)),(c,'output',hex(p),hex(read(expected,p)),hex(read(machine.memory,p)))
    assert all(machine.r[i]==machine.before[i]for i in SAVED)and machine.f[20:]==machine.before_f[20:],(c,'saved ABI')
    return expected
def run(ws,c):
    m=Oracle(ws,fixture(c),c);m.run();check(m,c);return m
def main():
    dest=O/'guest-v20.json';assert not dest.exists()and json.loads((O/'objects-v16.json').read_bytes())['passed'];programs=roots();n=0
    for c in cases():
        machines=[run(ws,c)for ws in programs];a,b,d=machines
        assert(a.memory,a.r,a.f,a.hi,a.lo,a.condition,a.calls,a.trace)==(d.memory,d.r,d.f,d.hi,d.lo,d.condition,d.calls,d.trace)
        # Each stream has independently passed the complete public-byte model.
        n+=1
    row=dict(passed=True,cases=n,executions=n*3,raw_words=118,retail_words=119,frame=96,unsigned_count_edges=True,groups=2,indices=[0,1,29],all_three_outputs_and_order=True,provider_public_table_mutation_modes=8,output_alias_modes=6,stack_phases=[0,8],full_public_memory_checked_per_stream=True,normalized_literal_RAM_GPR_FPR_HILO_condition_calls_trace_equal=True,float_NaNs_compared_by_class_for_public_outputs=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
