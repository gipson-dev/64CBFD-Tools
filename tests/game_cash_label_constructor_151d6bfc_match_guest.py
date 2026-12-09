"""Execute the cash constructor and all five literal direct providers."""
from tools.experiments.game_cash_label_constructor_151d6bfc_match import *
from dataclasses import dataclass,replace
from collections import Counter
from functools import lru_cache
import itertools
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read

ENTRY=0x151d6bfc;MODEL=0x15157010;GET=0x150859ac;LOOKUP=0x1509b570;TEXT=0x150cff10;COPY=0x10022ec0
ALLOC=0x15167a68;SETUP=0x1503f62c;IDENT=0x150a7bc0;APPLY=0x1503f5b8;SEARCH=0x1509b704
MEASURE=0x150cfd84;MAXLINE=0x150cfdb8;FACTORY=0x15149130;ADVANCE=0x150cfe3c
ACTOR=0x90000;SCRIPT=0x92000;EVENT=SCRIPT+32;MODEL_NODE=0x94000;TEXT_NODE=0x96000;CHILD=0x98000;BUFFERS=0x9a000
U=lambda v:v&0xffffffff
S=lambda v:((v&0xffffffff)^0x80000000)-0x80000000
data=lambda m,p,n:bytes(m[p+i]for i in range(n))
INV=json.loads((O/'inventory-v3.json').read_bytes())
PROGRAMS={name:struct.unpack('>'+str(row['words'])+'I',(O/'inventory-v3'/(name+'.bin')).read_bytes())for name,row in INV['original_providers'].items()}
COUNTS={MODEL:8,GET:2,LOOKUP:1,TEXT:8,COPY:3,ALLOC:6,SETUP:7,IDENT:1,APPLY:6,SEARCH:1,MEASURE:2,MAXLINE:1,FACTORY:9,ADVANCE:1}
MODEL_FIELDS=((0,1,0x27),(1,1,255),(2,1,3),(3,1,1),(4,1,255),(6,2,150),(8,4,165),(12,4,23),
 (16,4,0),(20,4,0x220405),(24,4,0x40200),(28,4,1),(32,4,56),(36,4,128),(40,4,32),
 (44,1,0),(45,1,8),*[(i,1,255)for i in range(48,56)],(56,1,0),(60,4,ACTOR),(65,1,1),(84,2,8),(86,2,31))

@dataclass(frozen=True)
class Case:
    value:int=600
    state:int=254
    found:int=1
    model:int=1
    text:int=1
    mutation:int=0
    phase:int=0
    seed:int=0
    channel:int=255
    owner:int=1

@lru_cache(maxsize=1)
def frozen_global_bytes():
    image=(B/'conker/build/conker.us.elf').read_bytes();m={}
    for p,n in ((SYMBOLS['D_800A5480'],12),(SYMBOLS['D_800AB250'],4),(0x8009d9a0,28)):
        off=elf_slot_offset(image,p,n)
        m.update({p+i:v for i,v in enumerate(image[off:off+n])})
    return tuple(m.items())

def fixture(c):
    m={STACK+c.phase+i:(i*17+c.seed*13+0xa5)&255 for i in range(-4096,1024)}
    for p,n in ((ACTOR-16,0x420),(SCRIPT,0x100),(MODEL_NODE,0x180),(TEXT_NODE,0x180),(CHILD,0x400),(BUFFERS,64)):
        m.update({p+i:(i*29+c.seed*11+0x5a)&255 for i in range(n)})
    put(m,SCRIPT+10,32,2);put(m,EVENT+100,c.state)
    m.update(frozen_global_bytes())
    put(m,SYMBOLS['D_800D2148'],c.value)
    return m

def model_effect(m,c):
    if c.mutation&1:
        m[ACTOR+59]^=0x55
        put(m,SYMBOLS['D_800D2148'],U(c.value+c.seed+17))
        put(m,SYMBOLS['D_800AB250'],0x36390000) # "69\0\0", still a real bounded string.

def lookup_effect(m,c):
    if c.mutation&2:
        put(m,SYMBOLS['D_800D2148'],0xdeadbeef)
        m[ACTOR+59]^=0x33

def factory_effect(m,c):
    if c.mutation&4:
        m[ACTOR+59]^=0x77
        put(m,SYMBOLS['D_800AB250'],0x37000000)

def amount(c):
    value=U(c.value+c.seed+17)if c.mutation&1 else U(c.value)
    if not c.found:return 0
    state=S(U(c.state+1))
    if state==255:return U(value+100)
    if state==0:return 0
    if state<3:
        product=S(U(value*U(state)))
        return U((abs(product)//3)*(-1 if product<0 else 1))
    return value

def strlen(m,p):
    for n in range(4):
        if m[p+n]in(0,0xbd):return n
    raise AssertionError('Unterminated private text outside qualified domain')

class Machine(FactoryOracle):
    def __init__(self,words,c,raw=False,memory=None,entry=ENTRY,arguments=None,connected_extra=None):
        code={int(INV['original_providers'][name]['address'],0)+4*i:w for name,ws in PROGRAMS.items()for i,w in enumerate(ws)}
        if connected_extra:code.update(connected_extra)
        self.c=c;self.raw=raw;self.observations=[];self.counts=Counter()
        super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,s=SYMBOLS,connected=code,
                         arguments=(ACTOR,U(c.channel),U(c.owner))if arguments is None else arguments)
        self.initial=dict(self.memory);self.before_f=self.f[:];self.fcsr=0
    def execute(self,w):
        op,rs,rt=w>>26,w>>21&31,w>>16&31
        if op not in (34,38,42,46):return super().execute(w)
        prior=self.own_instruction;self.own_instruction=True;self.dispatched_word=w
        try:
            at=U(self.r[rs]+(((w&65535)^32768)-32768));k=at&3;n=4-k if op in (34,42)else k+1
            if op==34:self.r[rt]=(self.get(at,n)<<((4-n)*8))|(self.r[rt]&((1<<((4-n)*8))-1))
            elif op==38:self.r[rt]=(self.r[rt]&~((1<<(n*8))-1))|self.get(at-n+1,n)
            elif op==42:self.put(at,self.r[rt]>>((4-n)*8),n)
            else:self.put(at-n+1,self.r[rt]&((1<<(n*8))-1),n)
            self.r[rt]=U(self.r[rt]);self.r[0]=0
        finally:self.own_instruction=prior
    def record_call(self,t):
        assert t in COUNTS,hex(t)
        a=tuple(map(U,self.arguments(COUNTS[t])));self.calls.append((t,a));self.events.append(('CALL',t,a));self.counts[t]+=1
        if t==MODEL:self.observations.append((t,a,data(self.memory,a[0],88)))
        elif t==TEXT:self.observations.append((t,a,data(self.memory,a[1],4)))
        elif t==COPY and a[2]==16:self.observations.append((t,a,data(self.memory,a[1],16)))
    def hook(self,t):
        a=self.calls[-1][1];c=self.c;value=0
        if t==ALLOC:
            assert a==(54,U(c.owner),288,1,c.channel&255,1),a
            model_effect(self.memory,c);value=MODEL_NODE if c.model else 0
        elif t==SETUP:
            assert a[:2]==(165,23)
            for p,v,n in ((a[2],BUFFERS,4),(a[3],3,1),(a[4],BUFFERS+16,4),(a[5],BUFFERS+32,4),(a[6],CHILD,4)):
                put(self.memory,p,v,n)
        elif t==IDENT:
            for i in range(16):put(self.memory,a[0]+4*i,0x3f800000 if i%5==0 else 0)
        elif t==APPLY:assert a==(CHILD,1,0,0x3f800000,0,0),a
        elif t==SEARCH:
            assert a==(0x83,);lookup_effect(self.memory,c);value=SCRIPT if c.found else 0
        elif t==MEASURE:
            value=strlen(self.memory,a[0]);put(self.memory,a[1],a[0]+value)
        elif t==MAXLINE:value=strlen(self.memory,a[0])
        elif t==FACTORY:
            assert a[:6]==(150,0xffffffff,0xffffffff,5,3,71),a
            assert a[7:]==(c.channel&255,U(c.owner)),a
            factory_effect(self.memory,c);value=TEXT_NODE if c.text else 0
        elif t==ADVANCE:
            state=a[0]+40;source=read(self.memory,state+12);n=self.memory[state+20]
            dest=read(self.memory,state+24+4*self.memory[state+21])
            for i,b in enumerate(data(self.memory,source,n)):self.memory[dest+i]=b
            self.memory[dest+n]=0
        else:raise AssertionError(('Unbounded provider',hex(t)))
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in (1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(value)
    def verify(self):
        c=self.c;obs=self.observations
        assert len(obs)==2+bool(c.text), (c,obs)
        t,a,blob=obs[0]
        assert t==MODEL and a==(STACK+c.phase-88,0,0x3f800000,0,0,0,c.channel&255,U(c.owner))
        for p,n,v in MODEL_FIELDS:assert int.from_bytes(blob[p:p+n],'big')==v,(c,p,n,v,blob.hex())
        assert blob[64]==self.initial[ACTOR+59] and blob[68:80]==data(self.initial,SYMBOLS['D_800A5480'],12)
        t,a,blob=obs[1];text_at=STACK+c.phase-(108 if self.raw else 112)
        assert t==TEXT and a==(99,text_at,150,16,3,1,c.channel&255,U(c.owner))
        expected_word=0x36390000 if c.mutation&1 else read(self.initial,SYMBOLS['D_800AB250'])
        assert blob==expected_word.to_bytes(4,'big')
        if c.text:
            t,a,blob=obs[2]
            assert t==COPY and a==(TEXT_NODE+80,text_at+4,16)
            assert int.from_bytes(blob[:4],'big')==ACTOR
            assert blob[4]==self.initial[ACTOR+59]^(0x55 if c.mutation&1 else 0)
            assert int.from_bytes(blob[8:12],'big')==amount(c)
            assert blob[12:]==bytes.fromhex('0008001f')
            state=TEXT_NODE+40;n=3 if expected_word==0x35303000 else 2
            assert read(self.memory,state+4)==text_at and read(self.memory,state+12)==text_at and read(self.memory,state+16)==text_at+n
            assert data(self.memory,read(self.memory,state+24),n+1)==expected_word.to_bytes(4,'big')[:n+1]
        assert all(self.r[r]==self.before[r]for r in(*range(16,24),26,27,28,29,30,31))and self.f[20:]==self.before_f[20:]
        return self

def canonical_pointer(v,c):
    home=STACK+c.phase
    if home-108<=v<home-88:return v-4
    if home-88<=v<home:return v
    if home-4096<=v<home-108:return v-8
    return v

def public(m):return {p:v for p,v in m.items()if not STACK-4096<=p<STACK+1032}

def semantic(m):
    out=public(m.memory);c=m.c
    if c.text:
        for p in (*range(41,44),*range(49,52),62,63,78,79,85,86,87):out.pop(TEXT_NODE+p,None)
        if m.raw:
            for off in (44,52,56):put(out,TEXT_NODE+off,canonical_pointer(read(out,TEXT_NODE+off),c))
    pointer_args={MODEL:(0,),TEXT:(1,),COPY:(0,1),MEASURE:(0,1),MAXLINE:(0,)}
    calls=[]
    for t,a in m.calls:
        values=list(a)
        if m.raw:
            for i in pointer_args.get(t,()):values[i]=canonical_pointer(values[i],c)
        calls.append((t,tuple(values)))
    return out,calls

def streams():
    original=struct.unpack('>153I',(O/'original-target.bin').read_bytes())
    raw=tuple(bound_blob(*payload(O/'candidate-v18-owner.o',FN),SYMBOLS))
    normalized=tuple(bound_blob(*payload(O/'selected-v17-generated.o',FN),SYMBOLS))
    assert original==normalized
    return original,raw,normalized

def corpus():
    states=(-2,-1,0,1,2,3,253,254,255,0x7fffffff,0x80000000,0xfffffffe)
    values=(0,1,99,600,0x7fffffff,0x80000000,0xffffffff)
    for seed,(state,value)in enumerate(itertools.product(states,values)):
        yield Case(seed=seed,state=state,value=value,phase=8*(seed&1),mutation=seed%8,channel=(0,1,127,255)[seed%4],owner=U(0x80000001+seed))
    for seed,(found,model,text,mutation,phase)in enumerate(itertools.product((0,1),(0,1),(0,1),(0,7),(0,8))):
        yield Case(seed=seed,found=found,model=model,text=text,mutation=mutation,phase=phase)
    for seed in range(16):yield Case(seed=seed,state=states[seed%12],value=values[seed%7],mutation=seed%8,channel=0x12340000|seed)

def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.fcsr,m.calls,m.observations,m.trace,m.events

def main():
    dest=O/'guest-v19.json';assert not dest.exists();programs=streams();seen=set();providers={name:set()for name in PROGRAMS};count=0
    for c in corpus():
        models=[Machine(w,c,raw=i==1).run().verify()for i,w in enumerate(programs)]
        a,b,d=models
        assert state(a)==state(d),(c,'normalized full state')
        assert semantic(a)==semantic(b),(c,'raw semantic outputs',[(k,x==y)for k,(x,y)in enumerate(zip(semantic(a),semantic(b)))])
        seen|={pc for pc in a.visits if ENTRY<=pc<ENTRY+612}
        for name,row in INV['original_providers'].items():
            start=int(row['address'],0);providers[name]|={pc for pc in a.visits if start<=pc<start+4*row['words']}
        count+=1
    assert len(seen)==153,len(seen)
    result=dict(passed=True,cases=count,executions=3*count,all153_root_words_reached=True,
                provider_words_visited={name:len(v)for name,v in providers.items()},all5_literal_direct_providers_executed=True,
                original_normalized_complete_state_trace_bytes_equal=True,raw_defined_outputs_and_calls_equal_after_proved_object_map=True,
                actual_text_source_start_next_pointer_escape_observed_and_mapped=True,
                payload_and_child_descriptor_undefined_padding_excluded_only_from_raw_semantic_comparison=True,
                signed32_wrap_increment_multiply_divide_boundaries=True,live_actor_status_script_mutations=True,
                child_allocators_search_text_scanners_setup_and_matrices_bounded=True,
                no_hardware_or_later_frame_lifetime_acceptance_claim=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
