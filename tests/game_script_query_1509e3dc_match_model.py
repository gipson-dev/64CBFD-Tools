"""Independent script-query reference, full public wires and the original MIPS body."""
from tools.experiments.game_script_query_1509e3dc_match import *
from tools.tests.game_script_query_1509e3dc_match_normalization import raw_table
from tools.tests.game_script_query_1509e3dc_match_sdk import PROVIDERS
from dataclasses import dataclass,replace
from tools.tests.game_owner_float_payload_oracle import FactoryOracle,data
from tools.tests.game_paired_float_approach_1505a250_oracle import Oracle as FloatOracle,bits,floating,rounded
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
import itertools,math
from functools import lru_cache
ENTRY=0x1509e3dc;TABLE=0x8009f370;ARGS=SYMBOLS['D_800D2F60'];COUNT=SYMBOLS['D_800D3840'];ACTOR=0x50000;MARK=0x60000
SIGNED=SYMBOLS['D_800E0BD0'];FLAGS=SYMBOLS['D_8008FDBC'];BYTES=SYMBOLS['D_800E0BE0'];CHANNELS=SYMBOLS['D_800D2FD8']
ACTOR_BYTES=812
REGIONS=((ARGS,96),(COUNT,4),(ACTOR,ACTOR_BYTES),(MARK,32),(SIGNED,1),(FLAGS,2),(BYTES,8),(CHANNELS,24))
U=lambda v:v&0xffffffff
S=lambda v:((v&0xffffffff)^0x80000000)-0x80000000
HALF=lambda v:((v&65535)^32768)-32768
CALLS={0:'func_150CF040',2:'func_1508CA88',3:'func_1508C9CC',4:'func_1508C5B8',6:'func_15089F9C',7:'func_1508E6D0',9:'func_150881CC',10:'func_15088218',11:'func_15088270',12:'func_150882B0',13:'func_150882E4',14:'func_150887F8',17:'func_1508B194',18:'func_15083E90',19:'func_15083E90'}
ARITIES={SYMBOLS[n]:len(ts)for n,(_,ts)in PROVIDERS.items()}
@dataclass(frozen=True)
class Case:
    command:int=0
    pattern:int=0
    mutation:int=0
    outcome:int=1
    identity:int=255
    phase:int=0
    seed:int=0
    selector:int=0x12345abc

def cases():
    for command,p,m,out in itertools.product(range(22),range(8),range(2),range(2)):yield Case(command,p,m,out,(p*37+255)&255,8*(p&1),p%4)
    for command,identity,out in itertools.product((18,19),range(256),range(2)):yield Case(command,identity%8,identity&1,out,identity,8*(identity&1),identity%4)
    for command,value in itertools.product((5,16),range(256)):yield Case(command,value%8,value&1,1,value,0,value%4)
    for command,p in itertools.product((22,23,-1,0x7fffffff,0x80000000,0xffffffff),range(4)):yield Case(command,p,p&1,1,255,8*(p&1),p)

COORDS=((0.,-0.,1.75),(123.75,-456.5,8.125),(-32768.75,32767.875,65535.75),(65536.25,-65536.5,-65535.75),(-.999,.999,-.999),(2147483520.,-2147483648.,-2147483648.),(-127.75,254.5,-32769.5),(32.9999,63.0001,32768.5))
RETURNS=(0,1,0xffffffff,0x12345678,0x80000000,0x7fffffff,0xfedcba98,0x10203040)
FLOAT_RETURNS=(0.,-.75,-65535.5,32767.875,-32768.5,2147483520.,-2147483648.,17.99)
def argument_values(c):
    rows=((0,0,0,0),(3,4,0,0),(-7,24,0,0),(65536,-65536,0,0),(0x80000000,0,0,0),(0x7fffffff,-3,0x7ffffffe,1),(46340,1,0,0),(-32768,32767,0,0))
    v=list(rows[c.pattern%8])
    if c.command==16:v[0]=c.pattern%8
    elif c.command in(20,21):v[0]=c.pattern%6
    elif c.command in(18,19):v[0]=0xa5c35a00|c.identity
    return tuple(map(U,(c.selector,c.command,*v)))
def arguments(c):return(U(c.selector),U(c.command),ARGS)
def fixture(c):
    memory={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-512,512)}
    for j,(p,n)in enumerate(REGIONS):
        for q,k in REGIONS[:j]:assert p+n<=q or p>=q+k
        assert p+n<=STACK-512 or p>=STACK+512
        memory.update({p+i:(i*29+c.seed*11+90)&255 for i in range(n)})
    for i,v in enumerate(argument_values(c)):put(memory,ARGS+4*i,v)
    put(memory,COUNT,0x12340000+c.seed);memory[SIGNED]=c.identity;put(memory,FLAGS,(0,0x40,0x41,0xffbf,0xffff,0x8000,0x1234,0x8040)[c.pattern],2)
    for i in range(8):memory[BYTES+i]=(c.identity+i*37)&255
    for i in range(6):put(memory,CHANNELS+4*i,bits((-32768.,-12.5,-0.,.5,1.,32767.)[(i+c.pattern)%6]))
    for off,value in zip((20,28,24),COORDS[c.pattern]):put(memory,ACTOR+off,bits(value))
    return memory
def wire(memory):return b''.join(data(memory,p,n)for p,n in REGIONS)
def truncated(value):
    if not math.isfinite(value)or not -2147483648<=value<2147483648:return 0x80000000
    return U(math.trunc(value))
def effect(memory,c,target):
    put(memory,MARK,target);put(memory,MARK+4,c.identity)
    if c.mutation:
        put(memory,ARGS+12,read(memory,ARGS+12)^0x01020304);memory[SIGNED]^=128;put(memory,FLAGS,read(memory,FLAGS,2)^0x40,2)
        for off,value in zip((20,28,24),COORDS[(c.pattern+3)%8]):put(memory,ACTOR+off,bits(value))
        put(memory,CHANNELS,bits(-.5))
def provider_answer(c,name):
    if name=='func_15083E90':return ACTOR if c.outcome else 0
    if name=='func_150CF040':return bits(FLOAT_RETURNS[c.pattern])
    return RETURNS[c.pattern]
def reference(initial,c,argp=ARGS,return_memory=False):
    m=dict(initial);command=U(c.command);calls=[];before=[];after=[]
    if command in CALLS:
        name=CALLS[command];target=SYMBOLS[name];n=ARITIES[target]
        a=tuple(read(m,argp+8+4*i)for i in range(n))
        if name=='func_15083E90':a=(read(m,argp+8)&255,)
        calls.append((target,a));before.append(wire(m));effect(m,c,target);after.append(wire(m));answer=provider_answer(c,name)
        if name=='func_150CF040':answer=truncated(floating(answer))
        elif name=='func_15083E90':
            if not answer:answer=0
            elif command==18:answer=U((truncated(floating(read(m,ACTOR+20)))<<16)|(truncated(floating(read(m,ACTOR+28)))&65535))
            else:answer=U(HALF(truncated(floating(read(m,ACTOR+24)))))
    elif command==1:
        dx=U(read(m,argp+8)-read(m,argp+16));dz=U(read(m,argp+12)-read(m,argp+20));s=floating(bits(S(U(dx*dx+dz*dz))));answer=truncated(rounded(math.sqrt(s)if s>=0 else math.nan))
    elif command==5:answer=U((m[SIGNED]^128)-128)
    elif command==15:answer=read(m,FLAGS,2)&64
    elif command==16:answer=U((m[BYTES+S(read(m,argp+8))]^128)-128)
    elif command in(20,21):answer=truncated(rounded(floating(read(m,CHANNELS+4*S(read(m,argp+8))))*65536.))
    else:answer=0
    if return_memory:return m,calls,before,after,U(answer)
    return wire(m),calls,before,after,U(answer)

@lru_cache(None)
def program_table(raw):
    return tuple(ENTRY+4*i for i in raw_table(O/'candidate-v13-owner.o')[0])if raw else struct.unpack('>22I',(O/'original-table-v11.bin').read_bytes())

class Machine(FactoryOracle):
    def __init__(self,words,c,memory=None,raw=False,argp=ARGS,entry=ENTRY,connected=None,callargs=None):
        self.boundary_wires=[];self.after_wires=[];self.root_home=STACK+c.phase;self.argp=argp
        memory=dict(fixture(c)if memory is None else memory)
        values=program_table(raw)
        for i,v in enumerate(values):put(memory,TABLE+4*i,v)
        super().__init__(words,memory,c,entry=entry,s={},arguments=callargs or(U(c.selector),U(c.command),argp),connected=connected)
        self.before_r=self.r[:];self.before_f=self.f[:]
    def execute(self,w):
        op,fmt,ft,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and fmt==16 and fn==13:self.f[fd]=truncated(floating(self.f[fs]));self.r[0]=0
        elif op==17 and fmt==16 and fn in(0,1,2,3,4,5,6,7,50,60,62):FloatOracle.execute(self,w)
        else:super().execute(w)
    def record_call(self,target):
        assert target in ARITIES,hex(target);a=tuple(map(U,self.arguments(ARITIES[target])));self.calls.append((target,a));self.events.append(('CALL',target,a));self.boundary_wires.append(wire(self.memory))
    def hook(self,target):
        c=self.case;name=next(n for n in PROVIDERS if SYMBOLS[n]==target);effect(self.memory,c,target);answer=provider_answer(c,name)
        for i in range(4):put(self.memory,self.r[29]+4*i,0xb5000000+i)
        for r in (1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011
        if name=='func_150CF040':self.f[0]=answer
        else:self.r[2]=answer
        self.after_wires.append(wire(self.memory))

@lru_cache(None)
def original_words():return struct.unpack('>151I',(O/'original-target.bin').read_bytes())
@lru_cache(None)
def raw_words():return tuple(bound_blob(*payload(O/'candidate-v13-owner.o',FN),SYMBOLS))
@lru_cache(None)
def normal_words():return tuple(bound_blob(*payload(O/'selected-v22-generated.o',FN),SYMBOLS))
def preserved(m):return m.r[16:24]==m.before_r[16:24]and m.r[28:]==m.before_r[28:]and m.f[20:]==m.before_f[20:]
def public_state(m):return(wire(m.memory),m.calls,m.boundary_wires,m.after_wires,m.r[2])
def full_state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.boundary_wires,m.after_wires,m.trace,m.all_accesses)
def main():
    dest=O/'guest-v35.json';assert not dest.exists();assert json.loads((O/'objects-v22.json').read_bytes())['passed'];seen=set();rawseen=set();count=0
    for c in cases():
        initial=fixture(c);expected=reference(initial,c);pair=[Machine(w,c,memory=initial,raw=r)for w,r in ((original_words(),False),(raw_words(),True))]
        for m in pair:m.run();assert preserved(m);assert public_state(m)==expected,('reference',c,public_state(m)[-1],expected[-1])
        assert public_state(pair[0])==public_state(pair[1]);seen.update((p-ENTRY)//4 for p in pair[0].visits if ENTRY<=p<ENTRY+604);rawseen.update((p-ENTRY)//4 for p in pair[1].visits if ENTRY<=p<ENTRY+604);count+=1
    row=dict(passed=True,cases=count,executions=2*count,original_words=151,raw_words=151,frame=24,original_reached_words=len(seen),original_unreachable_words=sorted(set(range(151))-seen),raw_reached_words=len(rawseen),raw_unreachable_words=sorted(set(range(151))-rawseen),public_bytes=sum(n for _,n in REGIONS),argument_buffer_window_bytes=96,complete812_byte_actor_and_all_public_regions_compared=True,all_before_after_provider_wires_and_call_lanes_equal=True,independent_scalar_and_float_reference=True,all22_query_cases_and_default_word_values=True,all256_numeric_actor_ID_bytes_and_signed_global_bytes=True,both_null_and_nonnull_actor_results=True,unsigned_distance_wrap_and_signed_packed_coordinates=True,all_saved_GPR_FPR_and_SP_preserved=True,raw_and_retail_each_use_their_own_immutable_program_switch_table=True,FCSR_hardware_and_deep_providers_not_claimed=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
