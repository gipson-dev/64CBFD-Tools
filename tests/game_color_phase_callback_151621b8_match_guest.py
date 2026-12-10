"""Direct callback, actual45-word parent and actual19-word color provider."""
from tools.experiments.game_color_phase_callback_151621b8_match import *
from dataclasses import dataclass,replace
from functools import lru_cache
import itertools,math
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.test_game_area_sampler_recovery import AreaOracle
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
ENTRY=0x151621b8;PARENT=0x15149264;SINE=0x15047d60;WRAP=0x15144b68;SUBMIT=0x1515d4d4;DESTROY=0x1516972c
RECORD=0x30000;TABLE=0x8008a4e8;COLOR=0x800dcd20;PRIORITY=0x800dcd27;DIRTY=0x800dcd7c
U=lambda n:n&0xffffffff
def rounded(x):
    try:return floating(bits(x))
    except OverflowError:return math.copysign(math.inf,x)
def converted(x):
    if not math.isfinite(x):return 255
    n=math.trunc(x);return n&255 if 0<=n<2**32 else 255
@dataclass(frozen=True)
class Case:
    sample:int=0
    variant:int=0
    mutation:int=0
    alias:int=0
    phase:int=0
    fcsr:int=0
    priority:int=0
    flags:int=0
    lifetime:int=3
    callback:int=30
def cases():
    for s,v,m,p,f,priority in itertools.product(range(8),(0,1,2,3,4,7,8),(0,1,2,3),(0,8),(0,0xa5a50003),(0,255)):
        yield Case(s,v,m,0,p,f,priority)
    for byte in range(256):yield Case(byte,5,0,0,8*(byte&1),0,0)
    for alias in(1,2):yield Case(0,6,0,alias)
def record(c):return COLOR-64 if c.alias==1 else COLOR-40 if c.alias==2 else RECORD
@lru_cache(maxsize=None)
def code(name):return(O/'inventory-v6'/(name+'.bin')).read_bytes()
@lru_cache(maxsize=1)
def constant_bytes():
    elf=(B/'conker/build/conker.us.elf').read_bytes();out={}
    for address,size in((0x80085eb0,16),(0x80098d90,20),(0x800a56a4,4)):
        at=elf_slot_offset(elf,address,size);out.update({address+i:b for i,b in enumerate(elf[at:at+size])})
    return out
def values(c):
    if c.variant==5:return(float(c.sample),)*3,(0.,)*3,.25,.5
    if c.variant==6:return(0.,)*3,(0.,)*3,0.,0.
    if c.variant in(7,8):return((4294967296.,math.inf,math.nan)if c.variant==7 else(-4294967296.,-math.inf,math.nan)),(0.,)*3,.25,.5
    base=((128.,120.,100.),(0.,0.,0.),(255.,255.,255.),(2147483648.,4294967040.,-1.),(-.5,256.,.999))[c.variant]
    amp=((64.,40.,20.),(0.,0.,0.),(0.,0.,0.),(0.,0.,0.),(0.,0.,0.))[c.variant]
    return base,amp,(-6.5,-1.,-0.,0.,.125,3.,6.5,19.)[c.sample%8],(-2.,-.25,-0.,0.,.5,1.,2.,4.)[c.sample%8]
def fixture(c):
    h=STACK+c.phase;r=record(c);m={h+i:(i*17+165)&255 for i in range(-2048,512)}
    for base,size in((r-16,128),(COLOR-64,192)):m.update({base+i:(i*13+90)&255 for i in range(size)})
    base,amp,phase,rate=values(c)
    m[r+13]=c.flags;put(m,r+14,c.lifetime&65535,2);m[r+16]=255;m[r+17]=c.callback&255
    for i,value in enumerate((*base,*amp,phase,rate)):put(m,r+40+4*i,bits(value))
    m.update({COLOR:61,COLOR+1:122,COLOR+2:183,PRIORITY:c.priority});put(m,DIRTY,0x12345678)
    put(m,SYMBOLS['D_800BE9A4'],bits((.5,1.,1.5,2.)[c.sample%4]));put(m,SYMBOLS['D_800BE9E4'],1)
    m.update(constant_bytes());put(m,TABLE+120,ENTRY)
    return m
def mutate(m,c,ordinal):
    r=record(c)
    if ordinal==0 and c.mutation&1:
        for i,v in enumerate((20.,40.,60.,2.,4.,6.,-.25,.75)):put(m,r+40+4*i,bits(v))
        put(m,SYMBOLS['D_800BE9A4'],bits(1.25));m[PRIORITY]=255 if c.sample&1 else 0
    if ordinal==1 and c.mutation&2:put(m,r+40,bits(91.));put(m,r+64,bits(37.));m[PRIORITY]=85
def sample(c):return(0.,-0.,.25,.75,-1.,1.,1.5,-1.5)[c.sample%8]
def public(m,c):
    h=STACK+c.phase;return{p:b for p,b in m.items()if not h-2048<=p<h+512}
def semantic(initial,c,parent=False):
    m=dict(initial);calls=[];r=record(c)
    enabled=True
    if parent:
        if m[r+13]&1:
            value=((read(m,r+14,2)^32768)-32768)-read(m,SYMBOLS['D_800BE9E4']);put(m,r+14,value&65535,2)
        enabled=m[r+17]!=255
        if enabled:assert m[r+17]==30;calls.append((ENTRY,(r,)))
    if enabled:
        calls.append((SINE,(read(m,r+64),)));mutate(m,c,0);v=sample(c);channels=[]
        for i in range(3):
            base=floating(read(m,r+40+4*i));amp=floating(read(m,r+52+4*i));channels.append(converted(rounded(base+rounded(v*amp))))
        calls.append((SUBMIT,tuple(channels)+(0,)))
        if m[PRIORITY]==0:
            for i,value in enumerate(channels):m[COLOR+i]=value
            put(m,DIRTY,1);m[PRIORITY]=0
        value=rounded(floating(read(m,r+64))+rounded(floating(read(m,r+68))*floating(read(m,SYMBOLS['D_800BE9A4']))));put(m,r+64,bits(value))
        calls.append((WRAP,(bits(value),)));mutate(m,c,1);put(m,r+64,bits(-.125*(1+c.sample%8)))
    destroyed=parent and((read(m,r+14,2)^32768)-32768)<0
    if destroyed:calls.append((DESTROY,(r,)))
    return m,calls,destroyed
class Machine(FactoryOracle):
    def __init__(self,words,c,parent=None,connected_services=False):
        self.c=c;self.parent=parent;self.connected_services=connected_services;connected={}
        if parent is not None:connected.update(zip(range(ENTRY,ENTRY+572,4),words));entry=PARENT;words=parent
        else:entry=ENTRY
        helpers=[(SUBMIT,'func_1515D4D4')]
        if connected_services:helpers.extend(((SINE,'sinf'),(WRAP,'func_15144B68')))
        for address,name in helpers:
            data=code(name);ws=struct.unpack('>'+str(len(data)//4)+'I',data);connected.update(zip(range(address,address+len(data),4),ws))
        super().__init__(words,fixture(c),c,entry=entry,s=SYMBOLS,arguments=(record(c),),connected=connected)
        self.initial=dict(self.memory);self.fcsr=self.initial_fcsr=c.fcsr;self.calls=[]
    def execute(self,w):
        op,rs,fn=w>>26,w>>21&31,w&63
        if op==17 and(rs in(2,6)or(rs==16 and fn in(7,36))):AreaOracle.execute(self,w)
        else:super().execute(w)
    def record_call(self,t):
        assert t in(ENTRY,SINE,WRAP,SUBMIT,DESTROY),hex(t)
        args=(self.f[12],)if t in(SINE,WRAP)else tuple(self.r[4:8])if t==SUBMIT else(self.r[4],)
        assert self.fcsr==self.c.fcsr,('conversion control state leaked',hex(t));self.calls.append((t,args))
    def hook(self,t):
        assert t in(SINE,WRAP,DESTROY)
        if t==SINE:mutate(self.memory,self.c,0);answer=bits(sample(self.c))
        elif t==WRAP:mutate(self.memory,self.c,1);answer=bits(-.125*(1+self.c.sample%8))
        else:answer=0
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.f[:20]=[0xa5000000+i for i in range(20)];self.f[0]=answer;self.r[2]=answer
    def verify(self):
        if not self.connected_services:
            want,calls,_=semantic(self.initial,self.c,self.parent is not None)
            assert public(self.memory,self.c)==public(want,self.c)and self.calls==calls,(self.c,self.calls,calls)
        assert self.fcsr==self.c.fcsr
        if self.parent is None:assert self.r[2]==record(self.c)+40
        return self
def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.calls,m.trace,m.condition,m.fcsr
def parent_program():
    data=code('func_15149264');assert len(data)==180
    elf=(B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(elf,PARENT,180);assert elf[at:at+180]==data
    return struct.unpack('>45I',data)
def parent_cases():
    for s,v,m,p,flags,life,cb,priority in itertools.product((0,3,6),(0,1,2),(0,3),(0,8),(0,1),(-1,1,3),(30,255),(0,255)):
        yield Case(s,v,m,0,p,0,priority,flags,life,cb)
def main():
    dest=O/'guest-v21.json';assert not dest.exists();assert json.loads((O/'objects-v19.json').read_bytes())['passed']
    original=struct.unpack('>143I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/'candidate-v17-owner.o',FN),SYMBOLS));selected=tuple(bound_blob(*payload(O/'selected-v19-generic.o',FN),SYMBOLS));assert original==raw==selected
    count=0;seen=set();outputs=set();provider_seen=set()
    for c in cases():
        ms=[Machine(ws,c).run().verify()for ws in(original,raw,selected)];assert state(ms[0])==state(ms[1])==state(ms[2]);seen.update(ms[0].visits);provider_seen.update(ms[0].visits);count+=1
        if c.variant==5:outputs.update(ms[0].memory[COLOR+i]for i in range(3))
    assert outputs==set(range(256))
    parent=parent_program();parents=0;parent_seen=set()
    for c in parent_cases():
        ms=[Machine(ws,c,parent).run().verify()for ws in(original,raw,selected)];assert state(ms[0])==state(ms[1])==state(ms[2]);parent_seen.update(ms[0].visits);parents+=1
    connected=0;service_seen=set()
    for s,phase in itertools.product(range(8),(0,8)):
        c=Case(s,0,0,0,phase);ms=[Machine(ws,c,None,True).run().verify()for ws in(original,raw,selected)];assert state(ms[0])==state(ms[1])==state(ms[2]);service_seen.update(ms[0].visits);connected+=1
    cuts=0
    for c in(Case(),Case(6,3,3),Case(0,6,0,1),Case(0,6,0,2)):
        full=Machine(original,c).run().verify()
        for cut in range(full.all_accesses):
            ms=[]
            for ws in(original,selected):
                m=Machine(ws,c);m.cut=cut
                try:m.run()
                except AccessBoundary:pass
                else:raise AssertionError(('missing access cut',cut))
                ms.append(m)
            assert state(ms[0])==state(ms[1]);cuts+=1
    result=dict(passed=True,cases=count,executions=count*3,visited_root_words=len(set(range(ENTRY,ENTRY+572,4))&seen),direct_original_raw_padded_full_states_and_traces_equal=True,observed_distinct_color_output_bytes=len(outputs),actual45_word_dispatcher_cases=parents,dispatcher_executions=parents*3,dispatcher_words_visited=len(set(range(PARENT,PARENT+180,4))&parent_seen),negative_lifetime_still_runs_enabled_callback_before_destroy_verified=True,actual19_word_color_provider_executed_in_every_enabled_case=True,color_provider_words_visited=len(set(range(SUBMIT,SUBMIT+76,4))&provider_seen),registry_index=30,registry_pointer_address=hex(TABLE+120),actual104_word_sine24_word_wrap_cases=connected,connected_service_executions=connected*3,actual_sine_words_visited=len(set(range(SINE,SINE+416,4))&service_seen),actual_wrap_words_visited=len(set(range(WRAP,WRAP+96,4))&service_seen),access_cut_pairs=cuts,FCSR_conversion_model_bounded_nontrapping_not_hardware_emulation=True,native_defined_C_domain_separate=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
