"""Independent emitter reference, adverse typed callbacks and literal64-bit RNGs."""
from tools.experiments.game_angular_request_emitter_15150178_match import *
from dataclasses import dataclass,replace
import itertools,math
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_actor_burst_consumer_match import TrackedCode
ENTRY=0x15150178;GATE=0x1514f6e8;RNG=0x150ada20;REAL=0x150ada68;VECTOR=0x15143794;EVENT=0x151d9014
BASIS=0x30000;INPUT=0x90000;MARK=0x50000;OUT=0x60000;SEED=0x800885b0;FACTOR=0x8009f740;CACHED=0x800a5ff4
U=lambda v:v&0xffffffff;MASK64=(1<<64)-1;half=lambda v:((v&65535)^32768)-32768
PATTERNS=(0,0x80000000,0x3e800000,0x3f000000,0x3f400000,0x3f800000,0x3fa00000,0xbf000000)
PROGRAMS={n:struct.unpack('>'+str(q['words'])+'I',(O/'providers-v6'/(n+'.bin')).read_bytes())for n,q in json.loads((O/'providers-v6.json').read_bytes())['captures'].items()}
FACTOR_BITS=int.from_bytes((O/'providers-v6/float-unit-scale.bin').read_bytes(),'big')
def fp(op,a,b):
    x,y=floating(a),floating(b);v=x*y if op=='mul'else x+y
    try:return bits(v)
    except OverflowError:return(0x80000000 if v<0 else 0)|0x7f800000
def data(m,p,n):return bytes(m[p+i]for i in range(n))
class SpanBreak(Exception):pass
class LoopPrefix(Exception):pass
@dataclass(frozen=True)
class Case:
    gate:int=1;count_base:int=1;count_range:int=2;duration_base:int=-30;duration_range:int=3;alpha_base:int=250;alpha_range:int=15
    channel:int=0xa5c300fe;context:int=0x81234567;extra:int=0xd456789a;mutation:int=0;alias:int=0;real:int=0;seed:int=0;phase:int=0;home_mutation:int=0;limit:int=0;nonfinite:int=0
    first_base:int=-128;first_range:int=255;second_base:int=-64;second_range:int=128
def pointers(c):return(INPUT if c.alias==1 else BASIS,STACK+c.phase+64 if c.alias==2 else INPUT)
def fixture(c):
    home=STACK+c.phase;m={home+i:(i*17+c.seed*13+165)&255 for i in range(-2048,256)}
    for base,n in((BASIS,8),(INPUT,64),(MARK,24),(OUT,64)):m.update({base+i:(i*29+c.seed*11+90)&255 for i in range(n)})
    basis,settings=pointers(c)
    for off,value in ((0,c.first_base),(2,c.first_range),(4,c.second_base),(6,c.second_range)):put(m,basis+off,value,2)
    for i in range(64):m[settings+i]=(i*31+c.seed*7+83)&255
    for off,v in((0,1.25),(4,-2.5),(8,3.75),(16,0.75),(20,1.5),(28,-1.25),(32,2.0),(40,0.25),(44,-0.5),(52,0.5),(60,0.75)):put(m,settings+off,bits(v))
    for off,v in((12,c.count_base),(14,c.count_range),(24,c.duration_base),(26,c.duration_range)):put(m,settings+off,v,2)
    m[settings+36]=c.alpha_base&255;m[settings+37]=c.alpha_range&255;m[settings+49]=c.seed&255;m[settings+56]=(c.seed*17)&255
    if c.nonfinite:put(m,settings+20,(0x7f800000,0xff800000,0x7fc01234)[(c.nonfinite-1)%3])
    put(m,SEED,0x12345678^U(c.seed*0x10203));put(m,SEED+4,0xaabbccdd^U(c.seed*0x76543));put(m,FACTOR,FACTOR_BITS);put(m,CACHED,0x3fb33333)
    for i in range(6):put(m,MARK+4*i,0)
    return m
def public(m,c):
    home=STACK+c.phase;return{a:v for a,v in m.items()if not home-2048<=a<home}
def effect(m,c,t,ordinal):
    stage={GATE:0,RNG:1,REAL:2,VECTOR:3,EVENT:4}[t];put(m,MARK+4*stage,read(m,MARK+4*stage)+1)
    basis,settings=pointers(c)
    if c.mutation&(1<<stage):
        for off in(0,4,8,16,20,28,32,40,44,52,60):put(m,settings+off,bits((((off//4+ordinal+stage)%13)-6)*0.25))
        put(m,settings+24,-32768+ordinal*17,2);put(m,settings+26,3+ordinal%4,2);m[settings+36]=(255-ordinal*7)&255;m[settings+37]=(ordinal*53)&255;m[settings+49]^=0x55;m[settings+56]^=0xa5
        put(m,CACHED,bits(1.0+stage*0.25+ordinal*0.125))
        if c.alias!=1:
            for off,value in ((0,-32768+ordinal*31),(2,ordinal%16),(4,32767-ordinal*17),(6,ordinal%9)):put(m,basis+off,value,2)
        if c.alias==1:put(m,settings+12,2,2);put(m,settings+14,0,2)
        elif stage==1 and ordinal==0:put(m,settings+12,2,2);put(m,settings+14,1,2)
    if c.mutation&32 and t in(RNG,EVENT):put(m,SEED,read(m,SEED)^0x12345678);put(m,SEED+4,read(m,SEED+4)^U(0x9e3779b9+ordinal))
    if c.home_mutation and t in(GATE,RNG):
        put(m,STACK+c.phase+12,0xdeadbeef);put(m,STACK+c.phase+16,0x76543210)
def step_seed(m):
    value=(read(m,SEED)<<32)|read(m,SEED+4);mixed=(((value<<63)&MASK64)>>31)|(((value<<31)&MASK64)>>32);mixed^=((value<<44)&MASK64)>>32
    value=(((mixed>>20)&4095)^mixed)&MASK64;put(m,SEED,value>>32);put(m,SEED+4,U(value));return U(value)
def int_value(c,ordinal):return(0,1,2,5,0xffffffff,0x80000000)[(c.seed+ordinal)%6]
def real_value(c,ordinal):return PATTERNS[(c.seed+ordinal)%len(PATTERNS)]
def write_vector(m,c,first,second,scale,pointer):
    components=(fp('mul',bits(float(half(first))),bits(.015625)),
                fp('mul',bits(float(half(second))),bits(.03125)),
                fp('mul',bits(float(half(first)+half(second))),bits(.0078125)))
    for i,value in enumerate(components):put(m,pointer+4*i,fp('add',scale,value))
def canonical_calls(calls):
    out=[]
    for t,args in calls:
        a=list(args)
        if t==VECTOR:a[3]=0x51564354
        elif t==EVENT:a[1]=0x51564354
        out.append((t,tuple(a)))
    return out
def reference(initial,c,vector):
    m=dict(initial);home=STACK+c.phase;basis,settings=pointers(c);put(m,home+12,U(c.channel));calls=[];observations=[];payloads=[];counts={t:0 for t in(GATE,RNG,REAL,VECTOR,EVENT)}
    def call(t,args):
        ordinal=counts[t]
        if t==EVENT and c.limit and ordinal>=c.limit:raise LoopPrefix
        calls.append((t,tuple(map(U,args))));observations.append((data(m,basis,8),data(m,settings,64),read(m,SEED),read(m,SEED+4),read(m,CACHED)))
        if t==EVENT:payloads.append((data(m,settings,64),data(m,args[1],12)))
        effect(m,c,t,ordinal);counts[t]+=1
        if t==RNG:return step_seed(m)if c.real else int_value(c,ordinal)
        if t==REAL:return fp('mul',bits(float(step_seed(m)&65535)),read(m,FACTOR))if c.real else real_value(c,ordinal)
        if t==VECTOR:write_vector(m,c,*args);return args[3]
        assert t==EVENT
        put(m,OUT+4*(ordinal%16),U(c.context+ordinal));return U(c.extra+ordinal)
    reason='returned'
    try:
        first=call(RNG,());span=U(half(read(m,settings+14,2))+1)
        if not span:raise SpanBreak
        remaining=U(first%span+half(read(m,settings+12,2)));extra=read(m,home+16)
        if remaining:
            cached=read(m,CACHED)
            while remaining:
                first=call(RNG,());second=call(RNG,());sample=call(REAL,())
                spanA=U(half(read(m,basis+2,2))+1);spanB=U(half(read(m,basis+6,2))+1)
                if not spanA or not spanB:raise SpanBreak
                first=U(half(first%spanA+half(read(m,basis,2))))
                second=U(half(second%spanB+half(read(m,basis+4,2))))
                scale=fp('add',fp('mul',sample,read(m,settings+20)),read(m,settings+16))
                call(VECTOR,(first,second,scale,vector))
                first=call(REAL,());duration=call(RNG,());alpha=call(RNG,());second=call(REAL,());chance1=call(REAL,());chance2=call(REAL,())
                span=U(half(read(m,settings+26,2))+1)
                if not span:raise SpanBreak
                duration=U(duration%span+half(read(m,settings+24,2)))
                alpha=U(alpha%(m[settings+37]+1)+m[settings+36])
                args=(settings,vector,m[settings+49],fp('add',fp('mul',first,read(m,settings+32)),read(m,settings+28)),duration,alpha,
                      fp('add',fp('mul',second,read(m,settings+44)),read(m,settings+40)),int(floating(chance1)<floating(read(m,settings+52))),
                      cached,cached,1,U(c.context),m[settings+56],int(floating(chance2)<floating(read(m,settings+60))),c.channel&255,U(extra))
                call(EVENT,args);remaining=U(remaining-1)
    except SpanBreak:reason='software-break'
    except LoopPrefix:reason='bounded-loop-prefix'
    return m,calls,observations,payloads,reason
class ProviderCode(TrackedCode):
    def __getitem__(self,pc):
        if pc in self.owner.provider_returns:
            self.owner.provider_returns.remove(pc)
            for r in(1,2,3,*range(4,16),24,25):self.owner.r[r]=U(self.owner.r[r])
        return super().__getitem__(pc)
class Machine(FactoryOracle):
    def __init__(self,words,c):
        self.c=c;self.counts={t:0 for t in(GATE,RNG,REAL,VECTOR,EVENT)};self.observations=[];self.payloads=[];self.provider_returns=set();connected={}
        if c.real:
            for n,addr in(('func_150ADA20',RNG),('func_150ADA68',REAL)):connected.update(zip(range(addr,addr+4*len(PROGRAMS[n]),4),PROGRAMS[n]))
        basis,settings=pointers(c);args=(basis,settings,c.context,c.channel,c.extra)
        super().__init__(words,fixture(c),c,entry=ENTRY,s=SYMBOLS,arguments=args,connected=connected)
        frame=65536-(words[0]&65535);self.vector=STACK+c.phase-frame+(words[34]&65535);self.initial=dict(self.memory);self.before=self.r[:];self.before_f=self.f[:];self.code=ProviderCode(self.code,self)
    def execute(self,w):
        op,rs,rt,rd,sa,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==0 and fn==13:self.dispatched_word=w;raise SpanBreak
        if op==0 and fn==27 and U(self.r[rt])==0:self.lo,self.hi=0xffffffff,U(self.r[rs]);return
        if self.c.real and(RNG<=self.current_pc<RNG+72 or REAL<=self.current_pc<REAL+100):
            if op in(55,63,15,12)or op==0 and fn in(56,58,60,62,63,37,38):
                prior=self.own_instruction;self.own_instruction=True;self.dispatched_word=w
                try:
                    imm=((w&65535)^32768)-32768
                    if op==15:self.r[rt]=(w&65535)<<16
                    elif op==12:self.r[rt]=self.r[rs]&(w&65535)
                    elif op==55:self.r[rt]=self.get(U(self.r[rs]+imm),8)
                    elif op==63:self.put(U(self.r[rs]+imm),self.r[rt],8)
                    elif fn in(37,38):self.r[rd]=(self.r[rs]|self.r[rt])if fn==37 else(self.r[rs]^self.r[rt])
                    else:
                        value=self.r[rt]&MASK64;shift=sa+(32 if fn in(60,62,63)else 0);self.r[rd]=((value<<shift)if fn in(56,60)else((value^(1<<63))-(1<<63))>>shift if fn==63 else value>>shift)&MASK64
                    self.r[0]=0;return
                finally:self.own_instruction=prior
        return super().execute(w)
    def record_call(self,t):
        arity={GATE:1,RNG:0,REAL:0,VECTOR:4,EVENT:16};assert t in arity,hex(t);ordinal=self.counts[t]
        if t==EVENT and self.c.limit and ordinal>=self.c.limit:raise LoopPrefix
        a=tuple(map(U,self.arguments(arity[t])));basis,settings=pointers(self.c);self.calls.append((t,a));self.events.append(('CALL',t,a));self.observations.append((data(self.memory,basis,8),data(self.memory,settings,64),read(self.memory,SEED),read(self.memory,SEED+4),read(self.memory,CACHED)))
        if t==EVENT:self.payloads.append((data(self.memory,settings,64),data(self.memory,a[1],12)))
        if self.c.real and t in(RNG,REAL):effect(self.memory,self.c,t,ordinal);self.counts[t]+=1;self.provider_returns.add(self.r[31])
    def hook(self,t):
        c=self.c;ordinal=self.counts[t];self.counts[t]+=1;effect(self.memory,c,t,ordinal);a=self.calls[-1][1]
        value=c.gate if t==GATE else int_value(c,ordinal)if t==RNG else real_value(c,ordinal)if t==REAL else self.vector if t==VECTOR else U(c.extra+ordinal)
        if t==VECTOR:write_vector(self.memory,c,a[0],a[1],a[2],a[3])
        if t==EVENT:put(self.memory,OUT+4*(ordinal%16),U(c.context+ordinal))
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo,self.condition=0xa5000010,0xa5000011,True
        if t==REAL:self.f[0]=value
        else:self.r[2]=U(value)
    def run_checked(self):
        self.reason='returned'
        try:self.run()
        except SpanBreak:self.reason='software-break'
        except LoopPrefix:self.reason='bounded-loop-prefix'
        except AssertionError:
            print(repr((self.c,self.r[19],self.current_pc,self.r[31],self.calls[-8:])),flush=True);raise
        return self
    def verify(self):
        m,calls,obs,packets,reason=reference(self.initial,self.c,self.vector)
        assert self.reason==reason,('termination',self.c,self.reason,reason)
        assert public(self.memory,self.c)==public(m,self.c),('public',self.c,[(hex(k),self.memory.get(k),m.get(k))for k in sorted(set(self.memory)|set(m))if k in public(m,self.c)and self.memory.get(k)!=m.get(k)][:20],(read(self.memory,SEED),read(self.memory,SEED+4)),(read(m,SEED),read(m,SEED+4)),self.calls[:8])
        assert canonical_calls(self.calls)==canonical_calls(calls),('calls',self.c,self.calls[:5],calls[:5])
        assert self.observations==obs and self.payloads==packets,('records',self.c)
        if reason=='returned':assert self.r[16:24]==self.before[16:24]and self.r[26:]==self.before[26:]and self.f[20:]==self.before_f[20:]
        return self
def streams():
    original=struct.unpack('>162I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/'candidate-v22-owner.o',FN),SYMBOLS));normal=tuple(bound_blob(*payload(O/'selected-v8-generated.o',FN),SYMBOLS));assert original==normal;return original,raw,normal
def state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.observations,m.payloads,m.trace)
def corpus():
    for i,(base,mutation,real)in enumerate(itertools.product((0,1,3),(0,2,4,8,16,30,62),(0,1))):yield Case(count_base=base,mutation=mutation,real=real,seed=i,phase=8*(i%2))
    for channel in range(256):yield Case(channel=0xa5c30000|channel,seed=channel,mutation=2*(channel%16),real=channel%2,phase=8*(channel%2))
    for i,(base,span,alpha_base,alpha_range)in enumerate(itertools.product((-32768,-1,0,32767),(-32768,-1,0,32767),(0,255),(0,255))):yield Case(duration_base=base,duration_range=span,alpha_base=alpha_base,alpha_range=alpha_range,seed=i,real=i%2)
    for i,(base,span)in enumerate(itertools.product((-32768,-1,0,32767),(-32768,-1,0,32767))):
        yield Case(first_base=base,first_range=span,seed=i,real=i%2)
        yield Case(second_base=base,second_range=span,seed=i+1,real=(i+1)%2)
    for i,(alias,mutation,home)in enumerate(itertools.product((1,2),(0,30),(0,1))):yield Case(alias=alias,mutation=mutation,home_mutation=home,real=i%2,seed=i)
    for i,(base,span)in enumerate(itertools.product((-32768,-1,32767),(-32768,0,32767))):yield Case(count_base=base,count_range=span,limit=2,real=i%2,seed=i)
    for i in range(8):yield Case(count_range=-1,seed=i,real=i%2)
    for i in range(1,4):yield Case(nonfinite=i,seed=i,real=1,count_base=1)
def main():
    dest=O/'guest-v9.json';assert not dest.exists()and json.loads((O/'selection-v8.json').read_bytes())['passed']
    programs=streams();seen=set();rng_seen=set();real_seen=set();count=0;reasons={}
    for case in corpus():
        models=[Machine(words,case).run_checked().verify()for words in programs]
        assert state(models[0])==state(models[2])
        machine=models[0];seen|={p for p in machine.visits if ENTRY<=p<ENTRY+648}
        rng_seen|={p for p in machine.visits if RNG<=p<RNG+72};real_seen|={p for p in machine.visits if REAL<=p<REAL+100}
        reasons[machine.reason]=reasons.get(machine.reason,0)+1;count+=1
        if count%100==0:print(json.dumps(dict(cases=count)),flush=True)
    missing=sorted((p-ENTRY)//4 for p in range(ENTRY,ENTRY+648,4)if p not in seen)
    assert missing==[116],missing
    assert len(rng_seen)==18 and len(real_seen)==25
    report=dict(passed=True,cases=count,executions=count*3,reasons=reasons,root_words_visited=len(seen),
        retained_unreachable_alpha_divisor_break_word=116,actual18_word_integer_and25_word_float_RNG_words_visited=True,
        original_normalized_complete_states_equal=True,raw_public_records_and_calls_equal_under_proved12_byte_vector_bijection=True,
        all4_direction_and16_full_event_o32_argument_words_checked=True,all256_channel_bytes=True,
        live_direction_settings_cache_and_seed_mutations=True,unpassed_home_mutations_and_overlapping_views_guest_only=True,
        negative_or_huge_counts_are_bounded_prefixes_with_closed_u32_counter_induction_pending=True,
        vector_and_event_runtime_providers_bounded_explicitly=True,software_zero_divisor_prefix_not_hardware_DIVU0_or_FCSR=True,
        finite_arithmetic_and_default_RN_domain=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
