"""Independent weighted matrix-emitter semantics, including live retained private objects."""
from tools.experiments.game_owner_matrix_emitter_15109fb8_match import *
from dataclasses import dataclass,replace
from collections import Counter
from tools.tests import game_owner_matrix_emitter_15109fb8_fp as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
U=lambda x:x&0xffffffff
S8=lambda x:((x&255)^128)-128
EFFECT,OWNER,OTHER,MARK,PRIVATE=0x200000,0x210000,0x220000,0x240000,0x300000
STATE=EFFECT+40
WEIGHTS,TOTAL,POINTS,REFERENCES,TIME,EMITTERS,UPDATES=(SYMBOLS[n] for n in ('D_800A2504','D_800A251C','D_800A2568','D_800A25BC','D_800BE9A4','D_80088C64','D_80088C60'))
RANDOM,BUILD,TRANSFORM,NORMALIZE=(SYMBOLS[n] for n in ('func_150ADA68','func_1511490C','func_150A7960','func_15145128'))
EMIT0,EMIT1=SYMBOLS['func_15109848'],SYMBOLS['func_15109C20'];UPDATE=0x19f00000
ARITY={RANDOM:0,BUILD:2,TRANSFORM:7,NORMALIZE:4,EMIT0:6,EMIT1:6,UPDATE:1}
KEYS=('matrix','direction','reference','end','start','position')
OFFSETS=dict(matrix=0xcc,direction=0x90,reference=0x9c,end=0xa8,start=0xb4,position=0xc0)
VIRTUAL={k:PRIVATE+(0 if k=='matrix' else 64+16*(i-1)) for i,k in enumerate(KEYS)}
GEOMETRY=bytes.fromhex(MANIFEST['geometry_hex'])

@dataclass(frozen=True)
class Case:
    seed:int=0;phase:int=0;rm:int=0;mutation:int=0;emit:int=0;update:int=-1
    initial_phase:int=0x40400000;rate:int=0;time:int=0x3f000000

def corpus():
    phases=(0x80000000,0,fp.bits(-.5),fp.bits(.5),fp.bits(1.),0x3f800001,fp.bits(2.),fp.bits(4.5))
    for seed in range(256):
        for phase in (0,8):
            yield Case(seed,phase,seed//2%4,seed|((seed&1)<<8),-1 if seed%7==0 else seed%2,
                       0 if seed%3==0 else -1,phases[seed%8],fp.bits(.001) if seed%4==0 else 0,
                       fp.bits((.5,1.,2.,-1.)[seed//8%4]))

def home(c):return STACK+c.phase
def initial_csr(c):return c.rm|((c.seed&3)<<2)|((c.seed&8)<<20)
def provider_csr(c,n):return ((c.rm+n)&3) if c.mutation&64 else c.rm
def public(m,c):return {a:b for a,b in m.items() if not(home(c)-2048<=a<home(c)+512 or PRIVATE<=a<PRIVATE+256)}
def vector(m,p):return tuple(read(m,p+4*j) for j in range(3))
def write_vector(m,p,v):
    for j,w in enumerate(v):put(m,p+4*j,w)

def fixture(c):
    m={home(c)+i:(i*17+c.seed*13+165)&255 for i in range(-2048,512)}
    for a,n in ((EFFECT-16,128),(OWNER-16,96),(OTHER-16,96),(MARK,16),(WEIGHTS,264),(TIME,4),(UPDATES,12)):
        m.update({a+i:(i*29+c.seed*11+90)&255 for i in range(n)})
    for i,b in enumerate(GEOMETRY):m[WEIGHTS+i]=b
    put(m,STATE,OWNER);put(m,STATE+4,c.initial_phase);put(m,STATE+8,c.rate)
    m[STATE+12]=c.update&255;m[STATE+13]=c.emit&255
    m[OWNER+59]=0x87;m[OTHER+59]=0x88
    put(m,EFFECT+14,123,2);put(m,TIME,c.time);put(m,MARK,0);put(m,MARK+4,0)
    for a,t in ((UPDATES,UPDATE),(EMITTERS,EMIT0),(EMITTERS+4,EMIT1)):put(m,a,t)
    assert len(public(m,c))==616
    return m

def buffers(base):return dict({k:base+OFFSETS[k] for k in KEYS},defined=set())

def canonical(t,args,buf):
    indices=() if t==RANDOM else (0,1) if t==BUILD else (0,4,5,6) if t==TRANSFORM else range(len(args))
    out=list(args)
    for i in indices:
        for k in KEYS:
            n=64 if k=='matrix' else 12
            if buf[k]<=out[i]<buf[k]+n:
                out[i]=VIRTUAL[k]+out[i]-buf[k];break
    return t,tuple(out)

def retained(m,buf):
    values=[];mask=0
    for i,k in enumerate(KEYS):
        n=16 if k=='matrix' else 3
        if k in buf['defined']:
            mask|=1<<i;values.extend(read(m,buf[k]+4*j) for j in range(n))
        else:values.extend([0]*n)
    assert len(values)==31
    return mask,tuple(values)

def observe(m,c,t,args,buf,csr):
    if t==NORMALIZE:buf['defined'].add('direction')
    mask,values=retained(m,buf)
    return canonical(t,args,buf),mask,values,public(m,c),csr

def effects(m,c,t,a,n,counts,buf,csr):
    put(m,MARK,n)
    if c.mutation&1 and n==1:put(m,STATE,OTHER)
    if c.mutation&2 and t==BUILD and counts[t]==1:m[OWNER+59]^=3
    if c.mutation&4 and t==TRANSFORM and counts[t]==1:
        for i in range(7):put(m,POINTS+12*i+4,fp.bits((i-3)*4.5))
    if c.mutation&8 and t==RANDOM and counts[t]==1:
        put(m,TOTAL,0x43afee94-1);put(m,WEIGHTS,0x430a4b0a+1)
    if c.mutation&16 and t==TRANSFORM and counts[t]==2:
        put(m,buf['position']+4,fp.bits(-7.25));put(m,buf['matrix']+12,fp.bits(7.5))
    if c.mutation&32 and t in (EMIT0,EMIT1):m[STATE+13]^=1
    if c.mutation&128 and t in (EMIT0,EMIT1) and counts[EMIT0]+counts[EMIT1]==1:put(m,STATE+4,fp.bits(2.))
    if c.mutation&256 and t==NORMALIZE:m[STATE+12]=0
    result=0xb1000000+n;floating=0xa5000000
    if t==BUILD:
        assert a[0]==buf['matrix'] and a[1] in (OWNER,OTHER)
        identity=m[a[1]+59]
        for i in range(16):put(m,a[0]+4*i,fp.bits((1. if i//4==i%4 else 0.)+(i+(identity&7))/64.))
        put(m,a[0]+48,fp.bits(identity/8.));put(m,a[0]+52,fp.bits(c.seed/32.));put(m,a[0]+56,fp.bits(-identity/16.));put(m,a[0]+60,fp.bits(1.))
        buf['defined'].add('matrix')
    elif t==RANDOM:floating=fp.bits(((c.seed*13+(counts[t]-1)*19)%64)/64.)
    elif t==TRANSFORM:
        assert a[0]==buf['matrix']
        slot=('position','start','end','reference')[(counts[t]-1)%4]
        assert a[4:]==tuple(buf[slot]+4*j for j in range(3))
        def calc(fn,x,y):return fp.calc(fn,x,y,csr)[0]
        out=[]
        for j in range(3):
            v=calc(2,a[1],read(m,a[0]+4*j))
            v=calc(0,v,calc(2,a[2],read(m,a[0]+16+4*j)))
            v=calc(0,v,calc(2,a[3],read(m,a[0]+32+4*j)))
            out.append(calc(0,v,read(m,a[0]+48+4*j)))
        for p,v in zip(a[4:],out):put(m,p,v)
        buf['defined'].add(slot)
    elif t==NORMALIZE:
        assert a==(buf['direction'],buf['direction'],0,0)
        write_vector(m,a[1],(w^0x80000000 for w in vector(m,a[0])));result=1
    elif t==UPDATE and buf['defined']:
        _,values=retained(m,buf);put(m,MARK+4,sum(values)&0xffffffff)
    return U(result),floating,provider_csr(c,n)

def reference(initial,c,wrong=None):
    m=dict(initial);buf=dict(VIRTUAL,defined=set());obs=[];counts=Counter();csr=initial_csr(c);segments=[]
    def op(fn,a,b=0):
        nonlocal csr
        value,csr=fp.calc(fn,a,b,csr);return value
    def call(t,args):
        nonlocal csr
        args=tuple(map(U,args));obs.append(observe(m,c,t,args,buf,csr));counts[t]+=1
        a,b,csr=effects(m,c,t,args,len(obs),counts,buf,csr);return a,b
    owner=read(m,STATE);captured_emit=S8(m[STATE+13])
    value=op(2,read(m,STATE+8),read(m,TOTAL));value=op(2,value,read(m,TIME));value=op(0,read(m,STATE+4),value);put(m,STATE+4,value)
    def above():return bool(op(60,fp.bits(1.),read(m,STATE+4))) if wrong!='threshold' else not bool(op(60,read(m,STATE+4),fp.bits(1.)))
    loops=0
    if S8(m[STATE+13])!=-1:
        while above():
            loops+=1;assert loops<=16,(c,'unbounded fixture')
            if wrong!='cached-matrix' or loops==1:call(BUILD,(buf['matrix'],owner if wrong=='cached-owner' else read(m,STATE)))
            _,sample=call(RANDOM,());remaining=op(2,read(m,TOTAL),sample);segment=0
            while op(60,read(m,WEIGHTS+4*segment),remaining):
                remaining=op(1,remaining,read(m,WEIGHTS+4*segment));segment+=1;assert segment<=5
            segments.append(segment)
            _,sample=call(RANDOM,());point=POINTS+12*((segment+1)%6 if wrong=='point' else segment)
            coords=[]
            for j in range(3):
                a,b=read(m,point+4*j),read(m,point+12+4*j)
                coords.append(op(0,op(2,op(1,b,a),sample),a))
            call(TRANSFORM,(buf['matrix'],*coords,*[buf['position']+4*j for j in range(3)]))
            for key,p in (('start',point),('end',point+12),('reference',REFERENCES+12*segment)):
                call(TRANSFORM,(buf['matrix'],*vector(m,p),*[buf[key]+4*j for j in range(3)]))
            _,sample=call(RANDOM,())
            for j in range(3):
                a,b,d=read(m,buf['reference']+4*j),read(m,buf['end']+4*j),read(m,buf['start']+4*j)
                put(m,buf['direction']+4*j,op(1,op(0,op(2,op(1,a,b),sample),b),d))
            call(NORMALIZE,(buf['direction'],buf['direction'],0,0))
            emit=captured_emit if wrong=='cached-callback' else S8(m[STATE+13])
            keys=('position','end','start','reference','direction') if wrong=='arguments' else ('position','start','end','reference','direction')
            call(read(m,EMITTERS+4*emit),(EFFECT,*[buf[k] for k in keys]))
            put(m,STATE+4,op(1,read(m,STATE+4),fp.bits(1.)))
    else:
        while above():
            loops+=1;assert loops<=16;put(m,STATE+4,op(1,read(m,STATE+4),fp.bits(1.)))
    if S8(m[STATE+12])!=-1:call(read(m,UPDATES+4*S8(m[STATE+12])),(EFFECT,))
    return m,obs,csr,segments

class Machine(FactoryOracle):
    def __init__(self,words,c):
        super().__init__(words,fixture(c),c,entry=ENTRY,s=SYMBOLS,arguments=(EFFECT,))
        self.c=c;self.fcsr=initial_csr(c);self.condition=bool(self.fcsr&0x800000)
        self.initial=dict(self.memory);self.before_f=self.f[:];self.counts=Counter();self.observations=[]
        self.buffers=buffers(home(c)-272)
    def execute(self,w):
        op,fmt,ft,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and fmt==16 and fn in (0,1,2,60):
            value,self.fcsr=fp.calc(fn,self.f[fs],self.f[ft],self.fcsr)
            if fn==60:self.condition=bool(value)
            else:self.f[fd]=value
        elif op==17 and fmt==0:self.r[ft]=self.f[fs]
        else:super().execute(w)
        self.r[0]=0
    def record_call(self,t):
        assert t in ARITY,hex(t)
        a=tuple(map(U,self.arguments(ARITY[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
        self.observations.append(observe(self.memory,self.c,t,a,self.buffers,self.fcsr));self.counts[t]+=1
    def hook(self,t):
        a=self.calls[-1][1]
        result,floating,self.fcsr=effects(self.memory,self.c,t,a,len(self.calls),self.counts,self.buffers,self.fcsr)
        for i in range(max(4,ARITY[t])):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
        self.f[:20]=[0xa5000000+i for i in range(20)];self.f[0]=floating;self.r[2]=result
        self.hi,self.lo=0xa5000010,0xa5000011;self.condition=bool(self.fcsr&0x800000)
    def verify(self):
        want,obs,csr,segments=reference(self.initial,self.c)
        assert self.observations==obs,(self.c,'observations',next((i for i,(a,b) in enumerate(zip(self.observations,obs)) if a!=b),None))
        assert public(self.memory,self.c)==public(want,self.c) and self.fcsr==csr,(self.c,'final public/FP')
        assert self.r[29]==home(self.c) and self.r[16:24]==self.before[16:24] and self.r[28:]==self.before[28:]
        assert self.f[20:]==self.before_f[20:]
        return segments

def main():
    original=struct.unpack('>227I',(O/'original-target.bin').read_bytes())
    b,r=payload(O/'selected-owner-v11.o',FN);raw=tuple(bound_blob(b,r,SYMBOLS))
    b,r=payload(O/'selected-v13-generated.o',FN);padded=tuple(bound_blob(b,r,SYMBOLS));assert padded==original
    cases=list(corpus())+[Case(seed=8,phase=p,rm=rm,initial_phase=0x7fc12345,rate=0,emit=-1) for p in (0,8) for rm in range(4)]
    seen=[set(),set(),set()];segments=set();count=0;controls=set()
    for c in cases:
        qs=[]
        for i,words in enumerate((original,raw,padded)):
            q=Machine(words,c).run();segments.update(q.verify());qs.append(q)
            seen[i].update(pc-ENTRY for pc in q.visits if ENTRY<=pc<ENTRY+908)
        def state(q):return q.memory,q.r,q.f,q.hi,q.lo,q.fcsr,q.condition,q.calls,q.observations,q.trace
        assert state(qs[0])==state(qs[1])==state(qs[2]),(c,'complete raw/padded state')
        if c.initial_phase!=0x7fc12345:
            baseline=reference(qs[0].initial,c)
            for wrong in ('threshold','cached-owner','cached-matrix','point','cached-callback','arguments'):
                if wrong not in controls and reference(qs[0].initial,c,wrong)!=baseline:controls.add(wrong)
        count+=1
    assert all(s==set(range(0,908,4)) for s in seen) and segments==set(range(6)) and len(controls)==6
    row=dict(function=FN,cases=count,executions=count*3,all_227_words_reached=True,all_six_weighted_segments=True,
             full_return_memory_GPR_FPR_HILO_FP_state_calls_and_root_accesses_equal=True,
             independent_semantic_contract=True,retained_matrix_and_five_vectors_observed_at_every_helper=True,
             all_rounding_modes_two_stack_phases_live_owner_table_matrix_phase_and_callback_changes=True,
             quiet_NaN_phase_skips_guest_only=True,effective_contract_controls=sorted(controls),
             bounded_providers_only=True,source_installed=False,matching_credit=0)
    (O/'guest-qualification-v14.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
