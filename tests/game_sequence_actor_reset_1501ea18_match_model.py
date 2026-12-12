"""Independent camera-command, live actor-loop and group-state guest contract."""
from tools.experiments.game_sequence_actor_reset_1501ea18_match import *
from dataclasses import dataclass,replace
from functools import lru_cache
import itertools
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_animation_timeline_oracle import floating
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_view_render_pass_oracle import STACK
ENTRY,QUEUE,REFRESH,COLLECT,FILTER=0x1501EA18,0x1512D560,0x150228E4,0x150227BC,0x150229E4
ACTORS,END,PACKET=0x800CC2D0,0x800D121C,0x800C3600
CAMERA,ALT_CAMERA,MARK,QUEUES=0x120000,0x121000,0x130000,0x140000
GLOBAL_CAMERA,GLOBAL_QUEUE=0x800DBFF0,0x800DC2B0
PHASE,DISABLED,SKIP,GROUP_SKIP=0x800C35C2,0x800C3671,0x800C3680,0x800C365A
PARAM_A,PARAM_B,PARAM_MODE=0x800C3674,0x800C3678,0x800C367C
CONST_A,CONST_B=0x800969C4,0x800969C8
REGIONS=((CAMERA,0x400),(ALT_CAMERA,0x400),(ACTORS,26*812),(0x800C3580,0x44),(PACKET,96),(0x800C3660,36),(0x800C3A58,1),(GLOBAL_CAMERA,4),(GLOBAL_QUEUE,4),(QUEUES,2*176+16),(MARK,16),(CONST_A,8))
WIRE_BYTES=sum(n for _,n in REGIONS)
SAVED=(*range(16,24),28,29,30,31)
CONSTANTS=struct.unpack('>2I',(O/'original-constants.bin').read_bytes())
PALETTE=(0,0x80000000,0x3F800000,0xBF800000,0x7FC12345,0x7F812345,0x7F800000,0xFF800000)
@dataclass(frozen=True)
class Case:
    seed:int=0
    group:int=0
    disabled:int=0
    phase_flag:int=0
    skip:int=0
    group_skip:int=0
    parameter_a:int=0x4479C000
    parameter_b:int=0x4479C000
    pattern:int=1
    result_seed:int=0
    mode:int=0
    bank:int=0
    cursor:int=0
    phase:int=0
def cases():
    seed=0
    for group,disabled,phase_flag,skip,group_skip,parameters in itertools.product(range(2),(0,1,255),(0,1),(0,1),(0,1),range(4)):
        seed+=1;yield Case(seed=seed,group=group,disabled=disabled,phase_flag=phase_flag,skip=skip,group_skip=group_skip,parameter_a=0x3F000000 if parameters&1 else CONSTANTS[0],parameter_b=0xC0200000 if parameters&2 else CONSTANTS[1],pattern=seed%6,result_seed=seed,bank=seed&1,cursor=(0,1,18,19)[seed%4],phase=8*(seed&1))
    for group,mode,pattern,result_seed,phase in itertools.product(range(2),range(8),range(6),range(2),(0,8)):
        seed+=1;yield Case(seed=seed,group=group,parameter_a=0x3F000000,parameter_b=0xC0200000,pattern=pattern,result_seed=result_seed,mode=mode,bank=seed&1,cursor=(0,19)[seed&1],phase=phase)
    for value,which,disabled in itertools.product(PALETTE,range(2),(0,1)):
        seed+=1;yield Case(seed=seed,parameter_a=value if which==0 else CONSTANTS[0],parameter_b=value if which else CONSTANTS[1],disabled=disabled,pattern=seed%6,cursor=19,phase=8*(seed&1))
def active(c,i):
    if i==25:return 1
    return(0,1,i&1,int(i==0),int(i==24),int(((i*37+c.seed*13)^0xA5)&4!=0))[c.pattern]
def result(c,i):return(0,1,0xFFFFFFFF,0x80000000)[(i+c.result_seed)%4]
def fixture(c):
    memory={STACK+i:(i*17+c.seed*13+0xA5)&255 for i in range(-1024,1024)}
    for p,n in REGIONS:memory.update({p+i:(i*29+c.seed*11+0x5A)&255 for i in range(n)})
    for p in(CAMERA,ALT_CAMERA):
        memory[p+0x23D]=c.bank
        for i,off in enumerate((0x2F8,0x2FC,0x300,0x388,0x37C)):put(memory,p+off,PALETTE[(c.seed+i+(p==ALT_CAMERA))%len(PALETTE)])
    for i in range(26):
        actor=ACTORS+i*812;put(memory,actor,(0,1,0xFFFFFFFF,0x80000000)[(i+c.seed)%4]if active(c,i)else 0)
        put(memory,actor+0xB8,PALETTE[(i+c.seed)%8]);put(memory,actor+0xC4,PALETTE[(i+c.seed+3)%8])
    for off,value in((PHASE,c.phase_flag),(DISABLED,c.disabled),(SKIP,c.skip),(GROUP_SKIP+c.group,c.group_skip)):put(memory,off,value,1)
    put(memory,PARAM_A,c.parameter_a);put(memory,PARAM_B,c.parameter_b);put(memory,PARAM_MODE,0x87654321)
    put(memory,GLOBAL_CAMERA,CAMERA);put(memory,GLOBAL_QUEUE,QUEUES)
    for bank in range(2):
        for i in range(20):put(memory,QUEUES+bank*176+8*i,0xA4000000+i);put(memory,QUEUES+bank*176+8*i+4,0xA5000000+i)
        put(memory,QUEUES+bank*176+0xA8,7);put(memory,QUEUES+bank*176+0xAC,c.cursor)
    for i,value in enumerate(CONSTANTS):put(memory,CONST_A+4*i,value)
    return memory
def public(memory):return{p:v for p,v in memory.items()if not STACK-1024<=p<STACK+1024}
def wire(memory):return b''.join(bytes(memory[p+i]for i in range(n))for p,n in REGIONS)
def enqueue(memory,args):
    obj,command,payload=args
    def queue():return read(memory,GLOBAL_QUEUE)+memory[obj+0x23D]*176
    q=queue();put(memory,q+read(memory,q+0xAC)*8,command)
    q=queue();put(memory,q+read(memory,q+0xAC)*8+4,payload)
    q=queue();put(memory,q+0xAC,(read(memory,q+0xAC)+1)&0xFFFFFFFF)
    q=queue()
    if read(memory,q+0xAC)==20:put(memory,q+0xAC,0)
def effect(memory,c,target,args,ordinal):
    put(memory,MARK,(read(memory,MARK)+1)&0xFFFFFFFF)
    if target==QUEUE and ordinal==1:
        if c.mode&1:
            memory[DISABLED]^=1;memory[PHASE]^=1;put(memory,PARAM_A,0x3FC00000);put(memory,PARAM_B,0xC0600000)
        if c.mode&4:put(memory,GLOBAL_CAMERA,ALT_CAMERA);memory[CAMERA+0x23D]^=1;memory[GROUP_SKIP+c.group]^=1
    if target==COLLECT and c.mode&2:
        memory[PHASE]=1
        for i in range(25):
            if i%3==0:put(memory,ACTORS+i*812,1)
    if target==FILTER and c.mode&2:
        i=(args[0]-ACTORS)//812;memory[PHASE]=i&1;memory[args[0]+0xA4]^=0x7F;put(memory,args[0]+0xB8,0x7FC54321)
        if i<24 and i%3==0:put(memory,args[0]+812,0)
def reference(initial,c):
    m=dict(initial);calls=[];packets=[];counts={};camera=read(m,GLOBAL_CAMERA)
    def call(target,*args):
        args=tuple(v&0xFFFFFFFF for v in args);calls.append((target,args));counts[target]=counts.get(target,0)+1
        if target==QUEUE:packets.append(bytes(m[PACKET+i]for i in range(96)));enqueue(m,args)
        answer=result(c,(args[0]-ACTORS)//812)if target==FILTER else 0x87654321
        effect(m,c,target,args,counts[target]);return answer
    put(m,PACKET,1);put(m,PACKET+4,c.group)
    put(m,PACKET+0x14,read(m,camera+0x2F8));put(m,PACKET+0x18,read(m,camera+0x2FC));z=read(m,camera+0x300);put(m,PACKET+0x20,0);put(m,PACKET+0x1C,z)
    put(m,PACKET+0x24,read(m,camera+0x388));put(m,PACKET+0x28,read(m,camera+0x37C))
    if m[DISABLED]==0:
        call(QUEUE,camera,7,PACKET)
        if floating(read(m,PARAM_A))!=floating(read(m,CONST_A)):put(m,PACKET+12,read(m,PARAM_A));call(QUEUE,camera,8,PACKET)
        if floating(read(m,PARAM_B))!=floating(read(m,CONST_B)):put(m,PACKET+12,read(m,PARAM_B));put(m,PACKET+16,read(m,PARAM_MODE));call(QUEUE,camera,10,PACKET)
    if m[PHASE]==0 and m[DISABLED]==0:
        if m[SKIP]==0:call(QUEUE,camera,6,c.group)
        else:m[SKIP]=0
    if m[GROUP_SKIP+c.group]==0:call(REFRESH,c.group)
    call(COLLECT,c.group)
    for i in range(25):
        actor=ACTORS+i*812
        if read(m,actor)!=0 and call(FILTER,actor)!=0:m[actor+0xA4]=0;put(m,actor+0xB8,0);put(m,actor+0xC4,0)
    if m[PHASE]==0:
        m[0x800C3A58]=2;m[0x800C3663]=0;put(m,0x800C3594,read(m,0x800C35A0))
        xyz=[read(m,0x800C3598+2*i,2)for i in range(3)]
        for i,v in enumerate(xyz):put(m,0x800C358C+2*i,v,2)
    return m,calls,packets
class Oracle(FactoryOracle):
    def __init__(self,words,memory,c,entry=ENTRY,connected=None,arguments=None):
        self.c=c;super().__init__(words,memory,c,entry=entry,s=SYMBOLS,connected=connected,arguments=(c.group,)if arguments is None else arguments)
        self.initial=dict(self.memory);self.before=self.r[:];self.before_f=self.f[:];self.counts={};self.packets=[]
    def execute(self,w):
        if w>>26==17 and(w>>21&31)==16 and(w&63)==50:self.condition=floating(self.f[w>>11&31])==floating(self.f[w>>16&31])
        else:super().execute(w)
    def record_call(self,target):
        assert target in(QUEUE,REFRESH,COLLECT,FILTER),hex(target);args=tuple(self.arguments(3 if target==QUEUE else 1));self.calls.append((target,args))
        if target==QUEUE:self.packets.append(bytes(self.memory[PACKET+i]for i in range(96)))
    def hook(self,target):
        args=self.calls[-1][1];self.counts[target]=self.counts.get(target,0)+1
        if target==QUEUE:enqueue(self.memory,args)
        answer=result(self.c,(args[0]-ACTORS)//812)if target==FILTER else 0x87654321
        effect(self.memory,self.c,target,args,self.counts[target])
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo,self.condition=0xA5000010,0xA5000011,True;self.r[2]=answer
@lru_cache(None)
def roots():
    original=struct.unpack('>136I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/'candidate-v12-owner.o',FN),SYMBOLS));fitted=tuple(bound_blob(*payload(O/'selected-v15-generated.o',FN),SYMBOLS));assert original==fitted
    return original,raw,fitted
def check(machine,c):
    expected,calls,packets=reference(machine.initial,c)
    assert public(machine.memory)==public(expected),(c,'public memory')
    assert machine.calls==calls and machine.packets==packets,(c,'calls/packet snapshots',machine.calls,calls)
    assert all(machine.r[i]==machine.before[i]for i in SAVED)and machine.f[20:]==machine.before_f[20:],(c,'saved ABI state')
    return expected
def run(words,c):
    machine=Oracle(words,fixture(c),c);machine.run();check(machine,c);return machine
