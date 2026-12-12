"""Independent slot-completion state machine and typed-provider guest boundary."""
from tools.experiments.game_sequence_completion_1501e81c_match import *
from dataclasses import dataclass,replace
from functools import lru_cache
import itertools
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_view_render_pass_oracle import STACK
ENTRY=0x1501E81C
DISPATCH,STOP,CLEAN,CLEAR,RESET,SETUP,RELEASE,FOV,START,FADE=(0x15169040,0x1501D258,0x1501E73C,0x150233E4,0x150235DC,0x1501EA18,0x1501E540,0x1510B32C,0x1501D348,0x1517EE40)
COUNTS={DISPATCH:2,STOP:2,CLEAN:1,CLEAR:0,RESET:1,SETUP:1,RELEASE:1,FOV:4,START:5,FADE:6}
CAMERA,ALT_CAMERA,MARK=0x120000,0x121000,0x130000
GLOBAL_CAMERA,CURRENT_SCENE=0x800DBFF0,0x800BE9F0
GROUP_STATE,EVENT_ID,PREVIOUS,TIME=0x800C35EA,0x800C35E8,0x800C35B8,0x800C35B0
PHASE,NEXT_SCENE,DISABLED=0x800C35C2,0x800C35C3,0x800C3671
LIMIT,HOOK,PARAMETER,FADE_FLAG=0x800C3C8E,0x800C3C90,0x800C3C94,0x800C3C8B
FLAG_A,FLAG_B,FLAG_C,CLEAR_GLOBAL,OTHER_FLAG=0x800C3638,0x800C3662,0x800C3683,0x8008FD84,0x800C3670
FOV_WORDS=(0x800C3648,0x800C364C,0x800C3650)
REGIONS=((CAMERA,0x400),(ALT_CAMERA,0x400),(0x800C3580,0x104),(0x800C3C88,16),(GLOBAL_CAMERA,4),(CURRENT_SCENE,4),(CLEAR_GLOBAL,1),(MARK,16))
WIRE_BYTES=sum(n for _,n in REGIONS);EVENT_ROLE=0xFFF00001
PALETTE=(0,0x80000000,0x3F800000,0xBF800000,0x7FC12345,0x7F812345,0x7F800000,0xFF800000)
SAVED=(*range(16,24),28,29,30,31)
@dataclass(frozen=True)
class Case:
    seed:int=0
    group:int=0
    mode:int=0
    active:int=1
    phase_value:int=0
    scene_value:int=0
    fade:int=0
    mutation:int=0
    post_kind:int=0
    phase:int=0
    unsafe:int=0
def cases():
    seed=0
    for group,mode,active,phase_value,scene_value,fade in itertools.product(range(2),(0,1,0xFFFFFFFF,0x80000000),(0,1,2,255),(0,1,2,255),(0,36,37,255),(0,1)):
        seed+=1;yield Case(seed,group,mode,active,phase_value,scene_value,fade,phase=8*(seed&1))
    for group,mutation,scene_value,post_kind,phase in itertools.product(range(2),range(8),(0,37,255),range(4),(0,8)):
        seed+=1;yield Case(seed,group,(0,1,0xFFFFFFFF,0x80000000)[seed%4],1,(0,2,255)[seed%3],scene_value,(seed>>1)&1,mutation,post_kind,phase)
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+0xA5)&255 for i in range(-1024,1024)}
    for p,n in REGIONS:m.update({p+i:(i*29+c.seed*11+0x5A)&255 for i in range(n)})
    for camera in (CAMERA,ALT_CAMERA):
        put(m,camera+0x19C,PALETTE[(c.seed+(camera==ALT_CAMERA))%8]);put(m,camera+0x1A0,PALETTE[(c.seed+3+(camera==ALT_CAMERA))%8])
    for i in range(2):m[EVENT_ID+i]=(c.seed*7+i*31)&255;m[GROUP_STATE+i]=c.active if i==c.group else 0xA7;put(m,PREVIOUS+4*i,0xAB000000+c.seed+i);put(m,TIME+4*i,0xCD000000+c.seed+i)
    for p,v in ((PHASE,c.phase_value),(NEXT_SCENE,c.scene_value),(FADE_FLAG,c.fade)):m[p]=v
    put(m,GLOBAL_CAMERA,CAMERA);put(m,CURRENT_SCENE,(0,37,0xFFFFFFFF,0x80000000,(c.seed*31)&0xFFFFFFFF)[c.seed%5])
    put(m,LIMIT,(0,1,0x7FFF,0x8000,0xFFFF)[c.seed%5],2);m[HOOK]=(c.seed*11)&255;put(m,PARAMETER,0x87654321^c.seed)
    return m
def public(m):return{p:v for p,v in m.items()if not STACK-1024<=p<STACK+1024}
def wire(m):return b''.join(bytes(m[p+i]for i in range(n))for p,n in REGIONS)
def snapshot(m,c):
    return(read(m,CURRENT_SCENE),m[GROUP_STATE+c.group],m[EVENT_ID+c.group],read(m,PREVIOUS+4*c.group),read(m,TIME+4*c.group),m[FLAG_A],m[FLAG_B],m[FLAG_C],m[DISABLED],m[PHASE],m[NEXT_SCENE],m[FADE_FLAG],m[CLEAR_GLOBAL],m[OTHER_FLAG],*(read(m,p)for p in FOV_WORDS),read(m,GLOBAL_CAMERA))
def observation(m,c,target,args):
    byte=m[args[0]]if target==DISPATCH else 0
    canonical=(EVENT_ROLE,*args[1:])if target==DISPATCH else args
    return target,canonical,byte,snapshot(m,c)
def effect(m,c,target,args,ordinal):
    event=observation(m,c,target,args);put(m,MARK,(read(m,MARK)+1)&0xFFFFFFFF);digest=target
    for v in (*event[1],event[2],*event[3]):digest=(((digest<<3)&0xFFFFFFFF)^(digest>>29)^v)&0xFFFFFFFF
    put(m,MARK+4,read(m,MARK+4)^digest)
    if target==DISPATCH:
        for i in range(4):m[args[0]+i]=(c.seed+7*i+ordinal)&255
        if c.mutation&1:m[EVENT_ID+c.group]^=0x55;put(m,CURRENT_SCENE,0x31000000+c.seed);put(m,GLOBAL_CAMERA,ALT_CAMERA)
    if target==CLEAN and c.mutation&2:
        put(m,CAMERA+0x19C,PALETTE[(c.seed+3)%8]);put(m,CAMERA+0x1A0,PALETTE[(c.seed+6)%8]);m[CAMERA+0x20]^=0xA7;m[ALT_CAMERA+0x20]^=0x5D;put(m,GLOBAL_CAMERA,ALT_CAMERA)
    if target==RELEASE and c.mutation&2:m[PHASE]=(0,1,255)[c.seed%3];m[FADE_FLAG]^=1
    if target==FOV and c.mutation&4:
        m[PHASE]=(0,1,255)[c.seed%3];m[NEXT_SCENE]=(0,37,255)[c.seed%3];m[HOOK]=(c.seed*7)&255;put(m,PARAMETER,0xFEDCBA98^c.seed);put(m,CURRENT_SCENE,0xCC000000+c.seed);m[GROUP_STATE+c.group]^=0x80
    if target==START:
        old=m[NEXT_SCENE];post=(old,0,37,255)[c.post_kind]
        if post==37 and old!=37 and not c.unsafe:post=old
        m[NEXT_SCENE]=post;m[PHASE]^=0xA5;m[DISABLED]=0x6B;put(m,CURRENT_SCENE,0xD5000000+c.seed)
class UndefinedSavedScene(Exception):pass
def reference(initial,c):
    m=dict(initial);events=[];counts={};camera=read(m,GLOBAL_CAMERA);home=STACK+c.phase
    def call(target,*args):
        args=tuple(v&0xFFFFFFFF for v in args);events.append(observation(m,c,target,args));counts[target]=counts.get(target,0)+1;effect(m,c,target,args,counts[target])
    if m[GROUP_STATE+c.group]!=0:
        m[home-8]=m[EVENT_ID+c.group];call(DISPATCH,home-8,15 if c.mode else 16)
        put(m,PREVIOUS+4*c.group,0xFFFFFF9C);put(m,TIME+4*c.group,read(m,LIMIT,2));call(STOP,read(m,CURRENT_SCENE),m[EVENT_ID+c.group])
        m[GROUP_STATE+c.group]=0;m[FLAG_A]=0;call(CLEAN,c.group);call(CLEAR);m[FLAG_B]=0;m[FLAG_C]=0;call(RESET,c.group);call(SETUP,c.group);call(RELEASE,c.group)
        for p in FOV_WORDS:put(m,p,0)
        call(FOV,0,read(m,camera+0x19C),read(m,camera+0x1A0),0x3F800000)
        phase=m[PHASE]
        if phase:
            m[GROUP_STATE+c.group]=2;scene=m[NEXT_SCENE];saved=None
            if scene==37:saved=read(m,CURRENT_SCENE);put(m,CURRENT_SCENE,37);scene=37
            m[DISABLED]=0;call(START,scene,phase-1,c.group,m[HOOK],read(m,PARAMETER))
            if m[NEXT_SCENE]==37:
                if saved is None:raise UndefinedSavedScene(c)
                put(m,CURRENT_SCENE,saved)
        else:
            if m[FADE_FLAG]:call(FADE,0,0,0,30,0,0)
            m[CLEAR_GLOBAL]=0;m[OTHER_FLAG]=0;m[DISABLED]=0
    return m,events
class Oracle(FactoryOracle):
    def __init__(self,words,memory,c,entry=ENTRY,connected=None,arguments=None):
        self.c=c;super().__init__(words,memory,c,entry=entry,s=SYMBOLS,connected=connected,arguments=(c.mode,c.group)if arguments is None else arguments)
        self.initial=dict(self.memory);self.before=self.r[:];self.before_f=self.f[:];self.counts={};self.observations=[];self.raw_arguments=[]
    def record_call(self,target):
        assert target in COUNTS,hex(target);args=tuple(self.arguments(COUNTS[target]))
        if target==DISPATCH:assert args[0]==STACK+self.c.phase-8
        self.calls.append((target,args));self.raw_arguments.append(args);self.observations.append(observation(self.memory,self.c,target,args))
    def hook(self,target):
        args=self.raw_arguments[-1];self.counts[target]=self.counts.get(target,0)+1;effect(self.memory,self.c,target,args,self.counts[target])
        for i in range(6):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo,self.condition=0xA5000010,0xA5000011,True
@lru_cache(None)
def roots():
    original=struct.unpack('>127I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/'candidate-v8-owner.o',FN),SYMBOLS));fitted=tuple(bound_blob(*payload(O/'selected-v12-generated.o',FN),SYMBOLS));assert fitted==original
    return original,raw,fitted
def check(m,c):
    expected,events=reference(m.initial,c);assert public(m.memory)==public(expected),(c,'public memory');assert m.observations==events,(c,'provider observations',m.observations,events)
    assert all(m.r[i]==m.before[i]for i in SAVED)and m.f[20:]==m.before_f[20:],(c,'saved ABI')
def run(words,c):
    m=Oracle(words,fixture(c),c);m.run();check(m,c);return m
