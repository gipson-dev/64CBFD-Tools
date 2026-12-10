"""Independent byte-angle, live-position and persistent packet contracts."""
from tools.experiments.game_actor_burst_150aeeb0_match import *
from dataclasses import dataclass,replace
from functools import lru_cache
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_view_fov_transfer import fp
ENTRY=0x150aeeb0;INTEGER=0x150ada20;FLOAT=0x150ada68;SINE=0x151423d8;FACTORY=0x15147da0
ACTOR=0x30000
U=lambda x:x&0xffffffff
@dataclass(frozen=True)
class Case:
    present:int=1
    flags:int=255
    stop:int=30
    sample:int=0
    pattern:int=0
    mutate:int=0
    phase:int=0

def cases():
    import itertools
    for stop,sample,flags,mutate,phase in itertools.product((0,1,3,29,30),range(6),(0,255),(0,1,3),(0,8)):
        yield Case(flags=flags,stop=stop,sample=sample,pattern=sample%3,mutate=mutate,phase=phase)
    for flags in range(256):yield Case(flags=flags,stop=0,sample=flags%6,pattern=flags%3)
    for flags in (0,0xffffffff,0x12345680):
        yield Case(present=0,flags=flags,phase=8)
        yield Case(flags=flags,stop=2,mutate=7,phase=8)

def homes(c,raw=False):
    h=STACK+c.phase
    return dict(request=h-28,payload=h-60,render=h-(92 if raw else 100))

def fixture(c):
    h=STACK+c.phase;m={h+i:(i*17+c.pattern*31+165)&255 for i in range(-1536,256)}
    m.update({ACTOR+i:(i*13+c.pattern*29+90)&255 for i in range(0x400)})
    positions=((0.0,-0.0,1.0),(23.25,-19.5,6.125),(-256.0,128.0,-32.0))[c.pattern]
    for i,f in enumerate(positions):put(m,ACTOR+0x14+4*i,bits(f))
    put(m,ACTOR+0x184,(0,0x12345678,0xffffffff)[c.pattern])
    return m

def public(m,c):
    h=STACK+c.phase
    return {a:b for a,b in m.items()if not h-1536<=a<h+256}

def integer(c,index):
    values=(0,1,20,21,25,26,6,7,255,256,32767,32768,65535,65536,0x7fffffff,0x80000000,0xffffffff)
    return values[(index*7+c.sample*3)%len(values)]

def random(c,index):
    values=(0,0x80000000,0x3e800000,0x3f000000,0x3f7fffff,0x3f800000,0x40000000,0xbf000000)
    return values[(index*3+c.sample)%len(values)]

def sine(c,angle):
    if c.pattern==0 and angle in(0,128):return 0x80000000 if angle==128 else 0
    return bits((angle-128)*0.0078125)

def helper_effect(m,c,target,index):
    if c.mutate&1:
        tag={INTEGER:1,SINE:2,FLOAT:3}[target]
        for axis in range(3):put(m,ACTOR+0x14+4*axis,bits((index*3+tag*7-axis*5-30)*0.25))
        put(m,ACTOR+0x184,U(0xdead0000+tag*31+index))

def packet_effect(m,c,h,index):
    if c.mutate&2:
        put(m,h['request']+14,(read(m,h['request']+14,2)+1)&65535,2)
        m[h['payload']+0x19]^=1;m[h['payload']+0x1a]=(m[h['payload']+0x1a]+7)&255
        put(m,h['render']+4,U(read(m,h['render']+4)+3));m[h['render']+0x1d]^=1
    if c.mutate&4:put(m,STACK+c.phase+4,U(0xa5c30000+index*19+0x80))

def snapshot(m,h,defined=False):
    masks=dict(request=tuple(range(20))+(21,),payload=tuple(range(20))+tuple(range(24,28)),render=tuple(range(30)))
    sizes=dict(request=28,payload=32,render=32)
    return tuple(bytes(m[h[name]+i]for i in(masks[name]if defined else range(sizes[name])))for name in('request','payload','render'))

def factory_args(m,c,h):
    return(h['request'],h['payload'],0,1,3,0,0,0,0,0,0,h['render'],0,m[STACK+c.phase+7],0)

def reference(initial,c,raw=False):
    m=dict(initial);h=homes(c,raw);calls=[];observations=[];defined=[];counters={INTEGER:0,SINE:0,FLOAT:0}
    put(m,STACK+c.phase+4,U(c.flags))
    if not c.present:return dict(memory=public(m,c),calls=calls,packets=observations,defined=defined,objects=())
    def service(target,args=()):
        i=counters[target];counters[target]+=1;calls.append((target,args));helper_effect(m,c,target,i)
        return integer(c,i)if target==INTEGER else random(c,i)if target==FLOAT else sine(c,args[0])
    for off,v in enumerate((0,1,0x160600,3,16,128,32)):put(m,h['render']+4*off,v)
    m[h['render']+28]=0;m[h['render']+29]=9
    put(m,h['request']+16,1);put(m,h['request']+14,1,2)
    for off,v in((25,8),(26,U(255-U((read(m,ACTOR+0x184)>>5)<<6))&255),(24,40),(27,255)):m[h['payload']+off]=v
    for attempt in range(30):
        yaw=service(INTEGER)&255;pitch=(-40-service(INTEGER)%21)&255
        ps=service(SINE,(pitch,));pc=service(SINE,((pitch-64)&255,));ys=service(SINE,(yaw,));yc=service(SINE,((yaw-64)&255,))
        speed=fp(fp(service(FLOAT),bits(5.0),'mul'),bits(10.0),'add')
        put(m,h['request'],fp(read(m,ACTOR+20),fp(bits(100.0),yc,'mul'),'add'))
        y=service(FLOAT);put(m,h['request']+4,fp(fp(y,bits(15.0),'mul'),read(m,ACTOR+24),'add'))
        put(m,h['request']+8,fp(read(m,ACTOR+28),fp(bits(100.0),ys,'mul'),'add'))
        m[h['request']+21]=service(INTEGER)%7+3
        put(m,h['request']+12,service(INTEGER)%26+35,2)
        put(m,h['payload'],fp(fp(service(FLOAT),bits(6.0),'mul'),bits(2.0),'add'))
        put(m,h['payload']+16,fp(service(FLOAT),bits(1.0),'add'))
        speed2=fp(speed,ps,'mul')
        for off,v in((4,fp(speed2,yc,'mul')),(8,fp(speed^0x80000000,pc,'mul')),(12,fp(speed2,ys,'mul'))):put(m,h['payload']+off,v)
        args=factory_args(m,c,h);calls.append((FACTORY,args));observations.append(snapshot(m,h));defined.append(snapshot(m,h,True))
        packet_effect(m,c,h,attempt)
        if attempt==c.stop:break
    return dict(memory=public(m,c),calls=calls,packets=observations,defined=defined,objects=snapshot(m,h,True))

class Machine(FactoryOracle):
    def __init__(self,words,c,raw=False,entry=ENTRY,arguments=None,connected=None,memory=None):
        self.c,self.raw=c,raw;self.packets=[];self.defined=[];self.service_counts={INTEGER:0,SINE:0,FLOAT:0,FACTORY:0}
        super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,s=SYMBOLS,arguments=(ACTOR if c.present else 0,c.flags)if arguments is None else arguments,connected=connected)
        self.initial=dict(self.memory);self.before_f=self.f[:]
    def execute(self,word):
        if word>>26==17 and word>>21&31==16 and word&63==7:
            self.f[word>>6&31]=self.f[word>>11&31]^0x80000000
            return
        super().execute(word)
    def record_call(self,target):
        assert target in self.service_counts,('unbounded service',hex(target))
        args=tuple(self.arguments(15 if target==FACTORY else 1 if target==SINE else 0))
        self.calls.append((target,args));self.events.append(('CALL',target,args));self.service_counts[target]+=1
        if target==FACTORY:
            h=dict(request=args[0],payload=args[1],render=args[11]);self.packets.append(snapshot(self.memory,h));self.defined.append(snapshot(self.memory,h,True))
    def hook(self,target):
        index=self.service_counts[target]-1;value=0
        if target==FACTORY:
            packet_effect(self.memory,self.c,homes(self.c,self.raw),index)
            value=0 if index==self.c.stop else (1,0x50000,0xffffffff)[self.c.sample%3]
        else:helper_effect(self.memory,self.c,target,index)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011
        if target==INTEGER:self.r[2]=integer(self.c,index)
        elif target==SINE:self.f[0]=sine(self.c,self.calls[-1][1][0])
        elif target==FLOAT:self.f[0]=random(self.c,index)
        else:self.r[2]=value
    def verify(self):
        wanted=reference(self.initial,self.c,self.raw)
        assert self.calls==wanted['calls'],(self.c,'calls',self.calls[:14],wanted['calls'][:14])
        assert self.packets==wanted['packets']and self.defined==wanted['defined'],(self.c,'packet values')
        assert public(self.memory,self.c)==wanted['memory'],(self.c,'public memory')
        if self.c.present:assert snapshot(self.memory,homes(self.c,self.raw),True)==wanted['objects'],(self.c,'persistent objects')
        assert all(self.r[r]==self.before[r]for r in(*range(16,24),28,29,30))and self.f[20:]==self.before_f[20:]
        return self

@lru_cache(maxsize=1)
def streams():
    truth=struct.unpack('>196I',(O/'original-target.bin').read_bytes())
    raw=tuple(bound_blob(*payload(O/'candidate-v19-owner.o',FN),SYMBOLS))
    final=tuple(bound_blob(*payload(O/'selected-v20-generated.o',FN),SYMBOLS))
    assert truth==final and len(raw)==196
    return truth,raw,final

def state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.calls,m.packets,m.defined,m.trace,m.condition)
def canonical(m):
    h=homes(m.c,m.raw);calls=[]
    for target,args in m.calls:
        a=list(args)
        if target==FACTORY:a[0]='request';a[1]='payload';a[11]='render'
        calls.append((target,tuple(a)))
    return(public(m.memory,m.c),calls,m.defined,snapshot(m.memory,h,True)if m.c.present else (),m.r[16:24],m.r[28:31],m.f[20:])

def main():
    dest=O/'guest-v21.json';assert not dest.exists();count=0;covered=set();attempts=0
    for c in cases():
        original,raw,final=[Machine(w,c,index==1).run().verify()for index,w in enumerate(streams())]
        assert state(original)==state(final),(c,'complete original/normalized state')
        assert canonical(original)==canonical(raw),(c,'raw defined state')
        covered.update(original.visits);count+=1;attempts+=len(original.packets)*3
    visited=[i for i in range(196)if ENTRY+4*i in covered];unvisited=sorted(set(range(196))-set(visited));assert unvisited==[73,119,128],unvisited
    result=dict(passed=True,cases=count,executions=count*3,factory_entries=attempts,retail_words_visited=len(visited),unreachable_divide_by_zero_break_indices=unvisited,
        original_normalized_complete_states_and_access_traces_equal=True,raw_defined_public_and_persistent_packet_values_equal=True,
        every_factory_lane_and_live_actor_position_reload_checked=True,snapshot_alpha_and_packet_defaults_persist_across_iterations=True,
        failure_at_first_middle_last_and_full30_attempt_cap_checked=True,full32_bit_integer_samples_and_all256_flag_bytes_checked=True,
        raw_s16_yaw_narrowing_before_low_byte_mask_qualified_on_target_ABI=True,
        all_GPR_and_six_saved_FPR_pair_lifetimes_checked=True,guest_only_incoming_flag_home_mutations_separate=True,
        raw_frame_and_render_home_mapping_explicit=True,unwritten_native_packet_bytes_not_specified=True,
        four_services_bounded_here_original_provider_and_caller_gates_still_required=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
