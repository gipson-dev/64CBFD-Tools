"""Complete original/raw/padded bounds behavior with typed helper observers."""
from tools.tests.game_framebuffer_bounds_150ce200_match_objects import *
from dataclasses import dataclass,replace
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_animation_timeline_oracle import bits,floating,signed
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
import itertools,math
RECORD,OWNER_ADDRESS,MATRIX=0x30000,0x50000,0x70000
DATA=RECORD+24;TRANSFORM=0x15143134;PROJECT=0x15144cec
POINT,SELECTOR,LIMIT=0x800a07f0,0x80082fa4,0x800a0800
F=lambda x:floating(bits(x));U=lambda x:x&0xffffffff
@dataclass(frozen=True)
class Case:
    index:int=0
    state:int=1
    identity:int=225
    owner_identity:int=225
    matrix:int=1
    project:int=1
    flags:int=170
    x:int=0x43118000
    y:int=0x42c80000
    radius_x:int=0x41c80000
    radius_y:int=0x41a00000
    inverse:int=0x3f800000
    selector:int=0xa5ab0002
    mutation:int=0
    phase:int=0
    seed:int=0

def corpus():
    n=0
    def row(**kwargs):
        nonlocal n
        c=Case(index=n,phase=(n%2)*8,seed=n,**kwargs);n+=1;return c
    yield row()
    for flags in range(256):yield row(flags=flags,selector=U(0xa5ab0000|flags))
    for identity in range(256):
        yield row(identity=identity,owner_identity=identity)
        yield row(identity=identity,owner_identity=identity^0x80)
    for selector in range(256):yield row(selector=U(0x87650000|selector),project=(0,1,0xffffffff,0x80000000)[selector%4])
    for state,matrix,project,mutation in itertools.product((0,1,0xffffffff,0x80000000),(0,1),(0,1,0xffffffff),(0,1,2,3)):yield row(state=state,matrix=matrix,project=project,mutation=mutation)
    for x,y,radius,inverse in itertools.product((-500.,-.9,0.,.9,145.5,291.,291.999,500.),(-500.,-.9,0.,100.5,215.,215.999,500.),(0.,1.,25.,30000.,-4.),(0.,.5,1.,-.5,.005)):
        yield row(x=bits(x),y=bits(y),radius_x=bits(radius),radius_y=bits(radius*.75),inverse=bits(inverse))
    for field in('x','y','radius_x','radius_y','inverse'):
        for value in(0,0x80000000,1,0x80000001,0x7fffff,0x800000,0x7f7fffff,0xff7fffff,0x7f800000,0xff800000,0x7fc12345):yield row(**{field:value})
    for x,y in((2147483520.,-2147483648.),(-2147483520.,2147483520.),(-2.,-3.),(290.,214.)):
        yield row(x=bits(x),y=bits(y))

def fixture(c):
    m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-256,256)}
    for base,size in((RECORD-32,0x948),(OWNER_ADDRESS-32,876),(MATRIX+0xce0,128),(POINT,16),(SELECTOR,4),(LIMIT,4)):
        m.update({base+i:(i*13+c.seed*19+165)&255 for i in range(size)})
    put(m,DATA,OWNER_ADDRESS);m[DATA+4]=c.identity;m[DATA+20]=c.flags;put(m,DATA+8,c.radius_x);put(m,DATA+12,c.radius_y);put(m,OWNER_ADDRESS,c.state);m[OWNER_ADDRESS+59]=c.owner_identity;put(m,OWNER_ADDRESS+468,MATRIX if c.matrix else 0);put(m,SELECTOR,c.selector);put(m,LIMIT,bits(291.0))
    for i,v in enumerate((0.,-49.,-2.)):put(m,POINT+4*i,bits(v))
    return m

def mutation(m,c,stage):
    if stage==TRANSFORM and c.mutation&1:
        put(m,OWNER_ADDRESS,0);m[OWNER_ADDRESS+59]^=90;put(m,DATA,0);put(m,DATA+8,bits(5.25));put(m,DATA+12,bits(-7.5));put(m,SELECTOR,U(c.selector^0x13572469))
    if stage==PROJECT and c.mutation&2:
        put(m,DATA+8,bits(2.25));put(m,DATA+12,bits(3.5));m[DATA+20]=91;put(m,SELECTOR,U(read(m,SELECTOR)^0x24681357))

def helper_effect(m,c,target,args,home):
    if target==TRANSFORM:
        for i,v in enumerate((1.25,-2.5,3.75)):put(m,args[1]+4*i,bits(v))
    else:
        assert target==PROJECT
        put(m,args[1],c.x);put(m,args[1]+4,c.y);put(m,args[2],bits(37.0));put(m,args[3],bits(46.0));put(m,args[4],c.inverse)
    mutation(m,c,target)
    for i in range(4):put(m,home+4*i,0xb5000000+i)

def trunc(value):
    if not math.isfinite(value)or value< -2147483648.0 or value>=2147483648.0:return 0x80000000
    return U(math.trunc(value))

def bounds(m,c):
    x,y=floating(read(m,DATA+40)),floating(read(m,DATA+44));inv=floating(c.inverse);dx=F(floating(read(m,DATA+8))*inv);dy=F(floating(read(m,DATA+12))*inv)
    corners=[trunc(F(x-dx)),trunc(F(y-dy)),trunc(F(x+dx)),trunc(F(y+dy))]
    for i,v in enumerate(corners):put(m,DATA+24+4*i,v)
    a,b,d,e=(F(float(signed(v)))for v in corners)
    if 291.0<a or d<0.0 or 215.0<b or e<0.0:m[DATA+20]&=254
    else:
        for i,v in enumerate((0 if a<0.0 else corners[0],0 if b<0.0 else corners[1],291 if 291.0<d else corners[2],215 if 215.0<e else corners[3])):put(m,DATA+24+4*i,v)
        m[DATA+20]|=1

def reference(c,initial,return_address=0xdead0000):
    m=dict(initial);home=STACK+c.phase-80;put(m,home+28,return_address);calls=[]
    if not c.state or c.identity!=c.owner_identity:return m,calls,0
    if not c.matrix:m[DATA+20]&=254;return m,calls,1
    put(m,home+40,DATA);a=(POINT,home+64,MATRIX+0xd00);calls.append((TRANSFORM,a));helper_effect(m,c,TRANSFORM,a,home)
    put(m,home+16,home+52);selector=read(m,SELECTOR);put(m,home+20,selector);a=(home+64,DATA+40,home+60,home+56,home+52,selector);calls.append((PROJECT,a));helper_effect(m,c,PROJECT,a,home)
    if c.project:bounds(m,c)
    else:m[DATA+20]&=254
    return m,calls,1

class Machine(FactoryOracle):
    def execute(self,word):
        if word>>26==17 and word>>21&31==16 and word&63==13:
            # Bounded R4300 result with COP1 available and exceptions disabled.
            # The shared oracle deliberately rejects these out-of-range cases.
            source=word>>11&31;destination=word>>6&31
            value=floating(self.f[source])
            self.f[destination]=0x80000000 if not math.isfinite(value)or value< -2147483648.0 or value>=2147483648.0 else U(math.trunc(value))
            return
        super().execute(word)
    def __init__(self,words,c,initial=None,entry=ENTRY,args=None,connected=None):super().__init__(words,fixture(c)if initial is None else dict(initial),c,entry=entry,arguments=(RECORD,)if args is None else args,connected=connected)
    def record_call(self,target):
        count={TRANSFORM:3,PROJECT:6}.get(target);assert count is not None,hex(target);a=tuple(map(U,self.arguments(count)));home=STACK+self.case.phase-80
        if target==TRANSFORM:assert a==(POINT,home+64,MATRIX+0xd00),a
        else:
            assert a[:5]==(home+64,DATA+40,home+60,home+56,home+52),a
            assert a[5]==read(self.memory,SELECTOR),a
            assert tuple(read(self.memory,a[0]+4*i)for i in range(3))==tuple(bits(x)for x in(1.25,-2.5,3.75))
        self.calls.append((target,a));self.events.append(('CALL',target,a))
    def hook(self,target):
        a=self.calls[-1][1];helper_effect(self.memory,self.case,target,a,self.r[29])
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(self.case.project if target==PROJECT else 0xdeadbeef)

def full(m):return m.memory,m.r,m.f,m.events,m.calls,m.current_pc,m.delay_of,m.trace
def variants():
    original=struct.unpack('>148I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(RAW,FN),dict(SYMBOLS,**{'.rodata':SYMBOLS['D_800A0800']})));padded=tuple(bound_blob(*payload(O/'selected-v20-generic.o',FN),SYMBOLS));assert original==padded;return original,raw,padded

def main():
    dest=O/'guest-v24.json';assert not dest.exists()and json.loads((O/'interfaces-v22.json').read_bytes())['passed'];ws=variants();cases=list(corpus());seen=set();normal=0
    for c in cases:
        initial=fixture(c);ms=[Machine(w,c,initial)for w in ws];expected,calls,answer=reference(c,initial,ms[0].before[31])
        for m in ms:
            m.run();assert m.memory==expected,(c,'complete memory',next(((hex(a),expected.get(a),m.memory.get(a))for a in set(m.memory)|set(expected)if m.memory.get(a)!=expected.get(a)),None));assert m.calls==calls and m.r[2]==answer,(c,'calls/return',m.calls,calls,m.r[2],answer);assert m.f[20:]==m.saved_f
        assert full(ms[0])==full(ms[2]),(c,'original/padded complete state');seen.update(ms[0].visits);normal+=1
    cuts=0
    for c in(Case(),Case(state=0),Case(x=bits(-2.),y=bits(-3.)),Case(x=bits(290.),y=bits(214.))):
        root=Machine(ws[0],c).run()
        for at in range(root.all_accesses):
            pair=[]
            for w in(ws[0],ws[2]):
                m=Machine(w,c);m.cut=at
                try:m.run()
                except AccessBoundary:pass
                else:raise AssertionError('Access cut did not fire')
                assert m.all_accesses==at;pair.append(m)
            assert full(pair[0])==full(pair[1]);cuts+=1
    reached=seen&set(range(ENTRY,ENTRY+592,4));unreachable=sorted(set(range(ENTRY,ENTRY+592,4))-reached);assert len(reached)>=144,(len(reached),unreachable)
    result=dict(passed=True,cases=normal,executions=normal*3,original_words_visited=len(reached),unreachable_words=[hex(v)for v in unreachable],all256_flag_identity_and_selector_bytes=True,full_signed32_state_and_projection_results=True,positive_negative_fractional_and_clipping_boundaries=True,zero_subnormal_Inf_NaN_guest_only_conversion_cases=True,typed_point_union_and_three_local_output_pointers_observed=True,legal_global_helper_mutations_qualified=True,all_memory_including_original80byte_frame_raw_original_padded_equal=True,calls_and_return_values_equal=True,callee_saved_GPR_FPR_and_SP_checked=True,original_padded_complete_states_equal=True,original_padded_fired_access_cut_pairs=cuts,helpers_are_typed_observers_not_actual_deep_implementations=True,guest_volatile_high_selector_home_bits_observed_native_only_low_byte_contract=True,raw_full_access_prefix_private_register_or_FCSR_parity_not_claimed=True,hardware_COP1_exceptions_not_modeled=True,invalid_truncation_guest_only_INT_MIN_result_model=True,prior_v23_failed_on_shared_oracle_conversion_boundary_before_receipt=True,source_SHA256=sha(SELECTED),source_installed=False,matching_credit=0,goal_status='active');dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
