"""Direct callback, real registry dispatcher and sine/wrap code in bounded MIPS."""
from tools.experiments.game_actor_phase_bytes_15162510_match import *
from dataclasses import dataclass,replace
from functools import lru_cache
import itertools,math
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.test_game_area_sampler_recovery import AreaOracle
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
ENTRY=0x15162510;PARENT=0x151603fc;SINE=0x15047d60;WRAP=0x15144b68;DESTROY=0x1516972c
RECORD=0x30000;ACTOR=0x40000;OTHER=0x41000;TABLE=0x8008b0f0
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
    flags:int=0
    lifetime:int=3
    callback:int=11
def cases():
    for sample,variant,mutation,phase,fcsr in itertools.product(range(8),(0,1,2,3,4,7,8),(0,1,2,3),(0,8),(0,0xa5a50003)):
        yield Case(sample,variant,mutation,0,phase,fcsr)
    for byte in range(256):yield Case(byte,5,0,0,8*(byte&1),0)
    for alias in(1,2):yield Case(0,6,0,alias)
def constants():
    elf=(B/'conker/build/conker.us.elf').read_bytes();out={}
    for address,size in((0x80085eb0,16),(0x80098d90,20),(0x800a56a4,4)):
        at=elf_slot_offset(elf,address,size);out.update({address+i:b for i,b in enumerate(elf[at:at+size])})
    return out
@lru_cache(maxsize=None)
def code(name):return (O/'inventory-v5'/(name+'.bin')).read_bytes()
@lru_cache(maxsize=1)
def constant_bytes():return constants()
def values(c):
    if c.variant==5:return (float(c.sample),float(c.sample),float(c.sample)),(0.,0.,0.),0.25,0.5
    if c.variant==6:return (0.,0.,0.),(0.,0.,0.),0.,0.
    if c.variant in(7,8):return ((4294967296.,math.inf,math.nan)if c.variant==7 else(-4294967296.,-math.inf,math.nan)),(0.,0.,0.),.25,.5
    base=((128.,120.,100.),(0.,0.,0.),(255.,255.,255.),(2147483648.,4294967040.,-1.),(-.5,256.,.999))[c.variant]
    amp=((64.,40.,20.),(0.,0.,0.),(0.,0.,0.),(0.,0.,0.),(0.,0.,0.))[c.variant]
    return base,amp,(-6.5,-1.,-0.,0.,.125,3.,6.5,19.)[c.sample%8],(-2.,-.25,-0.,0.,.5,1.,2.,4.)[c.sample%8]
def fixture(c):
    h=STACK+c.phase;m={h+i:(i*17+165)&255 for i in range(-2048,512)}
    for base,size in((RECORD-16,160),(ACTOR-16,128),(OTHER-16,128)):m.update({base+i:(i*13+90)&255 for i in range(size)})
    base,amp,phase,rate=values(c);target=RECORD+19 if c.alias==1 else RECORD+43 if c.alias==2 else ACTOR
    put(m,RECORD+20,target);m[RECORD+14]=c.flags;m[RECORD+15]=c.callback&255;put(m,RECORD+16,c.lifetime&65535,2)
    for i,value in enumerate((*base,*amp,phase,rate)):put(m,RECORD+24+4*i,bits(value))
    put(m,SYMBOLS['D_800BE9A4'],bits((.5,1.,1.5,2.)[c.sample%4]));put(m,SYMBOLS['D_800BE9E4'],1)
    m.update(constant_bytes());put(m,TABLE+44,ENTRY)
    return m
def mutate(m,c,ordinal):
    if ordinal==0 and c.mutation&1:
        put(m,RECORD+20,OTHER)
        for i,v in enumerate((20.,40.,60.,2.,4.,6.,-.25,.75)):put(m,RECORD+24+4*i,bits(v))
        put(m,SYMBOLS['D_800BE9A4'],bits(1.25))
    if ordinal==1 and c.mutation&2:
        put(m,RECORD+24,bits(91.));put(m,RECORD+48,bits(37.));put(m,RECORD+20,ACTOR)
def sample(c):return (0.,-0.,.25,.75,-1.,1.,1.5,-1.5)[c.sample%8]
def public(m,c):
    h=STACK+c.phase;return{p:b for p,b in m.items()if not h-2048<=p<h+512}
def semantic(initial,c,parent=False):
    m=dict(initial);calls=[];destroyed=False
    if parent:
        timed=False
        if m[RECORD+14]&1:
            n=((read(m,RECORD+16,2)^32768)-32768)-read(m,SYMBOLS['D_800BE9E4']);put(m,RECORD+16,n&65535,2);timed=((n&65535)^32768)-32768<0
        if timed:calls.append((DESTROY,(RECORD,)));return m,calls,True
        if m[RECORD+15]==255:return m,calls,False
        assert m[RECORD+15]==11;calls.append((ENTRY,(RECORD,)))
    calls.append((SINE,(read(m,RECORD+48),)));mutate(m,c,0);v=sample(c)
    for i in range(3):
        base=floating(read(m,RECORD+24+4*i));amp=floating(read(m,RECORD+36+4*i));value=rounded(base+rounded(v*amp));p=read(m,RECORD+20);m[p+5+i]=converted(value)
    value=rounded(floating(read(m,RECORD+48))+rounded(floating(read(m,RECORD+52))*floating(read(m,SYMBOLS['D_800BE9A4']))));put(m,RECORD+48,bits(value))
    calls.append((WRAP,(bits(value),)));mutate(m,c,1);put(m,RECORD+48,bits(-.125*(1+c.sample%8)))
    return m,calls,destroyed
class Machine(FactoryOracle):
    def __init__(self,words,c,parent=None,connected_services=False):
        self.c=c;self.parent=parent;self.connected_services=connected_services
        connected={}
        if parent is not None:connected.update(zip(range(ENTRY,ENTRY+560,4),words));entry=PARENT;words=parent
        else:entry=ENTRY
        if connected_services:
            for address,name in((SINE,'sinf'),(WRAP,'func_15144B68')):
                ws=struct.unpack('>'+str(len(code(name))//4)+'I',code(name));connected.update(zip(range(address,address+4*len(ws),4),ws))
        super().__init__(words,fixture(c),c,entry=entry,s=SYMBOLS,arguments=(RECORD,),connected=connected)
        self.initial=dict(self.memory);self.fcsr=self.initial_fcsr=c.fcsr;self.calls=[];self.return_values=[]
    def execute(self,w):
        op,rs,fn=w>>26,w>>21&31,w&63
        if op==17 and(rs in(2,6)or(rs==16 and fn in(7,36))):AreaOracle.execute(self,w)
        else:super().execute(w)
    def record_call(self,t):
        assert t in(ENTRY,SINE,WRAP,DESTROY),hex(t)
        args=(self.f[12],)if t in(SINE,WRAP)else(self.r[4],)
        assert self.fcsr==self.c.fcsr,('conversion control state leaked',hex(t))
        self.calls.append((t,args))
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
        if self.parent is None:assert self.r[2]==1
        return self
def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.calls,m.trace,m.condition,m.fcsr
def parent_program():
    rom=(C/'conker.us.bin').read_bytes();address=PARENT-(0x15000000-0x2d4b0);data=rom[address:address+164]
    elf=(B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(elf,PARENT,164);assert elf[at:at+164]==data
    return struct.unpack('>41I',data)
def main():
    dest=O/'guest-v16.json';assert not dest.exists();assert json.loads((O/'objects-v14.json').read_bytes())['passed']
    original=struct.unpack('>140I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/'candidate-v12-owner.o',FN),SYMBOLS));selected=tuple(bound_blob(*payload(O/'selected-v14-generic.o',FN),SYMBOLS));assert original==raw==selected
    count=0;seen=set();output_values=set()
    for c in cases():
        ms=[Machine(ws,c).run().verify()for ws in(original,raw,selected)];assert state(ms[0])==state(ms[1])==state(ms[2]);seen.update(ms[0].visits);count+=1
        if c.variant==5 and c.mutation==0:output_values.update(ms[0].memory[ACTOR+i]for i in(5,6,7))
    assert output_values==set(range(256))
    parent=parent_program();parents=0;parent_seen=set()
    for c in(Case(s,v,m,0,p,0,flags,life,cb)for s,v,m,p,flags,life,cb in itertools.product((0,3,6),(0,1,2),(0,3),(0,8),(0,1),(-1,3),(11,255))):
        ms=[Machine(ws,c,parent).run().verify()for ws in(original,raw,selected)];assert state(ms[0])==state(ms[1])==state(ms[2]);parent_seen.update(ms[0].visits);parents+=1
    connected=0;service_seen=set()
    for s,phase in itertools.product(range(8),(0,8)):
        c=Case(s,0,0,0,phase);ms=[Machine(ws,c,None,True).run().verify()for ws in(original,raw,selected)]
        assert state(ms[0])==state(ms[1])==state(ms[2]);service_seen.update(ms[0].visits);connected+=1
    cuts=0
    for c in(Case(0),Case(6,3,3),Case(0,6,0,1),Case(0,6,0,2)):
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
    result=dict(passed=True,cases=count,executions=count*3,visited_root_words=len(set(range(ENTRY,ENTRY+560,4))&seen),
      direct_original_raw_padded_full_states_and_traces_equal=True,observed_distinct_actor_output_bytes=len(output_values),actual41_word_registered_dispatcher_cases=parents,dispatcher_executions=parents*3,
      dispatcher_words_visited=len(set(range(PARENT,PARENT+164,4))&parent_seen),registry_index=11,registry_pointer_address=hex(TABLE+44),
      actual104_word_sine24_word_wrap_cases=connected,connected_service_executions=connected*3,
      actual_sine_words_visited=len(set(range(SINE,SINE+416,4))&service_seen),actual_wrap_words_visited=len(set(range(WRAP,WRAP+96,4))&service_seen),
      access_cut_pairs=cuts,all256_output_byte_values_callback_mutations_two_stack_phases_aliases_and_FCSR_restore_checked=True,
      FCSR_conversion_model_bounded_nontrapping_not_hardware_emulation=True,native_C_defined_domain_is_separate=True,
      source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
