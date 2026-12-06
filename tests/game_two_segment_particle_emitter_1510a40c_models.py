"""Independent two-segment emission contract, escaped private objects and exact guest streams."""
from tools.experiments.game_two_segment_particle_emitter_1510a40c_match import *
from dataclasses import dataclass,replace
from collections import Counter
from tools.tests import game_two_segment_particle_emitter_1510a40c_fp as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read

U=lambda x:x&0xffffffff
EFFECT,OWNER,OTHER,MATRIX,MARK,OUTPUT,PRIVATE=0x200000,0x210000,0x220000,0x230000,0x240000,0x250000,0x300000
STATE=EFFECT+40;GEOMETRY=SYMBOLS['D_800A2604'];TIME=SYMBOLS['D_800BE9A4']
FRANDOM,IRANDOM,TRANSFORM,ALLOCATE,COPY=(SYMBOLS[n]for n in('func_150ADA68','func_150ADA20','func_15143134','func_15130374','memcpy'))
ARITY={FRANDOM:0,IRANDOM:0,TRANSFORM:3,ALLOCATE:5,COPY:3}
KEYS=('origin0','origin1','direction0','direction1','particle','extra');SIZES=(12,12,12,12,112,4)
OFFSETS=(0x128,0x134,0x110,0x11c,0x9c,0x98);VIRTUAL=dict(zip(KEYS,(PRIVATE,PRIVATE+12,PRIVATE+24,PRIVATE+36,PRIVATE+48,PRIVATE+160)))
UNWRITTEN=set(range(0x5c,0x60))|set(range(0x66,0x70))
PARTICLE_FIELDS=((0,4),(4,4),(8,2),(10,2),(12,4),(16,4),(30,2),(32,2),(34,2),*[(i,4)for i in range(36,92,4)])
OUT_FIELDS=tuple((p+a,n)for p in(0,192)for a,n in((0,4),*[(40+a,n)for a,n in PARTICLE_FIELDS],(168,4)))
REGIONS=((EFFECT-16,128,((30,2),(56,4),(64,4),(68,4),(72,4))),
         (OWNER-16,544,((16,4),(484,4))),(OTHER-16,544,((16,4),(484,4))),
         (MATRIX,1280,tuple((p+i,4)for p in(576,704)for i in range(0,24,4))),
         (OUTPUT,512,OUT_FIELDS),(MARK,16,((0,4),(4,4))),
         (GEOMETRY,148,tuple((i,4)for i in range(0,148,4))),(TIME,4,((0,4),)))
PUBLIC_BYTES=sum(n for _,n,_ in REGIONS);assert PUBLIC_BYTES==3176
GEOMETRY_BYTES=bytes.fromhex(MANIFEST['geometry_hex'])

@dataclass(frozen=True)
class Case:
    seed:int=0;phase:int=0;rm:int=0;mutation:int=0;active:int=1;identity:int=1;matrix:int=1
    initial_phase:int=0x40900000;base_rate:int=0;rate_range:int=0;time:int=0x3f000000

def corpus():
    phases=(0x80000000,0,fp.bits(-.5),fp.bits(.5),fp.bits(1.),0x3f800001,fp.bits(2.),fp.bits(4.5))
    base,spread=struct.unpack_from('>II',GEOMETRY_BYTES,128)
    for seed in range(256):
        for phase in(0,8):
            yield Case(seed,phase,seed//2%4,seed|((seed&1)<<8)|(((seed>>5)&1)<<9),0 if seed%17==0 else 1,0 if seed%19==0 else 1,0 if seed%11==0 else 1+int(seed%3==0),phases[seed%8],base if seed%32==31 else 0,spread if seed%32==31 else 0,fp.bits((.5,1.,2.,-1.,0.)[seed//8%5]))
    # Preserve the actual constructor defaults without simultaneously selecting
    # the adversarial rate-write mutation in the low-bit scenario matrix.
    for phase in(0,8):
        for rm in range(4):yield Case(seed=31,phase=phase,rm=rm,initial_phase=fp.bits(1.5),base_rate=base,rate_range=spread)

def home(c):return STACK+c.phase
def initial_csr(c):return c.rm|((c.seed&3)<<2)|((c.seed&8)<<20)
def provider_csr(c,n):return ((c.rm+n)&3)if c.mutation&64 else c.rm
def public(m,c):return {a:b for a,b in m.items()if not(home(c)-2048<=a<home(c)+512 or PRIVATE<=a<PRIVATE+512)}
def vector(m,p):return tuple(read(m,p+4*j)for j in range(3))
def write_vector(m,p,v):
    for i,x in enumerate(v):put(m,p+4*i,x)
def fixture(c):
    m={home(c)+i:(i*17+c.seed*13+165)&255 for i in range(-2048,512)}
    for a,n,_ in REGIONS:m.update({a+i:(i*29+c.seed*11+90)&255 for i in range(n)})
    for i,b in enumerate(GEOMETRY_BYTES):m[GEOMETRY+i]=b
    put(m,STATE,OWNER);m[STATE+4]=0x87;put(m,STATE+8,c.initial_phase);put(m,STATE+12,c.base_rate);put(m,STATE+16,c.rate_range)
    put(m,OWNER,c.active);m[OWNER+59]=0x87 if c.identity else 0x86;put(m,OWNER+468,0 if not c.matrix else MATRIX+128*(c.matrix-1))
    put(m,OTHER,1);m[OTHER+59]=0x88;put(m,OTHER+468,MATRIX+128)
    for base,coeff,translation in((MATRIX+576,(1.,1.5,-.5),(c.seed/32.,-.25,.5)),(MATRIX+704,(.5,-1.,2.),(1.25,c.seed/64.,-.75))):
        write_vector(m,base,map(fp.bits,coeff));write_vector(m,base+12,map(fp.bits,translation))
    put(m,EFFECT+14,123,2);put(m,TIME,c.time);put(m,MARK,0);put(m,MARK+4,0)
    assert len(public(m,c))==PUBLIC_BYTES;return m

def buffers(base=None):
    return dict(VIRTUAL if base is None else zip(KEYS,(base+i for i in OFFSETS)),escaped=set(),defined=set(),lastI=0)
def canonical(t,a,buf):
    indices=range(3)if t in(TRANSFORM,COPY)else(0,)if t==ALLOCATE else()
    out=list(a)
    for i in indices:
        for k,n in zip(KEYS,SIZES):
            if buf[k]<=out[i]<buf[k]+n:out[i]=VIRTUAL[k]+out[i]-buf[k];break
    return t,tuple(out)
def retained(m,buf):
    out=bytearray();escaped=defined=0
    for i,(k,n)in enumerate(zip(KEYS,SIZES)):
        if k in buf['escaped']:escaped|=1<<i
        if k in buf['escaped']and k in buf['defined']:
            defined|=1<<i;out.extend(0 if k=='particle'and j in UNWRITTEN else m[buf[k]+j]for j in range(n))
        else:out.extend(bytes(n))
    assert len(out)==164;return escaped,defined,bytes(out)
def observe(m,c,t,a,counts,buf,csr):
    if t==TRANSFORM:
        k=KEYS[counts[t]%4];assert a[1]==buf[k],(c,'Wrong transform output',a,k);buf['escaped'].add(k)
    elif t==ALLOCATE:
        assert a[0]==buf['particle']and a[1:3]==(1,4),a;buf['escaped'].add('particle');buf['defined'].add('particle')
    elif t==COPY:
        assert a[1:]==(buf['extra'],4),a;buf['escaped'].add('extra');buf['defined'].add('extra')
    return canonical(t,a,buf),*retained(m,buf),public(m,c),csr

def effects(m,c,t,a,n,counts,buf,csr):
    put(m,MARK,n);put(m,MARK+4,counts[IRANDOM]);result=floating=0
    if c.mutation&1 and n==1:put(m,STATE,OTHER)
    if c.mutation&2 and t==TRANSFORM and counts[t]==1:put(m,OWNER+468,MATRIX+128)
    if c.mutation&4 and t==TRANSFORM and counts[t]==1:put(m,GEOMETRY+16,fp.bits(-3.25))
    if c.mutation&8 and t==FRANDOM and counts[t]==1:
        put(m,STATE+12,fp.bits(.03125));put(m,STATE+16,fp.bits(.125));put(m,TIME,fp.bits(1.))
    if c.mutation&16 and t==ALLOCATE and counts[t]==1:
        put(m,buf['origin0']+8,fp.bits(-7.25));put(m,buf['direction1'],fp.bits(.875));put(m,buf['particle']+0x58,read(m,buf['particle']+0x58)^0x2000)
        m[EFFECT+1]^=0x83;m[EFFECT+12]^=0x85
    if c.mutation&32 and t==ALLOCATE and counts[t]==1:put(m,MATRIX+576,fp.bits(.25));put(m,GEOMETRY+144,fp.bits(.125))
    if c.mutation&128 and t==ALLOCATE and counts[t]==1:put(m,STATE+8,fp.bits(1.5))
    if c.mutation&256 and t==ALLOCATE and counts[t]==2 and 'extra'in buf['escaped']:put(m,buf['extra'],fp.bits(-.25))
    if c.mutation&512 and t==TRANSFORM and counts[t]==4:put(m,STATE+8,fp.bits(.5))
    def calc(fn,x,y):
        nonlocal csr
        v,csr=fp.calc(fn,x,y,csr);return v
    if t==FRANDOM:floating=fp.bits(((c.seed*13+(counts[t]-1)*19)%64)/64.)
    elif t==IRANDOM:result=U(c.seed*0x9e3779b9+counts[t]*0x7f4a7c15);buf['lastI']=result
    elif t==TRANSFORM:
        assert MATRIX+576<=a[2]<=MATRIX+704 and(a[2]-MATRIX-576)%128==0
        point,coeff,translation=vector(m,a[0]),vector(m,a[2]),vector(m,a[2]+12)
        write_vector(m,a[1],(calc(0,calc(2,x,y),z)for x,y,z in zip(point,coeff,translation)))
        buf['defined'].add(KEYS[(counts[t]-1)%4])
    elif t==ALLOCATE:
        result=0 if(c.seed+counts[t])%5==0 else OUTPUT+192*(counts[t]&1)
        if result:
            put(m,result,0x51000000|counts[t])
            for i in range(112):
                if i not in UNWRITTEN:m[result+40+i]=m[a[0]+i]
    elif t==COPY:
        data=bytes(m[a[1]+i]for i in range(a[2]));m.update({a[0]+i:b for i,b in enumerate(data)});result=a[0]
    return U(result),floating,provider_csr(c,n)

def initialize_particle(m,p,scale):
    for at,value,n in((0,0x200005,4),(4,0,4),(8,0xe03,2),(12,0,4),(16,0,4),(28,255,1),(29,0x29,1),(30,25,2),(32,10,2),(34,25,2),(36,scale,4),(84,0,4),(88,0xce05,4)):
        put(m,p+at,value,n)
    for at,values in((20,(221,211,205,255)),(24,(87,85,90,255)),(96,(3,3,16,255,255,0))):
        for j,v in enumerate(values):m[p+at+j]=v
    write_vector(m,p+60,(0,0,0))

def reference(initial,c,wrong=None):
    m=dict(initial);buf=buffers();obs=[];counts=Counter();csr=initial_csr(c);sides=[]
    def op(fn,a,b=0):
        nonlocal csr
        v,csr=fp.calc(fn,a,b,csr);return v
    def call(t,args):
        nonlocal csr
        a=tuple(map(U,args));obs.append(observe(m,c,t,a,counts,buf,csr));counts[t]+=1
        x,y,csr=effects(m,c,t,a,len(obs),counts,buf,csr);return x,y
    owner=read(m,STATE);identity=m[STATE+4]if wrong!='signed-identity'else((m[STATE+4]^128)-128)
    if read(m,owner)==0 or identity!=m[owner+59]:put(m,EFFECT+14,65535,2);return m,obs,csr,sides
    _,sample=call(FRANDOM,());delta=op(0,read(m,STATE+12),op(2,sample,read(m,STATE+16)));delta=op(2,delta,read(m,TIME));put(m,STATE+8,op(0,read(m,STATE+8),delta))
    def above():return not bool(op(60,read(m,STATE+8),fp.bits(1.)))if wrong=='threshold'else bool(op(60,fp.bits(1.),read(m,STATE+8)))
    if above():
        matrix=read(m,(read(m,STATE)if wrong=='live-owner'else owner)+468)
        if matrix:
            matrix+=576
            def transforms():
                for i,k in enumerate(KEYS[:4]):call(TRANSFORM,(GEOMETRY+12*i,buf[k],matrix))
                # Preserve the measured FP operation order for full guest FCSR,
                # separately from the value-level vector subtraction contract.
                for side,j in((0,0),(0,1),(0,2),(1,2),(1,0),(1,1)):
                    p=buf['direction'+str(side)]+4*j;q=buf['origin'+str(side)]+4*j;put(m,p,op(1,read(m,p),read(m,q)))
            transforms();extra=read(m,GEOMETRY+136)
            if wrong=='extra':extra=op(0,extra,fp.bits(1.))
            put(m,buf['extra'],extra);scale=read(m,GEOMETRY+140);speed_scale=read(m,GEOMETRY+144);initialize_particle(m,buf['particle'],scale)
            loops=0
            while True:
                if wrong=='first-iteration'and loops==0 and not above():break
                if wrong=='rebuild'and loops:transforms()
                loops+=1;assert loops<=16,(c,'unbounded fixture')
                word,_=call(IRANDOM,());p=buf['particle'];flags=read(m,p+88);put(m,p+88,flags|64 if word&1 else flags&~64)
                word,_=call(IRANDOM,());flags=read(m,p+88);put(m,p+88,flags|128 if word&1 else flags&~128)
                word,_=call(IRANDOM,());side=int(word!=0)if wrong=='side'else word&1;sides.append(side)
                _,sample=call(FRANDOM,());speed=op(2,op(0,op(2,sample,fp.bits(203.)),fp.bits(96.)),speed_scale)
                word,_=call(IRANDOM,());put(m,p+10,(word&15)+20,2)
                _,sample=call(FRANDOM,());extent=op(0,op(2,sample,fp.bits(60.)),fp.bits(60.));put(m,p+40,extent);put(m,p+44,extent)
                write_vector(m,p+48,vector(m,buf['origin'+str(side)]))
                write_vector(m,p+72,(op(2,x,speed)for x in vector(m,buf['direction'+str(side)])))
                prior=read(m,STATE+8);created,_=call(ALLOCATE,(p,1,4,m[EFFECT+12],m[EFFECT+1]))
                if created:call(COPY,(created+168,buf['extra'],4))
                put(m,STATE+8,op(1,prior if wrong=='cached-phase'else read(m,STATE+8),fp.bits(1.)))
                if not above():break
            return m,obs,csr,sides
    loops=0
    while above():
        loops+=1;assert loops<=16;put(m,STATE+8,op(1,read(m,STATE+8),fp.bits(1.)))
    return m,obs,csr,sides

class Machine(FactoryOracle):
    def __init__(self,words,c):
        super().__init__(words,fixture(c),c,entry=ENTRY,s=SYMBOLS,arguments=(EFFECT,))
        self.c=c;self.fcsr=initial_csr(c);self.condition=bool(self.fcsr&0x800000);self.initial=dict(self.memory);self.before_f=self.f[:]
        self.counts=Counter();self.observations=[];self.entry_states=[];self.buffers=buffers(home(c)-328)
    def execute(self,w):
        op,fmt,ft,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and fmt==16 and fn in(0,1,2,60):
            v,self.fcsr=fp.calc(fn,self.f[fs],self.f[ft],self.fcsr)
            if fn==60:self.condition=bool(v)
            else:self.f[fd]=v
        elif op==17 and fmt==0:self.r[ft]=self.f[fs]
        elif op==0 and fn==43:self.r[fs]=int(U(self.r[fmt])<U(self.r[ft]))
        else:super().execute(w)
        self.r[0]=0
    def record_call(self,t):
        assert t in ARITY,hex(t);a=tuple(map(U,self.arguments(ARITY[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
        if t==FRANDOM and self.counts[IRANDOM]%4==3:assert self.r[16]==(self.buffers['lastI']&1),(self.c,'Selector S0 at actual helper entry')
        self.entry_states.append((t,tuple(self.r),tuple(self.f),self.hi,self.lo,self.fcsr,self.condition,dict(self.memory)))
        self.observations.append(observe(self.memory,self.c,t,a,self.counts,self.buffers,self.fcsr));self.counts[t]+=1
    def hook(self,t):
        a=self.calls[-1][1];result,floating,self.fcsr=effects(self.memory,self.c,t,a,len(self.calls),self.counts,self.buffers,self.fcsr)
        for i in range(max(4,ARITY[t])):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
        self.f[:20]=[0xa5000000+i for i in range(20)];self.f[0]=floating;self.r[2]=result;self.hi,self.lo=0xa5000010,0xa5000011;self.condition=bool(self.fcsr&0x800000)
    def verify(self):
        m,obs,csr,sides=reference(self.initial,self.c)
        assert self.observations==obs,(self.c,'observations',next((i for i,(a,b)in enumerate(zip(self.observations,obs))if a!=b),None),len(self.observations),len(obs))
        assert public(self.memory,self.c)==public(m,self.c),(self.c,'public')
        assert self.fcsr==csr,(self.c,'FCSR',hex(self.fcsr),hex(csr))
        assert self.r[29]==home(self.c)and self.r[16:24]==self.before[16:24]and self.r[28:]==self.before[28:]and self.f[20:]==self.before_f[20:]
        return sides

def main():
    original=struct.unpack('>281I',(O/'original-target.bin').read_bytes());b,r=payload(O/'selected-owner-v16.o',FN);raw=tuple(bound_blob(b,r,SYMBOLS));b,r=payload(O/'selected-v17-generated.o',FN);padded=tuple(bound_blob(b,r,SYMBOLS));assert padded==original
    cases=list(corpus())+[Case(seed=8,phase=p,rm=rm,initial_phase=0x7fc12345)for p in(0,8)for rm in range(4)]
    seen=[set(),set(),set()];sides=set();controls=set();null_count=0
    for c in cases:
        qs=[]
        for i,words in enumerate((original,raw,padded)):
            q=Machine(words,c).run();sides.update(q.verify());qs.append(q);seen[i].update(pc-ENTRY for pc in q.visits if ENTRY<=pc<ENTRY+1124)
        a,b,z=qs
        def state(q):return q.memory,q.r,q.f,q.hi,q.lo,q.fcsr,q.condition,q.calls,q.observations,q.trace,q.entry_states
        assert state(a)==state(z),(c,'Actual padded full return/entry state')
        assert(a.memory,a.f,a.hi,a.lo,a.fcsr,a.condition,a.calls,a.observations,a.trace,a.entry_states)==(b.memory,b.f,b.hi,b.lo,b.fcsr,b.condition,b.calls,b.observations,b.trace,b.entry_states),(c,'Raw memory/FP/helper state')
        diff={i for i,(x,y)in enumerate(zip(a.r,b.r))if x!=y};null_gate=ENTRY+52*4 in a.visits and c.matrix==0
        assert diff==({5}if null_gate else set()),(c,'Unexpected raw GPR result',diff)
        if null_gate:assert b.r[5]==home(c)-32 and a.r[5]==0xa5000005;null_count+=1
        if c.initial_phase!=0x7fc12345:
            expected=reference(a.initial,c)
            for wrong in('threshold','live-owner','signed-identity','first-iteration','side','cached-phase','extra','rebuild'):
                if wrong not in controls and reference(a.initial,c,wrong)!=expected:controls.add(wrong)
    assert all(s==set(range(0,1124,4))for s in seen),(list(map(len,seen)),[sorted(set(range(0,1124,4))-s)for s in seen]);assert sides=={0,1}and len(controls)==8 and null_count>0,(sides,controls,null_count)
    row=dict(function=FN,cases=len(cases),executions=len(cases)*3,all_281_words_reached=True,both_segment_sides=True,all_return_memory_FPR_HILO_FP_accesses_and_calls_equal=True,complete_helper_entry_GPR_FPR_RAM_CSR_states_equal=True,raw_return_GPR_exception_only_A1_on_proved_null_matrix_path=True,null_matrix_A1_cases=null_count,actual_padded_all_GPR_return_state_literal_exact=True,callee_saved_registers_and_full_frame_preserved=True,escaped_vector_arrays_descriptor_and_extra_observed=True,only_unescaped_private_objects_and_14_unwritten_descriptor_bytes_masked_by_observer=True,uninitialized_private_RAM_still_compared_between_guest_streams=True,public_bytes=PUBLIC_BYTES,rounding_modes=4,stack_phases=2,quiet_NaN_phase_cases_guest_only=True,effective_contract_controls=sorted(controls),bounded_providers_only=True,source_installed=False,matching_credit=0)
    (O/'guest-qualification-v20.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
