"""Independent factory contract with full packets, opaque providers and FP state."""
from pathlib import Path
from dataclasses import dataclass
import itertools,json,struct,sys
from tools.experiments import game_matrix_trail_factory_15107c1c_match as p;from tools.tests import game_matrix_trail_factory_15107c1c_fp as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
ENTRY=p.ENTRY;U=lambda v:v&0xffffffff;S16=lambda v:((v&65535)^32768)-32768
MATRIX,DIRECTION,TRACE,FRACTION,ALLOC,COPY=tuple(p.SYMBOLS[n] for n in ('func_15107F54','func_15143794','func_15081690','func_15107AE0','func_15105CE0','memcpy'))
ARITY={MATRIX:4,DIRECTION:4,TRACE:15,FRACTION:4,ALLOC:4,COPY:3}
ACTOR,RECORD,EXTRA,ALT_EXTRA,COLOR,MARK=0x200000,0x210000,0x220000,0x230000,0x240000,0x250000
PACKET_UNWRITTEN=(3,53,54,55,77,78,79);LINK_UNWRITTEN=(5,6,7,21,22,23)
POINT=0x260000
@dataclass(frozen=True)
class Case:
    attachment:int=0x123456ff;input_address:int=POINT;
    model:int=1;hit:int=1;allocated:bool=True;heading:int=0x1234ffff;pitch:int=0x56788000;duration:int=0xffffffff
    pieces:int=4;width:int=0x42200000;spread:int=0x420c0000;minimum:int=0x1234fffe;maximum:int=0x56788000
    priority:int=0xabcdef91;context:int=0xcafe1234;alignment:int=0;seed:int=0;phase:int=0;mutation:int=0;rm:int=0
    point:tuple=(0x3fa00000,0xc0200000,0x40700000);origin:tuple=(0x3e800000,0x3f000000,0x3f400000)
    input_point:tuple=(0x3f400000,0xc0800000,0x40a00000)
    endpoint:tuple=(0x41180000,0xc0e00000,0x40000000)
    fractions:tuple=(0x3f800000,0x40000000,0x40400000,0x40800000,0x40a00000,0x40c00000)
    entry_csr:object=None
def home(c):return STACK+c.phase
def initial_csr(c):return c.entry_csr if c.entry_csr is not None else c.rm|((c.seed&3)<<2)|((c.seed&8)<<20)
def provider_csr(c,n):return(initial_csr(c)&0x800000)|((c.rm+n)&3)|((n&31)<<2)
def data(m,a,n):return bytes(m[a+j] for j in range(n))
def public(m,c):return{a:v for a,v in m.items() if not home(c)-2048<=a<home(c)+512}
def args(c):return tuple(map(U,(ACTOR,c.attachment,c.input_address,c.heading,c.pitch,c.duration,c.pieces,c.width,c.spread,c.minimum,c.maximum,COLOR+c.alignment,c.priority,c.context)))

def fixture(c):
    m={home(c)+j:(j*17+c.seed*13+165)&255 for j in range(-2048,512)}
    regions=((ACTOR-16,848),(RECORD-16,192),(EXTRA-16,64),(ALT_EXTRA-16,64),(COLOR-16,40),(MARK,32),(POINT-16,44))
    assert all(a+n<=home(c)-2048 or a>=home(c)+512 for a,n in regions)
    assert all(a+n<=b or b+k<=a for i,(a,n) in enumerate(regions) for b,k in regions[i+1:])
    for a,n in regions:m.update({a+j:(j*29+c.seed*11+90)&255 for j in range(n)})
    put(m,ACTOR+0x1d4,c.model);m[ACTOR+59]=(c.seed*3+7)&255;put(m,RECORD+96,EXTRA);put(m,MARK,0)
    for j,v in enumerate(c.input_point):put(m,POINT+4*j,v)
    for i,v in enumerate(args(c)[4:],4):put(m,home(c)+4*i,v)
    return m
def exposed(t,a):
    if t==MATRIX:return((a[2],12),(a[3],12))
    if t==DIRECTION:return((a[3],12),)
    if t==TRACE:return((a[7],100),)
    if t==FRACTION:return tuple((x,12) for x in a)
    if t==ALLOC:return((a[0],80),)
    assert t==COPY;return((a[1],a[2]),)
def observation(m,c,t,a,csr):return public(m,c),tuple(data(m,x,n) for x,n in exposed(t,a)),csr
def effect(m,c,t,a,n):
    put(m,MARK,read(m,MARK)+1)
    if c.mutation&1:
        m[ACTOR+59]=(n*23+c.seed)&255
        for j in range(8):m[COLOR+j]=(n*17+j*7+c.seed)&255
        put(m,ACTOR+0x1d4,(n^c.model)&1)
    if c.mutation&2:put(m,RECORD+96,ALT_EXTRA)
    if c.mutation&16:
        for j in range(3):put(m,c.input_address+4*j,fp.bits((n+j-3)/4))
    if t==MATRIX:
        for j,v in enumerate(c.point):put(m,a[3]+4*j,v)
    elif t==DIRECTION:
        for j,v in enumerate(c.origin):put(m,a[3]+4*j,v)
    elif t==TRACE:
        for j in range(100):m[a[7]+j]=(n*11+j*3+c.seed)&255
        for j,v in enumerate(c.endpoint):put(m,a[7]+8+4*j,v)
        m[a[7]+89]=c.hit&255
    elif t==FRACTION:
        for k,dst in enumerate(a[2:]):
            for j in range(3):put(m,dst+4*j,c.fractions[k*3+j])
        if c.mutation&4:
            for k,dst in enumerate(a[:2]):
                for j in range(3):put(m,dst+4*j,fp.bits((n+k+j-7)/4))
    elif t==ALLOC:
        for j,v in enumerate(data(m,a[0],80)):m[RECORD+16+j]=v
        if c.mutation&8:
            for j in range(80):m[a[0]+j]=(n*13+j*7)&255
        return RECORD if c.allocated else 0
    else:
        assert t==COPY and a[2]==24;blob=data(m,a[1],24)
        for j,v in enumerate(blob):m[a[0]+j]=v
        return a[0]
    return 0xb1000000+n
def reference(initial,c,h=None):
    h=home(c) if h is None else h;frame=h-296;m=dict(initial);calls=[];obs=[];events=[];csr=initial_csr(c)
    def call(t,a):
        nonlocal csr
        a=tuple(map(U,a));calls.append((t,a));obs.append(observation(m,c,t,a,csr));value=effect(m,c,t,a,len(calls));csr=provider_csr(c,len(calls));return value
    def op(fn,a,b):
        nonlocal csr
        events.append((fn,a,b,csr&3));value,csr=fp.calc(fn,a,b,csr);return value
    if read(m,ACTOR+468)==0:return m,calls,obs,events,csr,0
    put(m,frame+272,ACTOR);m[frame+276]=m[ACTOR+59]
    for j in range(12):m[frame+280+j]=m[c.input_address+j]
    m[frame+292]=c.attachment&255
    duration=S16(c.duration);put(m,frame+188,300 if duration==-1 else duration,2);m[frame+190]=int(duration!=-1);m[frame+240]=1
    for off,v in ((244,c.pieces),(248,c.width),(252,c.spread)):put(m,frame+off,v)
    put(m,frame+256,c.minimum,2);put(m,frame+258,c.maximum,2)
    for j in range(4):m[frame+260+j]=m[COLOR+c.alignment+j]
    m[frame+264]=3
    call(MATRIX,(ACTOR,c.attachment&255,c.input_address,frame+192))
    call(DIRECTION,(S16(c.heading),S16(c.pitch),0x3f800000,frame+76))
    point=tuple(read(m,frame+192+4*j) for j in range(3));direction=tuple(read(m,frame+76+4*j) for j in range(3))
    call(TRACE,(ACTOR,*point,*direction,frame+88,0x43960000,0,1,1,-1,0,0))
    if m[frame+177]==0:
        dx=op(2,direction[0],0x43960000);dy=op(2,direction[1],0x43960000)
        x=op(0,point[0],dx);y=op(0,point[1],dy);put(m,frame+228,x);put(m,frame+232,y)
        dz=op(2,direction[2],0x43960000);put(m,frame+236,op(0,point[2],dz))
    else:
        for j in range(3):put(m,frame+228+4*j,read(m,frame+96+4*j))
    call(FRACTION,(frame+192,frame+228,frame+204,frame+216))
    value=call(ALLOC,(frame+188,24,read(m,h+48)&255,read(m,h+52)))
    if value:call(COPY,(read(m,value+96),frame+272,24))
    return m,calls,obs,events,csr,value
class Machine(FactoryOracle):
    def __init__(self,words,c,raw=False,memory=None,entry=ENTRY,arguments=None,connected=None):
        super().__init__(words,fixture(c) if memory is None else memory,c,entry=entry,s=p.SYMBOLS,arguments=args(c) if arguments is None else arguments,connected=connected)
        self.c=c;self.raw=raw;self.fcsr=initial_csr(c);self.condition=bool(self.fcsr&0x800000);self.observations=[];self.fp_events=[];self.initial=dict(self.memory);self.before_f=self.f[:];self.provider_count=0
    def execute(self,w):
        op,rs,rt,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and rs==16 and fn in(0,1,2):
            a,b=self.f[fs],self.f[rt];self.fp_events.append((fn,a,b,self.fcsr&3));self.f[fd],self.fcsr=fp.calc(fn,a,b,self.fcsr)
        elif op in(34,38,42,46):
            prior=self.own_instruction;self.own_instruction=True;self.dispatched_word=w
            try:
                at=U(self.r[rs]+S16(w));k=at&3;n=4-k if op in(34,42)else k+1
                if op==34:self.r[rt]=U((self.get(at,n)<<((4-n)*8))|(self.r[rt]&((1<<((4-n)*8))-1)))
                elif op==38:self.r[rt]=U((self.r[rt]&~((1<<(n*8))-1))|self.get(at-n+1,n))
                elif op==42:self.put(at,self.r[rt]>>((4-n)*8),n)
                else:self.put(at-n+1,self.r[rt]&((1<<(n*8))-1),n)
            finally:self.own_instruction=prior
        else:super().execute(w)
        self.r[0]=0
    def record_call(self,t):
        assert t in ARITY,hex(t);a=tuple(map(U,self.arguments(ARITY[t])));self.calls.append((t,a));self.events.append(('CALL',t,a));self.observations.append(observation(self.memory,self.c,t,a,self.fcsr));self.provider_count+=1
    def hook(self,t):
        value=effect(self.memory,self.c,t,self.calls[-1][1],self.provider_count)
        for j in range(max(4,ARITY[t])):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j
        self.f[:20]=[0xa5000000+j for j in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(value)
        self.fcsr=provider_csr(self.c,self.provider_count);self.condition=bool(self.fcsr&0x800000)
    def verify(self):
        m,calls,obs,events,csr,value=reference(self.initial,self.c)
        assert self.calls==calls,(self.c,'calls',self.calls,calls)
        assert self.observations==obs,(self.c,'observations',next((j for j,(a,b)in enumerate(zip(self.observations,obs))if a!=b),None))
        assert public(self.memory,self.c)==public(m,self.c) and self.fp_events==events and self.fcsr==csr and self.r[2]==value,(self.c,'state/FP/return')
        assert self.r[29]==home(self.c) and self.r[16:24]==self.before[16:24] and self.r[28:]==self.before[28:] and self.f[20:]==self.before_f[20:],(self.c,'ABI')
def streams():
    result=[struct.unpack('>139I',(p.O/'original-target.bin').read_bytes())]
    for n in('selected-owner.o','selected-generated.o'):
        blob,refs=p.payload(p.O/n,p.FN);result.append(tuple(p.bound_blob(blob,refs,p.SYMBOLS)))
    return tuple(result)
def corpus():
    for i in range(256):
        yield Case(model=i%7!=0,hit=(0,1,255)[(i//3)%3],allocated=(i//11)%3!=0,heading=U(i*1234567),pitch=U(i*7654321),duration=(0xffffffff,0x12348000,0x56787fff,0,1,0xabcdffff)[i%6],minimum=U(i*321),maximum=U(i*753),pieces=U(i*31337),priority=U(i*21771),context=U(i*1297701),alignment=i%4,seed=i,phase=(i&1)*8,mutation=(i//5)%32,attachment=U(i*753151),rm=(i//7)%4)
    for model,hit,allocated,duration,alignment,phase in itertools.product((0,1),(0,1),(False,True),(-1,17),range(4),(0,8)):
        yield Case(model=model,hit=hit,allocated=allocated,duration=U(duration),alignment=alignment,phase=phase,seed=(duration+alignment)&255)
    for value,rm in itertools.product((0,0x80000000,1,0x80000001,0x7f7fffff,0xff7fffff,0x7f800000,0xff800000,0x7fc12345),range(4)):
        yield Case(point=(value,)*3,origin=(value,0,0x3f800000),rm=rm)
def main():
    fp.main();programs=streams();seen=[set(),set(),set()];count=0;outcomes=set();padding=set()
    for c in corpus():
        states=[]
        for side,w in enumerate(programs):q=Machine(w,c,raw=side==1).run();q.verify();states.append(q);seen[side]|={x for x in q.visits if ENTRY<=x<ENTRY+556}
        a,b,n=states
        assert(a.memory,a.r,a.f,a.hi,a.lo,a.fcsr,a.condition,a.trace,a.calls)==(n.memory,n.r,n.f,n.hi,n.lo,n.fcsr,n.condition,n.trace,n.calls)
        assert(a.memory,a.calls,a.observations,a.fp_events,a.fcsr,a.r[2])==(b.memory,b.calls,b.observations,b.fp_events,b.fcsr,b.r[2])
        outcomes.add(len(a.calls))
        for(t,_),obs in zip(a.calls,a.observations):
            if t==ALLOC:padding.add(tuple(obs[1][0][j] for j in PACKET_UNWRITTEN))
        count+=1
    assert seen[0]==seen[1]==seen[2] and outcomes=={0,5,6} and len(padding)>1
    dead=sorted((pc-ENTRY)//4 for pc in set(range(ENTRY,ENTRY+556,4))-seen[0])
    row=dict(cases=count,executions=count*3,original_and_raw_reachable_words=len(seen[0]),unreachable_original_words=dead,unreachable_raw_words=dead,all_four_color_alignments=True,all_four_rounding_modes=True,missing_model_hit_and_miss_allocation_failure_and_success=True,all_fourteen_input_and_fifteen_trace_words=True,full_80_packet_24_link_and_100_trace_bytes=True,arbitrary_unwritten_packet_variants=len(padding),opaque_public_and_exposed_packet_mutations=True,cached_actor_identity_and_point_and_live_extra_pointer=True,literal_memory_registers_FP_accesses_equal=True,independent_semantic_contract=True,hardware_gameplay_or_unmasked_FP_acceptance_claimed=False,source_installed=False,matching_credit=0)
    (p.O/'semantic-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
