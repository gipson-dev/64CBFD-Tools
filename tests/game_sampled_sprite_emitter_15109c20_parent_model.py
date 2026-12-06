"""Private behavioral screen, with bounded providers, before any byte-match claim."""
from pathlib import Path
from dataclasses import dataclass
from collections import Counter
import json,struct,sys
from tools.experiments import game_sampled_sprite_emitter_15109c20_match as p;from tools.tests import game_sampled_sprite_emitter_15109c20_fp as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
U=lambda x:x&0xffffffff
S8=lambda x:((x&255)^128)-128
EFFECT,OWNER,OTHER,MATRIX,MARK=0x200000,0x210000,0x220000,0x230000,0x240000
PRIVATE=0x300000;STATE=EFFECT+40
POINTS,WEIGHTS,TOTAL,REFERENCES,TIME,EMITTERS,UPDATES=(p.SYMBOLS[n]for n in('D_800A24B0','D_800A2504','D_800A251C','D_800A2520','D_800BE9A4','D_80088C64','D_80088C60'))
RANDOM,TRANSFORM,NORMALIZE=(p.SYMBOLS[n]for n in('func_150ADA68','func_15143134','func_15145128'))
EMIT0,EMIT1=(p.SYMBOLS[n]for n in('func_15109848','func_15109C20'));UPDATE=0x19F00000
ARITY={RANDOM:0,TRANSFORM:3,NORMALIZE:4,EMIT0:6,EMIT1:6,UPDATE:1}
KEYS=('local','direction','reference','end','start','position')
VIRTUAL={k:PRIVATE+16*i for i,k in enumerate(KEYS)}
@dataclass(frozen=True)
class Case:
    seed:int=0;phase:int=0;rm:int=0;mutation:int=0;active:int=1;identity:int=1;matrix:int=1;emit:int=0;update:int=-1;initial_phase:int=0x40400000;rate:int=0;time:int=0x3f000000

def home(c):return STACK+c.phase
def public(m,c):return {a:b for a,b in m.items()if not(home(c)-2048<=a<home(c)+256 or PRIVATE<=a<PRIVATE+128)}
def vector(m,a):return tuple(read(m,a+4*j)for j in range(3))
def write_vector(m,a,v):
    for j,x in enumerate(v):put(m,a+4*j,x)
def initial_csr(c):return c.rm|((c.seed&3)<<2)|((c.seed&8)<<20)
def provider_csr(c,n):return ((c.rm+n)&3)if c.mutation&64 else c.rm
def fixture(c):
    m={home(c)+i:(i*17+c.seed*13+165)&255 for i in range(-2048,256)}
    for a,n in((EFFECT-16,128),(OWNER-16,544),(OTHER-16,544),(MATRIX,1280),(MARK,16),(POINTS,112),(REFERENCES,80),(WEIGHTS,28),(TIME,4),(UPDATES,12)):
        m.update({a+j:(j*29+c.seed*11+90)&255 for j in range(n)})
    put(m,OWNER,c.active);m[OWNER+59]=0x87 if c.identity else 0x86;put(m,OWNER+468,MATRIX if c.matrix else 0)
    put(m,OTHER,1);m[OTHER+59]=0x88;put(m,OTHER+468,MATRIX+128)
    put(m,STATE,OWNER);m[STATE+4]=0x87;put(m,STATE+8,c.initial_phase);put(m,STATE+12,c.rate);m[STATE+16]=c.update&255;m[STATE+17]=c.emit&255
    put(m,EFFECT+14,123,2);put(m,TIME,c.time);put(m,MARK,0)
    points=((10.,-2.,73.),(10.,7.,211.),(10.,0.,231.),(10.,-17.,238.),(10.,-36.,231.),(10.,-41.,209.),(10.,-34.,78.))
    refs=((10.,22.,211.),(10.,7.,236.),(10.,-19.,248.),(10.,-40.,243.),(10.,-50.,213.),(10.,-47.,79.))
    for i,v in enumerate(points):write_vector(m,POINTS+12*i,map(fp.bits,v))
    for i,v in enumerate(refs):write_vector(m,REFERENCES+12*i,map(fp.bits,v))
    for i,x in enumerate((0x430a4b0a,0x41a98458,0x41931406,0x41a1fcd7,0x41b47cfc,0x43032fd8,0x43afee94)):put(m,WEIGHTS+4*i,x)
    assert TOTAL==WEIGHTS+24 and EMITTERS==UPDATES+4
    for a,t in((UPDATES,UPDATE),(EMITTERS,EMIT0),(EMITTERS+4,EMIT1)):put(m,a,t)
    return m

def canonical(t,a,buffers):
    reverse={v:k for k,v in buffers.items()}
    def ptr(v):return reverse[v]if v in reverse else v
    return t,tuple(ptr(x)for x in a)

def observe(m,c,t,a,buffers,csr):
    values=()
    if t==TRANSFORM:values=(vector(m,a[0]),)
    elif t==NORMALIZE:values=(vector(m,a[0]),)
    elif t in(EMIT0,EMIT1):values=tuple(vector(m,v)for v in a[1:])
    return canonical(t,a,buffers),values,public(m,c),csr

def effect(m,c,t,a,n,counts,buffers,csr):
    put(m,MARK,n)
    if c.mutation&1 and n==1:put(m,STATE,OTHER)
    if c.mutation&2 and t==TRANSFORM and counts[t]==1:put(m,OWNER+468,MATRIX+128)
    if c.mutation&4 and t==TRANSFORM and counts[t]==1:
        for i in range(7):put(m,POINTS+i*12+4,fp.bits((i-3)*4.5))
    if c.mutation&8 and t==RANDOM and counts[t]==1:
        put(m,TOTAL,0x43afee94-1);put(m,WEIGHTS,0x430a4b0a+1)
    if c.mutation&16 and t==TRANSFORM and counts[t]==2:put(m,buffers['position']+4,fp.bits(-7.25))
    if c.mutation&32 and t in(EMIT0,EMIT1):m[STATE+17]^=1
    if c.mutation&128 and t in(EMIT0,EMIT1) and counts[EMIT0]+counts[EMIT1]==1:put(m,STATE+8,fp.bits(2.))
    if c.mutation&256 and t==NORMALIZE:m[STATE+16]=0
    answer=0xB1000000+n;floating=0xA5000000
    if t==RANDOM:
        fraction=((c.seed*13+(counts[t]-1)*19)%64)/64
        floating=fp.bits(fraction)
    elif t==TRANSFORM:
        v=vector(m,a[0]);out=[]
        for j,x in enumerate(v):out.append(fp.calc(0,x,fp.bits(((a[2]-MATRIX)//128+j+1)/4),csr)[0])
        write_vector(m,a[1],out)
    elif t==NORMALIZE:
        # Defined provider contract: no claim to execute the retail normalizer.
        v=vector(m,a[0]);write_vector(m,a[1],(x^0x80000000 for x in v));answer=1
    return answer,floating,provider_csr(c,n)

def reference(initial,c,wrong=None):
    m=dict(initial);buffers=VIRTUAL;observations=[];counts=Counter();csr=initial_csr(c);events=[];segments=[]
    def op(fn,a,b=0):
        nonlocal csr
        events.append((fn,a,b,csr&3));v,csr=fp.calc(fn,a,b,csr);return v
    def call(t,a):
        nonlocal csr
        a=tuple(map(U,a));observations.append(observe(m,c,t,a,buffers,csr));counts[t]+=1
        answer,floating,csr=effect(m,c,t,a,len(observations),counts,buffers,csr);return answer,floating
    owner=read(m,STATE)
    if read(m,owner)==0 or m[STATE+4]!=m[owner+59]:put(m,EFFECT+14,65535,2);return m,observations,events,csr,segments
    value=op(2,read(m,STATE+12),read(m,TOTAL));value=op(2,value,read(m,TIME));value=op(0,read(m,STATE+8),value);put(m,STATE+8,value)
    enabled=S8(m[STATE+17])!=-1 and read(m,owner+468)!=0;iterations=0
    def above():
        x=read(m,STATE+8);return op(60,fp.bits(1.),x)if wrong!='ge' else op(60,x,fp.bits(1.))==0
    if enabled:
        while above():
            iterations+=1;assert iterations<=16,(c,'unbounded test loop')
            _,sample=call(RANDOM,());sample=op(2,read(m,TOTAL),sample);segment=0
            if op(60,read(m,WEIGHTS),sample):
                sample=op(1,sample,read(m,WEIGHTS))
                while True:
                    segment+=1;assert segment<=5,(c,segment);weight=read(m,WEIGHTS+segment*4)
                    if not op(60,weight,sample):break
                    sample=op(1,sample,weight)
            segments.append(segment)
            _,sample=call(RANDOM,());point=POINTS+segment*12
            for j in range(3):
                a,b=read(m,point+4*j),read(m,point+12+4*j);put(m,buffers['local']+4*j,op(0,op(2,op(1,b,a),sample),a))
            matrix=read(m,owner+468)+576
            call(TRANSFORM,(buffers['local'],buffers['position'],matrix));call(TRANSFORM,(point,buffers['start'],matrix));call(TRANSFORM,(point+12,buffers['end'],matrix));call(TRANSFORM,(REFERENCES+segment*12,buffers['reference'],matrix))
            _,sample=call(RANDOM,())
            for j in range(3):
                a,b,d=read(m,buffers['reference']+4*j),read(m,buffers['end']+4*j),read(m,buffers['start']+4*j)
                put(m,buffers['direction']+4*j,op(1,op(0,op(2,op(1,a,b),sample),b),d))
            call(NORMALIZE,(buffers['direction'],buffers['direction'],0,0))
            t=read(m,EMITTERS+S8(m[STATE+17])*4);call(t,(EFFECT,*[buffers[k]for k in('position','start','end','reference','direction')]))
            put(m,STATE+8,op(1,read(m,STATE+8),fp.bits(1.)))
    else:
        while above():
            iterations+=1;assert iterations<=16;put(m,STATE+8,op(1,read(m,STATE+8),fp.bits(1.)))
    if S8(m[STATE+16])!=-1:call(read(m,UPDATES+S8(m[STATE+16])*4),(EFFECT,))
    return m,observations,events,csr,segments

class Machine(FactoryOracle):
    def __init__(self,words,c,raw=False):
        self.c=c;self.raw=raw;initial=fixture(c)
        super().__init__(words,initial,c,entry=p.ENTRY,s=p.SYMBOLS,arguments=(EFFECT,))
        self.initial=dict(self.memory);self.fcsr=initial_csr(c);self.condition=bool(self.fcsr&0x800000);self.before_f=self.f[:];self.observations=[];self.fp_events=[];self.counts=Counter()
        base=home(c)-200;self.buffers={k:base+(124 if raw else 120)+i*12 for i,k in enumerate(KEYS)}
    def execute(self,w):
        op,fmt,ft,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and fmt==16 and fn in(0,1,2,60):
            a,b=self.f[fs],self.f[ft];self.fp_events.append((fn,a,b,self.fcsr&3));v,self.fcsr=fp.calc(fn,a,b,self.fcsr)
            if fn==60:self.condition=bool(v)
            else:self.f[fd]=v
        else:super().execute(w)
        self.r[0]=0
    def record_call(self,t):
        assert t in ARITY,hex(t);a=tuple(map(U,self.arguments(ARITY[t])));self.calls.append((t,a));self.events.append(('CALL',t,a));self.observations.append(observe(self.memory,self.c,t,a,self.buffers,self.fcsr));self.counts[t]+=1
    def hook(self,t):
        a=self.calls[-1][1];value,floating,self.fcsr=effect(self.memory,self.c,t,a,len(self.calls),self.counts,self.buffers,self.fcsr)
        for i in range(max(4,ARITY[t])):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+i for i in range(20)];self.f[0]=floating;self.r[2]=value;self.hi,self.lo=0xA5000010,0xA5000011;self.condition=bool(self.fcsr&0x800000)
    def verify(self):
        m,obs,events,csr,segments=reference(self.initial,self.c)
        assert self.observations==obs,(self.c,'provider observations',next((j for j,(a,b)in enumerate(zip(self.observations,obs))if a!=b),None))
        assert public(m,self.c)==public(self.memory,self.c)and self.fcsr==csr,(self.c,'final state/FP status')
        assert self.r[29]==home(self.c)and self.r[16:24]==self.before[16:24]and self.r[28:]==self.before[28:]and self.f[20:]==self.before_f[20:],(self.c,'saved state')
        return segments

def corpus():
    phases=(0x80000000,0,fp.bits(-.5),fp.bits(.5),fp.bits(1.),0x3f800001,fp.bits(2.),fp.bits(4.5))
    for i in range(512):
        yield Case(seed=i,phase=i%2*8,rm=i//2%4,mutation=i,active=0 if i%17==0 else 1,identity=0 if i%19==0 else 1,matrix=0 if i%11==0 else 1,emit=-1 if i%7==0 else i%2,update=0 if i%3==0 else -1,initial_phase=phases[i%8],rate=0 if i%4 else fp.bits(.001),time=fp.bits((.5,1.,2.,-1.)[i//8%4]))

def main():
    label=sys.argv[1]if len(sys.argv)>1 else'candidate-v3';output=sys.argv[2]if len(sys.argv)>2 else'semantic-screen-v1.json';assert not(p.O/output).exists()
    fp.main();blob,refs=p.payload(p.O/(label+'-make/src/game/generated_1368C0.c.o.compact'),p.FN);programs=(struct.unpack('>211I',(p.O/'original-target.bin').read_bytes()),tuple(p.bound_blob(blob,refs,p.SYMBOLS)));seen=[set(),set()];segments=set();count=0;changed=[]
    for c in corpus():
        pair=[]
        for i,words in enumerate(programs):
            q=Machine(words,c,raw=i==1).run();segments.update(q.verify());seen[i]|={pc-p.ENTRY for pc in q.visits if p.ENTRY<=pc<p.ENTRY+4*len(words)};pair.append(q)
        a,b=pair;assert(a.observations,a.fcsr,public(a.memory,c))==(b.observations,b.fcsr,public(b.memory,c)),(c,'raw vs original');assert [e for e in a.trace if not home(c)-2048<=e[1]<home(c)+256]==[e for e in b.trace if not home(c)-2048<=e[1]<home(c)+256],(c,'ordered public accesses');count+=1
        if any(x[0][0]in(EMIT0,EMIT1)for x in a.observations)and c.mutation:changed.append(c.mutation)
    controls=[]
    c=Case(initial_phase=fp.bits(1.),rate=0,emit=-1)
    try:reference(fixture(c),c,wrong='ge')
    except AssertionError:controls.append('greater-or-equal wrongly loops at equality')
    else:
        assert public(reference(fixture(c),c)[0],c)!=public(reference(fixture(c),c,wrong='ge')[0],c);controls.append('greater-or-equal wrongly subtracts at equality')
    assert segments==set(range(6)),segments
    row=dict(function=p.FN,candidate=label,source_sha256=p.sha(p.O/(label+'-source.c')),raw_object_sha256=p.sha(p.O/(label+'-make/src/game/generated_1368C0.c.o.compact')),cases=count,executions=count*2,original_words=211,raw_words=210,frame=200,original_reachable_words=len(seen[0]),raw_reachable_words=len(seen[1]),weighted_segments=sorted(segments),rounding_modes=4,stack_phases=2,ordered_public_accesses_equal=True,provider_arguments_and_named_buffer_values_equal=True,live_owner_pointer_matrix_table_phase_and_callback_mutations=True,masked_FP_status_at_provider_boundaries_and_return_equal=True,callee_saved_GPR_and_FPR_preserved=True,effective_controls=controls,bounded_providers_only=True,full_retail_helpers_native32_caller_fault_rebase_proof_and_linked_image_pending=True,byte_exact=False,source_installed=False,matching_credit=0)
    (p.O/output).write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
