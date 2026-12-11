"""Original/raw/padded ring integration, bit-copy projection and bounded access cuts."""
from tools.tests.game_attachment_ring_update_1519d240_match_inventory import *
from dataclasses import dataclass,replace
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
import itertools
ENTRY=0x1519d240;EFFECT=0x30000;PAYLOAD=0x60000;PARTICLES=0x50000;TIME=0x800be9a4;TICKS=0x800be9e4
U=lambda n:n&0xffffffff
signed8=lambda n:((n&255)^128)-128
signed16=lambda n:((n&65535)^32768)-32768
@dataclass(frozen=True)
class Case:
    capacity:int=11
    front:int=0
    tail:int=5
    count:int=5
    flags:int=2
    ticks:int=1
    dt:int=0x3f000000
    seed:int=0
    phase:int=0
    copy_word:int=-1
    alias_dt:bool=False
def storage(c):return TIME-12 if c.alias_dt else PARTICLES
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-256,256)}
    base=storage(c)
    assert not(STACK-256<=PAYLOAD<STACK+256)and not(STACK-256<=EFFECT<STACK+256)and not(STACK-256<=base<STACK+256)
    for address,size in((EFFECT-32,224),(PAYLOAD-32,160),(base-32,c.capacity*36+64)):
        m.update({address+i:(i*13+c.seed*19+90)&255 for i in range(size)})
    put(m,EFFECT+148,base);put(m,EFFECT+152,PAYLOAD)
    for at,value in((37,c.capacity),(44,c.count),(45,c.front),(46,c.tail)):m[EFFECT+at]=value&255
    m[PAYLOAD+6]=c.flags&255
    for at,value in((36,1.5),(48,.5),(52,-.125)):put(m,PAYLOAD+at,bits(value))
    put(m,PAYLOAD+70,(-3,-1,0,1,32767)[c.seed%5],2)
    life=(-32768,-1,0,1,32767);delay=(-32768,0,1,32767,-1)
    for i in range(c.capacity):
        p=base+i*36
        for j in range(3):
            value=U(c.copy_word^(0x80000000 if j==1 else 0x13579bdf if j==2 else 0))if c.copy_word>=0 else bits((i+1)*.25-j*1.5)
            put(m,p+4*j,value);put(m,p+12+4*j,bits((j-1)*.5+(i%4)*.125))
        put(m,p+24,bits(1.25));put(m,p+28,life[(i+c.seed)%5],2);put(m,p+30,delay[(i+c.seed)%5],2)
    put(m,TIME,c.dt);put(m,TICKS,c.ticks)
    return m
def reference(initial,c):
    m=dict(initial);base=read(m,EFFECT+148);payload=read(m,EFFECT+152);count=signed8(m[EFFECT+44]);updated=[]
    if count<2 and m[payload+6]&1:return m,0,updated
    cursor=signed8(m[EFFECT+46]);front=signed8(m[EFFECT+45])
    if cursor!=front:
        for _ in range(c.capacity+1):
            cursor-=1
            if cursor<0:cursor=m[EFFECT+37]-1
            p=base+cursor*36;updated.append(cursor);m[p+32]=255;delay=signed16(read(m,p+30,2))
            def value(at):return floating(read(m,at))
            put(m,p+12,bits(value(p+12)*value(payload+48)))
            put(m,p+16,bits(value(p+16)+floating(bits(value(payload+36)*value(TIME)))))
            put(m,p+20,bits(value(p+20)*value(payload+48)))
            for axis in range(3):put(m,p+axis*4,bits(value(p+axis*4)+floating(bits(value(p+12+axis*4)*value(TIME)))))
            if delay>0:put(m,p+30,delay-read(m,TICKS),2)
            else:put(m,p+28,read(m,p+28,2)-read(m,TICKS)*signed16(read(m,payload+70,2)),2)
            put(m,p+24,bits(value(p+24)+floating(bits(value(TIME)*value(payload+52)))))
            if signed16(read(m,p+28,2))<0:
                m[payload+6]&=253;front=signed8(m[EFFECT+45])
                for _ in range(c.capacity+1):
                    if front==cursor:break
                    front=signed8(front+1);m[EFFECT+45]=front&255
                    if front==m[EFFECT+37]:front=0;m[EFFECT+45]=0
                    m[EFFECT+44]=(m[EFFECT+44]-1)&255
                else:raise AssertionError('Reference retirement did not converge')
                put(m,base+front*36+28,0,2)
            front=signed8(m[EFFECT+45])
            if cursor==front:break
        else:raise AssertionError('Reference reverse walk did not converge')
        count=signed8(m[EFFECT+44])
    for axis in range(3):put(m,EFFECT+84+axis*4,read(m,base+front*36+axis*4)if count>0 else 0)
    return m,1,updated
class Machine(FactoryOracle):
    def __init__(self,words,c,initial=None,entry=ENTRY,connected=None):
        super().__init__(words,fixture(c)if initial is None else initial,c,entry=entry,s=SYMBOLS,connected=connected,arguments=(EFFECT,))
        self.cut=None;self.all_accesses=0;self.trace=[]
    def record_call(self,target):raise AssertionError(('Unexpected leaf call',hex(target)))
    def hook(self,target):raise AssertionError(hex(target))
def full(m):return m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.trace
def projection(m):return m.memory,m.r[2],m.r[16:24],m.r[28:32],m.f[20:],m.hi,m.lo,m.calls,m.trace
def corpus():
    seen=set()
    for capacity in(1,2,3,11,15,127):
        for front in sorted({0,capacity-1,capacity//2}):
            for tail in sorted({front,(front+1)%capacity,(front-1)%capacity,0}):
                for flags,seed,phase in itertools.product((2,3),range(4),(0,8)):
                    c=Case(capacity=capacity,front=front,tail=tail,count=(tail-front)%capacity,flags=flags,seed=seed,phase=phase)
                    if c not in seen:seen.add(c);yield c
    for ticks,seed in itertools.product((0,1,2,0xffffffff,0x7fffffff,0x80000000),range(5)):
        yield Case(capacity=15,front=14,tail=7,count=8,ticks=ticks,seed=seed)
    for byte in range(256):
        yield Case(capacity=1,front=0,tail=0,count=1,flags=byte,copy_word=U(byte*1664525+1013904223))
        for flags in(2,3):yield Case(capacity=1,front=0,tail=0,count=signed8(byte),flags=flags)
    patterns=(0,0x80000000,1,0x80000001,0x7f7fffff,0xff7fffff,0x7f800000,0xff800000,0x7fc00001,0xffc00001,0x7f800001,0xff800001,0x7fffffff,0xffffffff)
    patterns+=tuple(U(i*1664525+1013904223)for i in range(4096))
    for word in patterns:yield Case(capacity=1,front=0,tail=0,count=1,flags=2,copy_word=word)
    yield Case(capacity=2,front=0,tail=1,count=1,seed=3,alias_dt=True)
def main():
    dest=O/'guest-v15.json';assert not dest.exists()and json.loads((O/'interfaces-v13.json').read_bytes())['passed']
    original=struct.unpack('>133I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/'candidate-v9-owner.o',FN),SYMBOLS));padded=tuple(bound_blob(*payload(O/'selected-v11-generic.o',FN),SYMBOLS));assert original==padded
    count=0;seen=set();copy_patterns=set();signed_counts=set();flag_values=set();updated_total=0
    for c in corpus():
        initial=fixture(c);expected,answer,updated=reference(initial,c);ms=[Machine(ws,c,initial).run()for ws in(original,raw,padded)]
        for m in ms:
            actual={p:b for p,b in m.memory.items()if not STACK-256<=p<STACK+256};gold={p:b for p,b in expected.items()if not STACK-256<=p<STACK+256}
            assert actual==gold and m.r[2]==answer,(c,'Independent ring state differs')
        assert full(ms[0])==full(ms[2]),(c,'Original/padded states differ')
        assert projection(ms[0])==projection(ms[1]),(c,'Raw public memory, ABI or access-order differs')
        seen.update(ms[0].visits);signed_counts.add(c.count&255);flag_values.add(c.flags&255);updated_total+=len(updated)
        if c.copy_word>=0 and answer and c.count>0:copy_patterns.add(c.copy_word)
        count+=1
    reached=seen&set(range(ENTRY,ENTRY+532,4));assert len(reached)==132 and ENTRY+14*4 not in reached,len(reached)
    assert signed_counts==flag_values==set(range(256))
    cuts=0
    for c in(Case(capacity=3,front=2,tail=1,count=2,seed=0),Case(capacity=1,front=0,tail=0,count=1,copy_word=0x7f800001),Case(capacity=1,front=0,tail=0,count=0,flags=3)):
        root=Machine(original,c).run()
        for at in range(root.all_accesses):
            models=[]
            for ws in(original,padded):
                m=Machine(ws,c);m.cut=at
                try:m.run()
                except AccessBoundary:pass
                else:raise AssertionError('Access cut did not fire')
                assert m.all_accesses==at;models.append(m)
            assert full(models[0])==full(models[1]);cuts+=1
    result=dict(passed=True,cases=count,executions=count*3,original_words_visited=len(reached),unreachable_original_word_retained_and_unvisited='0x1519D278',updated_particle_iterations=updated_total,all256_controller_count_bytes_and_flags_observed=True,copy_word_patterns_observed=len(copy_patterns),infinities_qNaNs_sNaNs_signed_zero_and_subnormals_copied_by_bits=True,original_padded_full_states_identical=True,raw_memory_return_saved_register_and_complete_memory_trace_projection_identical=True,raw_caller_saved_FPR_and_GPR_allocation_not_observable_ABI=True,original_padded_access_cut_pairs=cuts,one_guest_only_time_global_particle_alias=True,FPU_available_model=True,COP1_unusable_exceptions_and_full_hardware_FCSR_not_modeled=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
