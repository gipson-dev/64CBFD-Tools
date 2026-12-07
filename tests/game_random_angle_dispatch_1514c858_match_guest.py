"""Independent angular sampler model, adverse callbacks and literal sine/64-bit RNG."""
from tools.experiments.game_random_angle_dispatch_1514c858_match import *
from dataclasses import dataclass,replace
import itertools,math
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_actor_burst_consumer_match import TrackedCode
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
ENTRY=0x1514c858;TABLE=0x8008aa00;SINE=0x151423d8;RNG=0x150ada20;SEED=0x800885b0;LUT=0x8009a220
CB=0x19010000;ALT=0x19010004;MARK=0x60000;CONTEXT=0x61000
U=lambda v:v&0xffffffff;MASK64=(1<<64)-1;half=lambda v:((v&65535)^32768)-32768
image=(B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(image,LUT,260);SINE_BITS=struct.unpack('>65I',image[at:at+260]);del image
def fp(op,a,b):
    a,b=floating(a),floating(b);return bits(a+b if op=='add'else a-b if op=='sub'else a*b)
def sine(word):
    a=word&255;index=64-(a&63)if a&64 else a&63;v=SINE_BITS[index]
    return v^(0x80000000 if a&192 not in(0,192)else 0)
@dataclass(frozen=True)
class Case:
    x:int=0x3fa00000;y:int=0xc0200000;z:int=0x40700000;radius:int=0x41200000
    start:int=319;low:int=0;high:int=255;count:int=3;selector:int=8;style:int=0x81234567;extra:int=0x3f400000;context:int=0;channel:int=254
    mode:int=1;fail:int=100;mutation:int=0;random:int=0xffffffff;seed_low:int=0xaabbccdd;seed_high:int=0x12345678
    real:int=0;phase:int=0;salt:int=1
def fixture(c):
    home=STACK+c.phase;m={home+i:(i*17+c.salt*13+165)&255 for i in range(-768,512)}
    m.update({TABLE+i:0 for i in range(1024)});m.update({MARK+i:0 for i in range(12)});m.update({CONTEXT+i:0 for i in range(8)})
    for i,v in enumerate(SINE_BITS):put(m,LUT+4*i,v)
    put(m,TABLE+(c.selector&255)*4,CB if c.mode else 0);put(m,SEED,c.seed_high);put(m,SEED+4,c.seed_low)
    put(m,CONTEXT,0x13579bdf);put(m,CONTEXT+4,0x2468ace0);return m
def public(m,c):
    home=STACK+c.phase;return{a:v for a,v in m.items()if not home-216<=a<home+16}
def snapshot(m,c):
    return(tuple(read(m,TABLE+4*i)for i in range(28)),read(m,SEED),read(m,SEED+4),tuple(read(m,MARK+4*i)for i in range(3)),read(m,CONTEXT),read(m,CONTEXT+4))
def step_seed(m):
    seed=(read(m,SEED)<<32)|read(m,SEED+4)
    mixed=(((seed<<63)&MASK64)>>31)|(((seed<<31)&MASK64)>>32);mixed^=((seed<<44)&MASK64)>>32
    seed=(((mixed>>20)&4095)^mixed)&MASK64;put(m,SEED,seed>>32);put(m,SEED+4,U(seed));return U(seed)
def effect(m,c,t,ordinal):
    field=0 if t==SINE else 4 if t==RNG else 8;put(m,MARK+field,read(m,MARK+field)+1)
    if ordinal==0:
        if c.mutation&1 and t==SINE:put(m,TABLE+(c.selector&255)*4,ALT)
        if c.mutation&2 and t==RNG:put(m,TABLE+(c.selector&255)*4,0)
        if c.mutation&4 and t in(CB,ALT):put(m,TABLE+(c.selector&255)*4,0)
        if c.mutation&8 and t in(CB,ALT):put(m,TABLE+(c.selector&255)*4,ALT)
    if t in(CB,ALT):
        if c.mutation&16:put(m,CONTEXT,read(m,CONTEXT)^U(c.context+ordinal+1));put(m,CONTEXT+4,U(ordinal*0x10203+c.channel))
        if c.mutation&32:put(m,TABLE+((c.selector+1)&255)*4,ALT)
        if c.mutation&64:put(m,SEED,read(m,SEED)^0x12345678);put(m,SEED+4,read(m,SEED+4)^U(ordinal+0x89abcdef))
def random_value(c,ordinal):return U(c.random+ordinal*0x9e3779b9)
def reference(initial,c):
    m=dict(initial);calls=[];obs=[];sin_count=rand_count=cb_count=0
    def call(t,args):
        nonlocal sin_count,rand_count,cb_count
        calls.append((t,tuple(map(U,args))));obs.append(snapshot(m,c))
        if t==SINE:
            value=sine(args[0]);effect(m,c,t,sin_count);sin_count+=1;return value
        if t==RNG:
            value=step_seed(m)if c.real else random_value(c,rand_count);effect(m,c,t,rand_count);rand_count+=1;return value
        value=int(cb_count!=c.fail);effect(m,c,t,cb_count);cb_count+=1;return value
    initial_quarter=call(SINE,((half(c.start)-64)&255,));initial_sample=call(SINE,(c.start&255,))
    low,high=half(c.low),half(c.high);minimum=min(low,high);span=half(abs(high-low)+1);count=half(c.count)
    if count<=0:return m,calls,obs,False
    bx=fp('mul',c.radius,initial_quarter);bz=fp('mul',c.radius,initial_sample)
    for index in range(count):
        value=call(RNG,())
        if span==0:return m,calls,obs,True
        angle=(value%U(span)+minimum)&255;quarter=call(SINE,((angle-64)&255,));sample=call(SINE,(angle,))
        px=fp('add',fp('mul',bx,sample),c.x);pz=fp('add',fp('mul',bz,sample),c.z);target=read(m,TABLE+(c.selector&255)*4)
        if target:
            py=fp('sub',c.y,fp('mul',c.radius,quarter))
            args=(3,index,px,py,pz,c.x,c.y,c.z,angle,U(half(c.start)),c.radius,c.style,c.extra,c.context,c.channel&255)
            if not call(target,args):break
    return m,calls,obs,False
class SpanBreak(Exception):pass
class ProviderCode(TrackedCode):
    def __getitem__(self,pc):
        if pc in self.owner.provider_returns:
            for r in(1,2,3,*range(4,16),24,25):self.owner.r[r]=U(self.owner.r[r])
        return super().__getitem__(pc)
class Machine(FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,extra=None):
        self.c=c;self.counts={SINE:0,RNG:0,CB:0};self.provider_returns=set();self.observations=[]
        connected=dict(extra or{})
        if c.real:
            for fn,addr,n in(('func_151423D8',SINE,27),('func_150ADA20',RNG,18)):
                connected.update(zip(range(addr,addr+4*n,4),struct.unpack('>'+str(n)+'I',(O/'interfaces-v3'/(fn+'.bin')).read_bytes())))
        args=(0,0,c.z,c.radius,c.start,c.low,c.high,c.count,c.selector,c.style,c.extra,c.context,c.channel)
        super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,s=SYMBOLS,arguments=args,connected=connected)
        self.f[12]=c.x;self.f[14]=c.y;self.initial=dict(self.memory);self.before=self.r[:];self.before_f=self.f[:];self.observations=[];self.code=ProviderCode(self.code,self)
    def execute(self,w):
        op,rs,rt,rd,sa,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==0 and fn==13:self.dispatched_word=w;raise SpanBreak
        if op==0 and fn==27 and U(self.r[rt])==0:
            # Common parameterized zero-divisor state; the real software
            # break prefix is checked, not hardware DIVU-by-zero acceptance.
            self.lo,self.hi=0xffffffff,U(self.r[rs]);return
        if self.c.real and RNG<=self.current_pc<RNG+72:
            prior=self.own_instruction;self.own_instruction=True;self.dispatched_word=w
            try:
                imm=((w&65535)^32768)-32768
                if op==55:self.r[rt]=self.get(U(self.r[rs]+imm),8)
                elif op==63:self.put(U(self.r[rs]+imm),self.r[rt],8)
                elif op==0 and fn in(56,58,60,62,63):
                    value=self.r[rt]&MASK64;shift=sa+(32 if fn in(60,62,63)else 0)
                    self.r[rd]=((value<<shift)if fn in(56,60)else((value^(1<<63))-(1<<63))>>shift if fn==63 else value>>shift)&MASK64
                elif op==0 and fn in(37,38):self.r[rd]=(self.r[rs]|self.r[rt])if fn==37 else(self.r[rs]^self.r[rt])
                elif op==15:self.r[rt]=(w&65535)<<16
                elif op==12:self.r[rt]=self.r[rs]&(w&65535)
                else:raise AssertionError(('Unsupported literal RNG instruction',hex(w)))
                self.r[0]=0;return
            finally:self.own_instruction=prior
        if op==17 and rs==16 and fn in(6,7):self.f[sa]=self.f[rd]^(0x80000000 if fn==7 else 0);self.r[0]=0;return
        return super().execute(w)
    def record_call(self,t):
        assert t in(SINE,RNG,CB,ALT),hex(t)
        args=tuple(map(U,self.arguments(1 if t==SINE else 0 if t==RNG else 15)));self.calls.append((t,args));self.events.append(('CALL',t,args));self.observations.append(snapshot(self.memory,self.c))
        if self.c.real and t in(SINE,RNG):
            self.provider_returns.add(self.r[31]);key=t;effect(self.memory,self.c,t,self.counts[key]);self.counts[key]+=1
    def hook(self,t):
        key=t if t in(SINE,RNG)else CB;ordinal=self.counts[key];self.counts[key]+=1
        value=sine(self.calls[-1][1][0])if t==SINE else random_value(self.c,ordinal)if t==RNG else int(ordinal!=self.c.fail)
        effect(self.memory,self.c,t,ordinal)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo,self.condition=0xa5000010,0xa5000011,True
        if t==SINE:self.f[0]=value
        else:self.r[2]=value
    def verify(self,wanted,trapped):
        m,calls,obs,trap=wanted;assert trapped==trap,(self.c,'trap');assert public(self.memory,self.c)==public(m,self.c),('public',self.c)
        assert self.calls==calls,('calls',self.c,self.calls[:8],calls[:8]);assert self.observations==obs,('snapshots',self.c)
        if not trapped:assert self.r[16:24]==self.before[16:24]and self.r[26:]==self.before[26:]and self.f[20:]==self.before_f[20:]
        return self
def corpus():
    for i,(count,mode,fail,mutation)in enumerate(itertools.product((-32768,-1,0,1,2,5),(0,1),(0,1,100),(0,1,2,4,8,16,31))):
        yield Case(count=count,mode=mode,fail=fail,mutation=mutation,start=i*73,selector=(8,9,27)[i%3],real=i%2,phase=8*(i%2),salt=i)
    for i,(low,high,random,start)in enumerate(itertools.product((0,1,255,32767,32768,65535),(0,1,255,32767,32768,65535),(0,1,0x7fffffff,0x80000000,0xffffffff),(319,-32768,0x10001))):
        yield Case(low=low,high=high,random=random,start=start,count=2,selector=8+i%2,real=i%2,phase=8*(i%2),salt=i+1000)
    for start in range(512):yield Case(start=start,channel=start&255,selector=8+start%2,count=2,mutation=16,real=start%2,salt=start+2000)
    for value in range(256):yield Case(selector=0xffff0000|value,channel=0xffff0000|value,start=319,count=1,real=value%2,salt=value+3000)
    for seed in(0,1,0x8000000000000000,0xffffffff,0xffffffffffffffff,0x12345678aabbccdd):
        for mutation in(0,64):yield Case(real=1,seed_low=U(seed),seed_high=seed>>32,count=3,mutation=mutation,selector=9)
    for value in(0,0x80000000,1,0x80000001,0x7f7fffff,0xff7fffff,0x7f800000,0xff800000,0x7fc12345):
        yield Case(x=value,y=value,z=value,radius=value,count=2,real=1,salt=4000)
def streams():
    original=tuple(struct.unpack('>135I',(O/'original-target.bin').read_bytes()));raw=tuple(bound_blob(*payload(O/'selected-v15-owner.o',FN),SYMBOLS));normal=tuple(bound_blob(*payload(O/'selected-v15-generated.o',FN),SYMBOLS));assert normal==original;return original,raw,normal
def state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.observations,m.trace)
def main():
    assert not(O/'guest-v18.json').exists()and json.loads((O/'abi-v16.json').read_bytes())['passed'];programs=streams();seen=set();sines=set();rngs=set();count=actual=traps=0
    for c in corpus():
        models=[]
        for ws in programs:
            m=Machine(ws,c);wanted=reference(m.initial,c);trapped=False
            try:m.run()
            except SpanBreak:trapped=True
            m.verify(wanted,trapped);models.append(m)
        assert state(models[0])==state(models[2]);count+=1;actual+=c.real;traps+=int(trapped)
        seen|={p for p in models[0].visits if ENTRY<=p<ENTRY+540};sines|={p for p in models[0].visits if SINE<=p<SINE+108};rngs|={p for p in models[0].visits if RNG<=p<RNG+72}
        if count%300==0:print(json.dumps(dict(cases=count)),flush=True)
    assert len(seen)==135 and len(sines)==27 and len(rngs)==18,(len(seen),len(sines),len(rngs))
    q=dict(passed=True,cases=count,executions=count*3,actual_provider_cases=actual,actual_provider_executions=actual*3,zero_span_break_cases=traps,
           all135_body_words_reached=True,all27_sine_words_and18_handwritten_64bit_RNG_words_reached=True,
           original_normalized_complete_states_equal=True,raw_public_calls_snapshots_and_saved_state_equal=True,
           signed_start_words_including256_to319_and_negative_values_preserved=True,all_low_selector_and_channel_bytes=True,
           signed16_endpoints_counts_and_wrapped_unsigned_DIVU_divisors=True,actual_seed_64bit_state_and_quarter_wave_table_checked=True,
           adverse_table_context_and_seed_mutations_and_volatile_clobbers=True,unpassed_incoming_homes_held_stable=True,
           zero_span_software_break_prefix_only_not_hardware_zero_divisor_HILO_acceptance=True,
           nonfinite_payload_extensions_guest_only=True,uniform_callback_C_type_and_hardware_FCSR_not_claimed=True,source_installed=False,matching_credit=0)
    (O/'guest-v18.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
