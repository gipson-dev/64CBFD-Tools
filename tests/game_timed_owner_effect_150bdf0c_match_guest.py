"""Original 64-bit RNG leaves, actual child factory/copy, and independent outputs."""
from tools.experiments.game_timed_owner_effect_150bdf0c_match import *
from dataclasses import dataclass, replace
from functools import lru_cache
from tools.tests.game_random_colored_effect_descriptor_oracle import Oracle as RngInstructions
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put, read
from tools.tests.test_game_random_selector_outputs_match import next_seed, SEEDS
from tools.tests.game_animation_timeline_oracle import bits, floating

ENTRY=0x150BDF0C; RF=0x150ADA68; RI=0x150ADA20; CREATE=0x1515548C
COPY=0x10022EC0; ALLOCATE=0x15167A68; PARENT=0x15149264
RECORD=0x30000; FIRST=0x70000; SECOND=0x71000; CHILD=0x50000
SEED=0x800885B0; SCALE=0x8009F740; TICK=0x800BE9E4
RATE=0x800A0000; BASE=0x800A0004
U=lambda n:n&0xffffffff
half=lambda n:((n&65535)^32768)-32768
F=lambda n:floating(bits(n))
CONFIG_DEFINED=tuple(i for i in range(88)if i not in(17,66,67,69,70,71))
PAYLOAD_DEFINED=(0,1,2,3,12,13,16,17,18,19)

@dataclass(frozen=True)
class Case:
    timer:int=-1
    ticks:int=1
    seed:int=1
    outcome:int=1
    selector:int=37
    mutation:int=0
    phase:int=0
    pattern:int=0
    scale:int=0x37800080
    rate:int=0x40820c4a
    base:int=0x4020d4fe

def cases():
    for timer in(-32768,-32767,-1,0,1,32766,32767):
        for ticks in(0,1,2,32767,32768,65535,65536,0x7fffffff,0x80000000,0xffffffff):
            for outcome in(0,1):
                yield Case(timer,ticks,SEEDS[(timer+ticks)%len(SEEDS)],outcome,phase=8*(ticks&1),pattern=timer&7)
    for seed in SEEDS:
        for mutation in(0,1,2,3,4,8,16,32,64,128,255):
            for outcome in(0,1):
                yield Case(seed=seed,outcome=outcome,mutation=mutation,selector=255*(mutation&1),phase=8*(mutation&1),pattern=seed&7)
    for selector in range(256):
        yield Case(seed=SEEDS[selector%len(SEEDS)],selector=selector,phase=8*(selector&1),pattern=selector&7)
    for scale in(0,0x80000000,0x37800080,0x38000000,0x3f800000):
        for rate,base in((0,0),(0x80000000,0x80000000),(0xbf800000,0x3f800000),(0x40820c4a,0x4020d4fe)):
            yield Case(seed=0x123456789abcdef0,scale=scale,rate=rate,base=base)

@lru_cache(maxsize=1)
def scale_capture():
    elf=(B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(elf,SCALE,4)
    return int.from_bytes(elf[at:at+4],'big')

def fixture(c):
    assert all(p+n<=STACK-2048 or p>=STACK+1024 for p,n in((RECORD,128),(FIRST,0x300),(SECOND,0x300),(CHILD,256)))
    m={STACK+c.phase+i:(i*17+c.pattern*31+165)&255 for i in range(-1024,256)}
    for p,n in((RECORD,128),(FIRST,0x300),(SECOND,0x300),(CHILD,256)):
        m.update({p+i:(i*29+c.pattern*11+90)&255 for i in range(n)})
    put(m,RECORD+40,FIRST);put(m,RECORD+44,c.timer,2);m[RECORD+12]=c.selector
    m[FIRST+0x23d]=31;m[SECOND+0x23d]=241
    put(m,TICK,c.ticks);put(m,SEED,c.seed,8);put(m,SCALE,c.scale);put(m,RATE,c.rate);put(m,BASE,c.base)
    return m

def effect(m,c,n):
    if n==3:
        if c.mutation&1:put(m,RECORD+40,SECOND)
        if c.mutation&2:m[FIRST+0x23d]=83;m[SECOND+0x23d]=157
    if n==4:
        if c.mutation&4:put(m,RECORD+40,FIRST if read(m,RECORD+40)==SECOND else SECOND)
        if c.mutation&8:put(m,RATE,0xc0200000);put(m,BASE,0x41200000)
        if c.mutation&16:m[RECORD+12]=c.selector^255
    if n==5:
        if c.mutation&32:put(m,RECORD+40,SECOND)
        if c.mutation&64:put(m,RECORD+44,-2345,2)
    if n==6 and c.mutation&128:
        put(m,RECORD+40,SECOND);put(m,RECORD+44,1234,2);m[RECORD+12]^=0xa7

def projected(m,c,emitted):
    ignored=set()
    if emitted and c.outcome:
        ignored.update(CHILD+16+i for i in range(88)if i not in CONFIG_DEFINED)
        ignored.update(CHILD+112+i for i in range(88)if i not in PAYLOAD_DEFINED)
    return {p:v for p,v in m.items()if not STACK-2048<=p<STACK+1024 and p not in ignored}

def reference(initial,c,home=None,raw=False):
    m=dict(initial);home=STACK+c.phase if home is None else home
    config=home-(88 if raw else 92);payload=home-(176 if raw else 184)
    calls=[];rng=[];number=0;cfg={};pay={}
    put(m,RECORD+44,half(read(m,RECORD+44,2))-read(m,TICK),2)
    emitted=half(read(m,RECORD+44,2))<0
    def random(floating_result):
        nonlocal number
        t=RF if floating_result else RI;calls.append((t,()));effect(m,c,number)
        value=next_seed(read(m,SEED,8));put(m,SEED,value,8);rng.append(value);number+=1
        return F(F(float(value&65535))*floating(read(m,SCALE)))if floating_result else U(value)
    if emitted:
        x=F(F(random(True)*270.)+-135.);y=bits(-120.)
        extentX=F(F(random(True)*10.)+3.);extentY=F(F(random(True)*17.)+9.)
        for off,v in((0,bits(x)),(4,y),(8,bits(extentX)),(12,bits(extentY))):put(cfg,off,v)
        for off,v,n in((16,0xab,1),(18,1000,2),(20,0x31,2),(22,1,2),(24,255,2),(26,7,1)):
            put(cfg,off,v,n)
        for i in range(27,36):cfg[i]=255
        cfg[30]=random(False)%156+100
        for off,v in((36,0),(40,0x200004),(44,0x1f0601),(48,3),(52,34),(56,128),(60,32)):
            put(cfg,off,v)
        cfg[64]=0;cfg[65]=7;owner=read(m,RECORD+40);cfg[68]=m[owner+0x23d]
        for off,v in((72,0x3f800000),(76,0x3f800000),(80,0),(84,0)):put(cfg,off,v)
        put(pay,0,owner);pay[12]=0;pay[13]=0
        value=random(True);put(pay,16,bits(F(F(value*floating(read(m,RATE)))+floating(read(m,BASE)))))
        args=(config,10,0,0,88,m[RECORD+12],0);calls.append((CREATE,args))
        calls.append((ALLOCATE,(0x57,0,200,1,args[5],1)));effect(m,c,6)
        if c.outcome:
            calls.append((COPY,(CHILD+16,config,88)))
            for i,b in cfg.items():m[CHILD+16+i]=b
            m[CHILD+104]=10
            calls.append((COPY,(CHILD+112,payload,88)))
            for i,b in pay.items():m[CHILD+112+i]=b
        put(m,RECORD+44,random(False)%151+25,2)
    return dict(memory=projected(m,c,emitted),calls=calls,config=cfg,payload=pay,rng=rng,emitted=emitted)

@lru_cache(maxsize=1)
def providers():
    code={}
    for name,t,n in(('func_150ADA20',RI,18),('func_150ADA68',RF,25),('func_1515548C',CREATE,54),('memcpy',COPY,11)):
        blob=(O/'inventory-v3'/(name+'.bin')).read_bytes();assert len(blob)==4*n
        code.update({t+4*i:w for i,w in enumerate(struct.unpack('>'+str(n)+'I',blob))})
    return code

class Machine(RngInstructions):
    def __init__(self,words,c,raw=False,memory=None,entry=ENTRY,connected=None,arguments=None,home=None):
        self.c=c;self.number=0;self.descriptors=[];self.payloads=[];self.rng_entries=[];self.raw=raw
        self.root_home=STACK+c.phase if home is None else home
        FactoryOracle.__init__(self,words,fixture(c)if memory is None else memory,c,entry=entry,s=SYMBOLS,
            connected=providers()if connected is None else connected,arguments=(RECORD,)if arguments is None else arguments)
        self.initial=dict(self.memory);self.before_f=self.f[:]
    def execute(self,w):
        if w>>26==0 and w&63==32:
            prior=self.own_instruction;self.own_instruction=True;self.dispatched_word=w
            try:
                a,b=map(lambda n:(U(n)^0x80000000)-0x80000000,(self.r[w>>21&31],self.r[w>>16&31]))
                assert -(1<<31)<=a+b<(1<<31),'trapping ADD overflow'
                self.r[w>>11&31]=U(a+b);self.r[0]=0
            finally:self.own_instruction=prior
        else:super().execute(w)
    def record_call(self,t):
        arities={RF:0,RI:0,CREATE:7,COPY:3,ALLOCATE:6}
        assert t in arities,('unexpected provider',hex(t))
        a=tuple(map(U,self.arguments(arities[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
        if t in(RF,RI):
            effect(self.memory,self.c,self.number);self.rng_entries.append(read(self.memory,SEED,8));self.number+=1
        elif t==CREATE:self.descriptors.append({i:self.memory[a[0]+i]for i in CONFIG_DEFINED})
        elif t==COPY and a[0]==CHILD+112:self.payloads.append({i:self.memory[a[1]+i]for i in PAYLOAD_DEFINED})
    def hook(self,t):
        assert t==ALLOCATE,('unbounded service',hex(t))
        a=self.calls[-1][1];assert a[:4]==(0x57,0,200,1)and a[5]==1,a
        effect(self.memory,self.c,6)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011
        self.r[2]=CHILD if self.c.outcome else 0
    def verify(self):
        expected=reference(self.initial,self.c,self.root_home,self.raw)
        assert self.calls==expected['calls'],(self.c,'calls',self.calls,expected['calls'])
        actual=projected(self.memory,self.c,expected['emitted'])
        assert actual==expected['memory'],(self.c,'memory',[(hex(p),actual.get(p),expected['memory'].get(p))for p in set(actual)|set(expected['memory'])if actual.get(p)!=expected['memory'].get(p)][:12])
        assert self.descriptors==([expected['config']]if expected['emitted']else[]),(self.c,'config')
        assert self.payloads==([expected['payload']]if expected['emitted']and self.c.outcome else[]),(self.c,'payload')
        assert self.rng_entries==([self.c.seed]+expected['rng'][:-1]if expected['emitted']else[])
        assert self.r[29]==self.before[29]and all(self.r[r]==self.before[r]for r in(*range(16,24),28,30))
        assert self.f[20:]==self.before_f[20:]
        return self

@lru_cache(maxsize=1)
def streams():
    truth=struct.unpack('>145I',(O/'original-target.bin').read_bytes())
    raw=tuple(bound_blob(*payload(O/'candidate-v5-owner.o',FN),SYMBOLS))
    final=tuple(bound_blob(*payload(O/'selected-v11-generated.o',FN),SYMBOLS))
    assert truth==final and len(raw)==142
    return truth,raw,final

def state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.calls,m.descriptors,m.payloads,m.rng_entries,m.trace)

def main():
    dest=O/'guest-v13.json';assert not dest.exists();assert scale_capture()==0x37800080
    count=0;coverage=set();emissions=0
    for c in cases():
        models=[Machine(words,c,raw=i==1).run().verify()for i,words in enumerate(streams())]
        assert state(models[0])==state(models[2]),(c,'literal original/normalized state')
        coverage.update(models[0].visits);count+=1;emissions+=bool(models[0].descriptors)
    visited=lambda t,n:sum(t+4*i in coverage for i in range(n))
    assert visited(ENTRY,145)==145
    assert visited(RI,18)==18 and visited(RF,25)==25 and visited(COPY,11)==11
    result=dict(passed=True,cases=count,executions=3*count,emission_cases=emissions,root_words_visited=145,
        original_RNG_integer_words=18,original_RNG_float_words=25,original_copy_words=11,
        factory_words_visited=visited(CREATE,54),factory_words_total=54,factory_overlap_path_not_selected=True,
        original_raw_normalized_agree_on_defined_output_bytes=True,original_normalized_complete_states_and_access_traces_equal=True,
        signed_low16_timer_wrap_and_unsigned_moduli=True,live_owner_selector_rate_and_callback_mutations=True,
        config_defined_bytes=82,payload_defined_bytes=10,unwritten_copied_bytes_not_portable_values=True,
        original_64bit_seed_transitions_connected=True,only_allocator_bounded=True,saved_GP_FP_and_SP_restored=True,
        complete_parent_native_guards_and_image_gates_still_required=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
