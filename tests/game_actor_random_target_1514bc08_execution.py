"""Independent three-clock contract, live random callbacks and IEEE bit fixtures."""
from dataclasses import dataclass,replace
import itertools,json,struct
from tools.experiments import game_actor_random_target_1514bc08_match as p
from tools.tests.game_actor_random_target_1514bc08_programs import streams,SWAPS
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests import game_actor_corner_quad_1506e2cc_fp32 as fp
ENTRY=p.ENTRY;RNG,FRNG=0x150ada20,0x150ada68;ACTOR,STATE,MARK=0x30000,0x50000,0x70000;DELTA=0x800be9a4;COEFS=(0x800a5888,0x800a588c,0x800a5890);SEED,SCALE=0x800885b0,0x8009f740
U=lambda n:n&0xffffffff
bits=fp.bits
FINITE=tuple(bits(v)for v in(0.,-0.,.125,.375,.75,1.,-.25,1.25))
EXCEPTIONAL=(0x7f800000,0xff800000,0x7fc12345,0xffc23456,0x7f812345,0x7f7fffff,1,0x80000001)
DEFAULTS=None
@dataclass(frozen=True)
class Case:
    actor:int=ACTOR;state:int=STATE;mask:int=7;choice:int=1;effects:int=0;rm:int=0;phase:int=0;seed:int=0;delta:int=0x3f000000;timers:tuple=();floats:tuple=FINITE;callback_flags:int=0x1004;fcsr:int=0;exceptional:int=-1;provider_flags:bool=False;current_value:int=0x40c00000;target_value:int=0x41100000
def prepare():
    global DEFAULTS
    rom=p.R/'conker/conker.us.bin';assert p.sha(rom)==json.loads((p.B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin'];data=rom.read_bytes();elf=(p.B/'conker/build/conker.us.elf').read_bytes()
    DEFAULTS=tuple(struct.unpack_from('>I',elf,elf_slot_offset(elf,a,4))[0]for a in COEFS)
    for name,at,n,offset in(('rng-int',RNG,18,0xdaed0),('rng-float',FRNG,25,0xdaf18),('caller-first',0x1514be00,8,0x1792b0),('caller-second',0x1514bf7c,8,0x17942c)):
        blob=data[offset:offset+4*n];assert elf[elf_slot_offset(elf,at,4*n):elf_slot_offset(elf,at,4*n)+4*n]==blob;dst=p.O/('original-'+name+'.bin')
        if dst.exists():assert dst.read_bytes()==blob
        else:dst.write_bytes(blob)
    where=p.O/'fp-reference';where.mkdir(exist_ok=True);fp.O=where;fp.target_packet.TOOLROOT=p.TOOLROOT;fp.prepare()
    (p.O/'constant-words.json').write_text(json.dumps(dict(smoothing=DEFAULTS,rng_scale=struct.unpack_from('>I',elf,elf_slot_offset(elf,SCALE,4))[0]),indent=2)+'\n')
def fixture(c):
    assert DEFAULTS is not None;h=STACK+c.phase;m={h+i:(i*17+c.seed*13+165)&255 for i in range(-2048,768)}
    for base,n in((ACTOR-32,0x1c0),(STATE-32,0xc0),(MARK,8),(DELTA,4),(SEED,8),(SCALE,4),*[(a,4)for a in COEFS]):m.update({base+i:(i*29+c.seed*11+90)&255 for i in range(n)})
    for j,v in enumerate((2.,-3.,4.,5.,7.,8.,-6.,0.,0.,10.,3.,9.,0.,6.)):put(m,c.state+4*j,bits(v))
    put(m,c.state+0x34,c.current_value);put(m,c.state+0x2c,c.target_value)
    for i,v in enumerate(c.timers or tuple(bits(-1. if c.mask>>j&1 else 3.)for j in range(3))):put(m,c.state+(0x1c,0x20,0x30)[i],v)
    put(m,c.actor+0x24,17);put(m,c.actor+0x2c,bits(1.25));put(m,c.actor+0x30,bits(-2.5));put(m,DELTA,c.delta)
    for a,v in zip(COEFS,DEFAULTS):put(m,a,v)
    put(m,SEED,0x123456789abcdef0,8);put(m,SCALE,0x37800080)
    if c.exceptional>=0:
        value=EXCEPTIONAL[c.exceptional%len(EXCEPTIONAL)];put(m,c.state+(0x1c,0x10,8,0x34,0x30,0x28)[c.exceptional%6],value)
    return m
def public(m,c):
    h=STACK+c.phase;return{a:v for a,v in m.items()if not h-2048<=a<h+768}
def effect(m,c,t,ordinal,home=None):
    put(m,MARK,ordinal);put(m,MARK+4,t)
    if c.effects&1:
        # Both range and lower bound change at the random draw itself.
        for j,off in enumerate((0,4,8,0xc,0x18,0x24,0x28,0x10,0x14,0x2c,0x34)):put(m,c.state+off,bits((j-4)*.75+ordinal*.125))
        put(m,c.actor+0x2c,bits(1.5+ordinal));put(m,c.actor+0x30,bits(-2.25-ordinal))
    if c.effects&2:
        put(m,DELTA,bits((0.,.25,-.5,1.25)[ordinal%4]))
        for i,a in enumerate(COEFS):put(m,a,bits((i+ordinal%3+1)*.125))
    if c.effects&4:
        h=STACK+c.phase if home is None else home
        for i in range(2):put(m,h+4*i,0xdead0000+i)
def provider_fcsr(c,ordinal,old):
    if c.effects&8:return(old&~0x3f003)|c.callback_flags|(ordinal&3)
    return old
def reference(initial,c,home=None,connected=False,rng_seed=None):
    m=dict(initial);calls=[];ops=[];fcsr=c.fcsr|c.rm;count={RNG:0,FRNG:0};ordinal=0;seed=read(m,SEED,8)if rng_seed is None else rng_seed
    def operation(a,b,fn):
        nonlocal fcsr
        value,flags=fp.operation(a,b,fn,fcsr&3);ops.append((fn,a,b,fcsr,value,flags));fcsr=fp.update_fcsr(fcsr,flags,condition=bool(value)if fn==60 else None);return value
    def draw(t):
        nonlocal ordinal,fcsr,seed
        ordinal+=1;count[t]+=1;calls.append((t,()))
        if connected:
            mixed=((seed&1)<<32)|((seed>>1)&0xffffffff);mixed^=(seed&0xfffff)<<12;seed=mixed^((mixed>>20)&0xfff);put(m,SEED,seed,8)
            if t==RNG:return U(seed)
            return operation(operation(seed&65535,0,32),read(m,SCALE),2)
        effect(m,c,t,ordinal,home);fcsr=provider_fcsr(c,ordinal,fcsr)
        return c.floats[(count[t]-1)%len(c.floats)]if t==FRNG else U(c.choice)
    def tick(off):
        put(m,c.state+off,operation(read(m,c.state+off),read(m,DELTA),1));return bool(operation(read(m,c.state+off),0,60))
    def range_target(dst,span,base):
        sample=draw(FRNG);product=operation(sample,read(m,c.state+span),2);put(m,c.state+dst,operation(product,read(m,c.state+base),0))
    def smooth(dst,src,coefficient):
        current=read(m,dst);difference=operation(read(m,src),current,1);product=operation(difference,read(m,coefficient),2);put(m,dst,operation(current,product,0))
    if tick(0x1c):put(m,c.state+0x1c,operation(draw(FRNG),bits(4.),2));range_target(0x10,8,0)
    smooth(c.actor+0x2c,c.state+0x10,COEFS[0])
    if tick(0x20):
        put(m,c.state+0x20,operation(draw(FRNG),bits(9.),2));choice=draw(RNG)&1;range_target(0x14,0xc if choice else 0x18,4)
    smooth(c.actor+0x30,c.state+0x14,COEFS[1])
    if tick(0x30):put(m,c.state+0x30,operation(draw(FRNG),bits(7.),2));range_target(0x2c,0x28,0x24)
    smooth(c.state+0x34,c.state+0x2c,COEFS[2]);put(m,c.actor+0x24,operation(read(m,c.state+0x34),0,13))
    return dict(public=public(m,c),calls=calls,fp_events=ops,fcsr=fcsr,result=1,seed=seed)
class Oracle(FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,arguments=None,connected=None):
        super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,arguments=(c.actor,c.state)if arguments is None else arguments,connected=connected)
        self.c=c;self.fcsr=c.fcsr|c.rm;self.condition=bool(self.fcsr&0x800000);self.fp_events=[];self.counts={RNG:0,FRNG:0};self.initial=dict(self.memory);self.initial_gpr=self.r[:];self.initial_fpr=self.f[:]
    def execute(self,w):
        op,rs,rt,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and(rs==16 and fn in(0,1,2,13,60)or rs==20 and fn==32):
            a,b=self.f[fs],self.f[rt]if fn in(0,1,2,60)else 0;value,flags=fp.operation(a,b,fn,self.fcsr&3)
            index=(self.current_pc-ENTRY)//4
            canonical=(b,a)if index in SWAPS and w==SWAPS[index][0]else(a,b)
            self.fp_events.append((fn,*canonical,self.fcsr,value,flags));self.fcsr=fp.update_fcsr(self.fcsr,flags,condition=bool(value)if fn==60 else None)
            if fn==60:self.condition=bool(value)
            else:self.f[fd]=value
        else:super().execute(w)
    def record_call(self,t):
        assert t in(RNG,FRNG),hex(t);self.calls.append((t,()));self.events.append(('CALL',t,()));self.counts[t]+=1
    def hook(self,t):
        c=self.c;ordinal=sum(self.counts.values());effect(self.memory,c,t,ordinal,self.target_home);self.fcsr=provider_fcsr(c,ordinal,self.fcsr);self.condition=bool(self.fcsr&0x800000)
        value=c.floats[(self.counts[t]-1)%len(c.floats)]if t==FRNG else U(c.choice)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(value)
        if t==FRNG:self.f[0]=value
def observable(m):return(public(m.memory,m.c),m.calls,m.fp_events,m.fcsr,m.r[2])
def wanted(q):return(q['public'],q['calls'],q['fp_events'],q['fcsr'],q['result'])
def check(words,c):
    m=Oracle(words,c).run();want=reference(m.initial,c);assert observable(m)==wanted(want),(c,'contract',m.calls,want['calls'])
    assert all(m.r[i]==m.initial_gpr[i]for i in(*range(16,24),26,27,28,29,30,31))and m.f[20:]==m.initial_fpr[20:]
    return m
def cases():
    for n,(mask,choice,effects,rm,phase)in enumerate(itertools.product(range(8),(0,1,0xfffffffe,0xffffffff),(0,1,2,3,7,15),range(4),(0,8))):yield Case(mask=mask,choice=choice,effects=effects,rm=rm,phase=phase,seed=n%8,state=STATE if n&1 else ACTOR+0x110,floats=FINITE[n%8:]+FINITE[:n%8])
    for value,delta,rm in itertools.product((bits(-0.),bits(0.),bits(.5),bits(-.5),bits(3.)),(bits(0.),bits(.5),bits(-.5)),range(4)):yield Case(timers=(value,)*3,delta=delta,rm=rm)
    for state,effects,rm in itertools.product((ACTOR,ACTOR+0x2c,ACTOR-0x10,STATE),(0,3),range(4)):yield Case(state=state,effects=effects,rm=rm)
    for value,target,rm in itertools.product((bits(-6.75),bits(-.75),bits(.75)),(bits(-9.25),bits(9.25)),(0,3)):yield Case(mask=0,current_value=value,target_value=target,rm=rm)
def exceptional_cases():
    for i,rm,mask in itertools.product(range(8),range(4),(0,7)):
        yield Case(exceptional=i,rm=rm,mask=mask,floats=(EXCEPTIONAL[i],FINITE[i]),seed=i)
def main():
    prepare();ws=streams();count=0;seen=set()
    for c in cases():
        a,b,z=[check(w,c)for w in ws];assert a.memory==b.memory==z.memory and a.r==b.r==z.r and a.f==b.f==z.f and a.trace==b.trace==z.trace and a.fp_events==b.fp_events==z.fp_events
        seen|={v for v in a.visits if ENTRY<=v<ENTRY+504};count+=1
    exceptional=0
    for c in exceptional_cases():
        a,z=[check(w,c)for w in(ws[0],ws[2])];assert a.memory==z.memory and a.r==z.r and a.f==z.f and a.trace==z.trace;exceptional+=1
    assert len(seen)==126
    row=dict(cases=count,executions=3*count,exceptional_cases=exceptional,exceptional_original_normalized_executions=2*exceptional,all126_leaf_words_reached=True,three_float_timers_signed_zero_and_exact_zero_thresholds=True,all_four_rounding_modes=True,live_random_lower_bounds_ranges_actor_fields_delta_and_coefficients=True,two_argument_words_and_unpassed_homes_havoc=True,only_four_commutative_multiply_inputs_canonicalized_in_raw_FP_event_records=True,raw_finite_full_memory_registers_traces_calls_and_FP_state_equal=True,exceptional_NaN_infinity_invalid_conversion_model_original_normalized_only=True,raw_NaN_payload_choice_not_claimed=True,callbacks_opaque_in_this_suite=True,hardware_FP_traps_timing_or_gameplay_not_claimed=True,source_installed=False,matching_credit=0)
    (p.O/'execution-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
