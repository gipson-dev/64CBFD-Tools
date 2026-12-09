"""Independent descriptor values, literal height builder and bounded effect services."""
from tools.experiments.game_dual_height_effect_151d69b4_match import *
from dataclasses import dataclass,replace
from collections import Counter
import itertools,math
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating,signed

ENTRY=0x151d69b4;HEIGHT=0x1504715c;LOCAL=0x15153f18;BAND=0x15150178
BOOL=0x15145c90;RNG=0x150ada20;REAL=0x150ada68;VECTOR=0x15143794
LOCAL_FACTORY=0x151da6f8;BAND_FACTORY=0x151d9014
SOURCE_ADDRESS=0x90000;ACTOR=0x92000;MARK=0x96000;ENTITY_BASE=0xa0000
U=lambda v:v&0xffffffff
half=lambda v:((v&65535)^32768)-32768
data=lambda m,p,n:bytes(m[p+i]for i in range(n))
GLOBALS=tuple('D_800AB'+v for v in ('25C','260','264','268','26C','270','274'))
INV=json.loads((O/'inventory-v3.json').read_bytes())
PROGRAMS={name:struct.unpack('>'+str(row['words'])+'I',(O/'inventory-v3'/(name+'.bin')).read_bytes())
          for name,row in INV['original_providers'].items()}
DEFAULTS=tuple(int(INV['live_float_globals'][n]['bits'],16) for n in GLOBALS)

# Composite offsets include the real eight-byte angular header. Padding is
# deliberately absent from these independent field specifications.
LOCAL_FIELDS=((0,2,0),(2,2,255),(4,2,-43),(6,2,32),
 (20,4,'g0'),(24,4,'g1'),(28,4,'g2'),(32,4,'g3'),(36,4,bits(17.0)),(40,4,bits(3.5)),
 (44,2,3),(46,2,3),(48,2,3),(50,2,2),(52,2,40),(54,2,20),(56,2,155),(58,2,100),
 (60,1,9),(64,4,'g4'),(68,2,16),(70,2,15),(72,4,0))
BAND_FIELDS=((0,2,0),(2,2,255),(4,2,-64),(6,2,12),
 (20,2,15),(22,2,6),(24,4,bits(10.0)),(28,4,bits(6.0)),(32,2,60),(34,2,45),
 (36,4,'g5'),(40,4,'g6'),(44,1,200),(45,1,55),(48,4,bits(44.0)),(52,4,bits(88.0)),
 (56,1,1),(57,1,9),(60,4,bits(1.0)),(64,1,0),(68,4,bits(1.0)))


@dataclass(frozen=True)
class Case:
    seed:int=0
    phase:int=0
    mutation:int=0
    synthetic:int=0
    entity:int=0
    accepted:int=1
    actual_emitters:int=0
    alias:int=0
    globals_pattern:int=0


def source_address(c):return ACTOR if c.alias else SOURCE_ADDRESS


def coordinates(c):
    return ((-32768,0,32767),(32767,-32768,-1),(-12345,23456,-30000),(0,1,-1),(100,-50,25))[c.seed%5]


def fixture(c):
    m={STACK+i:(i*17+c.seed*13+0xa5)&255 for i in range(-4096,1024)}
    for p,n in ((SOURCE_ADDRESS-16,160),(ACTOR-16,0x420),(MARK,32)):
        m.update({p+i:(i*29+c.seed*11+0x5a)&255 for i in range(n)})
    for off,v in ((0x14,123.75),(0x1c,-345.25),(0x180,67.75)):
        put(m,ACTOR+off,bits(v+c.seed%7))
    put(m,ACTOR+0xf8,0x200000 if c.synthetic else 0)
    put(m,ACTOR+0x184,0x81234567+c.seed)
    put(m,ACTOR+0x1a0,c.entity,2)
    for i in range(9):put(m,ACTOR+0x18c+2*i,(-30000+c.seed*7+i*111)&65535,2)
    for i,v in enumerate(coordinates(c)):put(m,source_address(c)+16+2*i,v,2)
    for i,(name,value) in enumerate(zip(GLOBALS,DEFAULTS)):
        if c.globals_pattern:value=(0,0x80000000,0x7fc12345,0x7f800000,0xff800000)[(c.seed+i)%5]
        put(m,SYMBOLS[name],value)
    put(m,SYMBOLS['D_800DBEF4'],ENTITY_BASE)
    for name in ('D_800A5FF4','D_800A6000'):
        put(m,SYMBOLS[name],bits(1.25))
    return m


def mutate(m,c,stage):
    if not c.mutation&(1 if stage==HEIGHT else 2):return
    for i,v in enumerate(coordinates(replace(c,seed=c.seed+1+(stage==LOCAL)))):
        put(m,source_address(c)+16+2*i,v,2)
    indices=range(5) if stage==HEIGHT else (5,6)
    for i in indices:put(m,SYMBOLS[GLOBALS[i]],bits((c.seed%5+i+1)*-0.25))


def height_reference(m,c,p,events):
    put(m,p,read(m,ACTOR+0x180))
    if c.synthetic:
        x,y,z=(math.trunc(floating(read(m,ACTOR+off)))for off in (0x14,0x180,0x1c))
        values=(x+1000,y,z+1000,x-1000,y,z,x+1000,y,z-1000)
        for i,v in enumerate(values):put(m,p+4+2*i,v,2)
    else:
        for i,b in enumerate(data(m,ACTOR+0x18c,18)):m[p+4+i]=b
    put(m,p+24,read(m,ACTOR+0x184));m[p+28]=6
    index=read(m,ACTOR+0x1a0,2)
    if index:
        m[p+29]=2;put(m,p+32,read(m,SYMBOLS['D_800DBEF4'])+160*(index-1))
        events.append((BOOL,(index-1,)))
        mutate(m,c,HEIGHT);m[p+28]|=bool(U(c.accepted))
    else:m[p+29]=1;put(m,p+32,0);m[p+28]|=1


def write_descriptor(m,c,p,fields):
    for i in range(3):put(m,p+8+4*i,bits(float(half(read(m,source_address(c)+16+2*i,2)))))
    for off,width,value in fields:
        if isinstance(value,str):value=read(m,SYMBOLS[GLOBALS[int(value[1:])]])
        put(m,p+off,value,width)


def reference(initial,c):
    m=dict(initial);home=STACK+c.phase;query=home-36;localized=home-112;band=home-184
    events=[(HEIGHT,(query,ACTOR))];obs=[]
    height_reference(m,c,query,events)
    write_descriptor(m,c,localized,LOCAL_FIELDS)
    events.append((LOCAL,(localized,localized+8,query,255,1)))
    obs.append((LOCAL,data(m,localized,76),data(m,query,36)))
    mutate(m,c,LOCAL)
    write_descriptor(m,c,band,BAND_FIELDS)
    events.append((BAND,(band,band+8,query,255,1)))
    obs.append((BAND,data(m,band,72),data(m,query,36)))
    return m,events,obs


class Machine(FactoryOracle):
    def __init__(self,words,c):
        self.c=c;connected={};self.observations=[];self.counts=Counter();self.factory_records=[]
        for name,row in INV['original_providers'].items():
            if name=='func_1504715C' or c.actual_emitters:
                address=int(row['address'],0);connected.update(zip(range(address,address+4*len(PROGRAMS[name]),4),PROGRAMS[name]))
        super().__init__(words,fixture(c),c,entry=ENTRY,s=SYMBOLS,arguments=(source_address(c),ACTOR),connected=connected)
        self.initial=dict(self.memory);self.before=self.r[:];self.before_f=self.f[:]

    def execute(self,w):
        op,rs,rt=w>>26,w>>21&31,w>>16&31
        if op not in (34,38,42,46):return super().execute(w)
        prior=self.own_instruction;self.own_instruction=True;self.dispatched_word=w
        try:
            at=U(self.r[rs]+half(w));k=at&3;n=4-k if op in (34,42) else k+1
            if op==34:self.r[rt]=(self.get(at,n)<<((4-n)*8))|(self.r[rt]&((1<<((4-n)*8))-1))
            elif op==38:self.r[rt]=(self.r[rt]&~((1<<(n*8))-1))|self.get(at-n+1,n)
            elif op==42:self.put(at,self.r[rt]>>((4-n)*8),n)
            else:self.put(at-n+1,self.r[rt]&((1<<(n*8))-1),n)
            self.r[rt]=U(self.r[rt]);self.r[0]=0
        finally:self.own_instruction=prior

    def record_call(self,t):
        arities={HEIGHT:2,LOCAL:5,BAND:5,BOOL:1,RNG:0,REAL:0,VECTOR:4,LOCAL_FACTORY:18,BAND_FACTORY:16}
        assert t in arities,hex(t)
        a=tuple(map(U,self.arguments(arities[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
        self.counts[t]+=1
        if t in (LOCAL,BAND):
            self.observations.append((t,data(self.memory,a[0],76 if t==LOCAL else 72),data(self.memory,a[2],36)))
            if t==LOCAL and self.c.actual_emitters:mutate(self.memory,self.c,LOCAL)
        if t in (LOCAL_FACTORY,BAND_FACTORY):
            args=list(a);args[1]=0x51564543
            self.factory_records.append((t,tuple(args),data(self.memory,a[1],12),data(self.memory,a[11] if t==BAND_FACTORY else a[12],36)))

    def hook(self,t):
        c=self.c;a=self.calls[-1][1];value=0
        if t==BOOL:value=U(c.accepted);mutate(self.memory,c,HEIGHT)
        elif t==LOCAL:mutate(self.memory,c,LOCAL)
        elif t==BAND:pass
        elif t==RNG:value=U((0,1,2,0xffffffff,0x80000000,7)[(self.counts[t]+c.seed)%6])
        elif t==REAL:value=bits((0.0,0.25,0.5,0.75,1.0)[(self.counts[t]+c.seed)%5])
        elif t==VECTOR:
            for i in range(3):put(self.memory,a[3]+4*i,bits((half(a[i%2])+1)*0.125*(i+1)))
        elif t in (LOCAL_FACTORY,BAND_FACTORY):
            put(self.memory,MARK+4*(self.counts[t]%8),self.counts[t]);value=0x12345000+self.counts[t]*4
        else:raise AssertionError(hex(t))
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in (1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011
        if t==REAL:self.f[0]=value
        else:self.r[2]=U(value)

    def verify(self):
        expected,calls,obs=reference(self.initial,self.c)
        assert self.observations==obs,('descriptor',self.c,self.observations,obs)
        direct=[(t,a)for t,a in self.calls if t in (HEIGHT,LOCAL,BAND,BOOL)]
        assert direct==calls,('calls',self.c,direct,calls)
        assert public(self.memory)==public(expected) if not self.c.actual_emitters else all(
            self.memory[p]==v for p,v in public(expected).items() if not MARK<=p<MARK+32)
        assert self.r[16:24]==self.before[16:24] and self.r[26:]==self.before[26:] and self.f[20:]==self.before_f[20:]
        return self


def public(memory):return {p:v for p,v in memory.items() if not STACK-4096<=p<STACK+1024}


def streams():
    original=struct.unpack('>146I',(O/'original-target.bin').read_bytes())
    raw=tuple(bound_blob(*payload(O/'candidate-v4-owner.o',FN),SYMBOLS))
    normalized=tuple(bound_blob(*payload(O/'selected-v9-generated.o',FN),SYMBOLS))
    assert original==normalized
    return original,raw,normalized


def corpus():
    for seed,(phase,mutation,synthetic,entity,accepted) in enumerate(itertools.product(
            (0,8),(0,1,2,3),(0,1),(0,1,5),(0,-1))):
        yield Case(seed=seed,phase=phase,mutation=mutation,synthetic=synthetic,entity=entity,accepted=accepted)
    for seed in range(20):
        yield Case(seed=seed,phase=8*(seed%2),mutation=seed%4,entity=(0,1,65535)[seed%3],globals_pattern=1)
    for seed in range(8):yield Case(seed=seed,alias=1,synthetic=0,entity=seed%2,mutation=seed%4)
    for seed in range(12):yield Case(seed=seed,actual_emitters=1,synthetic=seed%2,entity=seed%3,mutation=seed%4)


def main():
    dest=O/'guest-v11.json';assert not dest.exists()
    programs=streams();seen=set();providers={name:set() for name in PROGRAMS};cases=0;factories=0
    for c in corpus():
        models=[Machine(words,c).run().verify()for words in programs]
        a,b,d=models
        assert (a.memory,a.calls,a.observations,a.trace)==(d.memory,d.calls,d.observations,d.trace)
        assert a.factory_records==b.factory_records==d.factory_records
        seen|={p for p in a.visits if ENTRY<=p<ENTRY+584}
        for name,row in INV['original_providers'].items():
            start=int(row['address'],0);providers[name]|={p for p in a.visits if start<=p<start+4*row['words']}
        cases+=1;factories+=len(a.factory_records)
    assert len(seen)==146
    result=dict(passed=True,cases=cases,executions=3*cases,all146_root_words_reached=True,
                provider_words_visited={name:len(visits) for name,visits in providers.items()},
                literal_height_builder_and_both_literal_emitter_bodies_executed=True,
                bounded_factory_observations=factories,all3_streams_equal_independent_descriptor_reference=True,
                both_root_calls_use_identical_height_pointer_and_channels=True,
                guest_padding_seed_bytes_preserved=True,signed16_extremes_mutable_sources_globals_and_aliases=True,
                RNG_vector_factory_services_bounded=True,no_transitive_gameplay_or_hardware_claim=True,
                source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)


if __name__=='__main__':main()
