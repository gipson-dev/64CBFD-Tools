"""Independent projected-position contract with complete buffers, hard-float calls and FP status."""
from pathlib import Path
from dataclasses import dataclass
import itertools,json,struct,sys
from tools.experiments import game_projected_position_15108e10_match as p;from tools.tests import game_projected_position_15108e10_fp as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
ENTRY=p.ENTRY;U=lambda n:n&0xffffffff
OWNER,MODEL,ALT_MODEL,TARGET,ALT_TARGET,MARK=0x200000,0x210000,0x220000,0x230000,0x240000,0x250000
SCALE=p.SYMBOLS['D_800A2494'];ROTATE,TRANSFORM,RAY=tuple(p.SYMBOLS[n]for n in('func_150A8050','func_150A7960','func_150AC9C0'))
ARITY={ROTATE:4,TRANSFORM:7,RAY:15}
@dataclass(frozen=True)
class Case:
    hit:int=1;mode:int=0;model:int=0;offset:int=0;seed:int=0;phase:int=0;mutation:int=0;rm:int=0;scale:int=0x3e20c49c;entry_csr:object=None
    matrix:tuple=tuple(fp.bits((j-7)/4)for j in range(16))
    projected:tuple=(0xc2f18000,0x41a30000,0x42228000)
    position:tuple=(0x471c40c0,0xc71c4040,0x46ffffc0)
    projected_after:tuple=(0x43a02000,0xc3204000,0x42808000)
    matrix_after:tuple=tuple(fp.bits((j+3)/8)for j in range(16))
def home(c):return STACK+c.phase
def captured(c):return(MODEL if c.model==0 else ALT_MODEL)+c.offset+0xf8
def initial_csr(c):return c.entry_csr if c.entry_csr is not None else c.rm|((c.seed&3)<<2)|((c.seed&8)<<20)
def provider_csr(c,n):return(initial_csr(c)&0x800000)|((c.rm+n)&3)|((n&31)<<2)
def data(m,a,n):return bytes(m[a+j]for j in range(n))
def public(m,c):return{a:v for a,v in m.items()if not home(c)-2048<=a<home(c)+512}
def args(c):return(OWNER,)
def fixture(c):
    m={home(c)+j:(j*17+c.seed*13+165)&255 for j in range(-2048,512)}
    regions=((OWNER-16,64),(MODEL-16,544),(ALT_MODEL-16,544),(TARGET-16,64),(ALT_TARGET-16,64),(MARK,32),(SCALE,4))
    assert all(a+n<=home(c)-2048 or a>=home(c)+512 for a,n in regions)
    assert all(a+n<=b or b+k<=a for i,(a,n)in enumerate(regions)for b,k in regions[i+1:])
    for a,n in regions:m.update({a+j:(j*29+c.seed*11+90)&255 for j in range(n)})
    put(m,OWNER+20,TARGET);put(m,OWNER+24,MODEL if c.model==0 else ALT_MODEL);m[OWNER+14]=0;m[OWNER+15]=8;put(m,OWNER+16,30,2)
    for b,base in enumerate((MODEL,ALT_MODEL)):
        put(m,base+80,c.offset)
        for off in(0,64):
            state=base+0xf8+off
            for j,v in enumerate((1.25+b+off/64,-2.5-b,3.,4.,20+b*10+off/8+(c.seed%7)/4)):put(m,state+4*j,fp.bits(v))
            m[state+32]=c.mode&255
    put(m,MARK,0);put(m,SCALE,c.scale);return m
def buffers(frame,t):
    if t==ROTATE:return((frame+112,64),)
    if t==TRANSFORM:return((frame+112,64),(frame+176,12))
    assert t==RAY;return((frame+112,64),(frame+176,12),(frame+88,12))
def observation(m,c,t,a,csr,frame):return public(m,c),tuple(data(m,x,n)for x,n in buffers(frame,t)),csr
def effect(m,c,t,a,n,frame):
    put(m,MARK,read(m,MARK)+1);state=captured(c)
    if c.mutation&1:put(m,OWNER+20,ALT_TARGET if n&1 else TARGET)
    if c.mutation&2:
        base=ALT_MODEL if n&1 else MODEL;put(m,OWNER+24,base);put(m,base+80,64 if n&1 else 0)
    if c.mutation&4:put(m,state+16,fp.bits((c.seed%11+n)/4));m[state+32]=(c.mode+n-3)&255
    if c.mutation&8:put(m,SCALE,fp.bits((n+c.seed%17+1)/8))
    if t==ROTATE:
        for j,v in enumerate(c.matrix):put(m,a[0]+4*j,v)
    elif t==TRANSFORM:
        for j,v in enumerate(c.projected):put(m,a[4+j],v)
        if c.mutation&32:
            for j,v in enumerate(c.matrix_after):put(m,frame+112+4*j,v)
    else:
        assert t==RAY
        for j,v in enumerate(c.position):put(m,a[8+j],v)
        if c.mutation&16:
            for j,v in enumerate(c.projected_after):put(m,frame+176+4*j,v)
        return U(c.hit)
    return 0xb1000000+n
def reference(initial,c,h=None):
    h=home(c)if h is None else h;frame=h-200;m=dict(initial);calls=[];obs=[];events=[];csr=initial_csr(c)
    model=read(m,OWNER+24);state=U(model+read(m,model+80)+0xf8)
    def call(t,a):
        nonlocal csr
        a=tuple(map(U,a));calls.append((t,a));obs.append(observation(m,c,t,a,csr,frame));v=effect(m,c,t,a,len(calls),frame);csr=provider_csr(c,len(calls));return v
    def op(fn,a,b=0):
        nonlocal csr
        events.append((fn,a,None if fn==13 else b,csr&3));v,csr=fp.calc(fn,a,b,csr);return v
    call(ROTATE,(frame+112,read(m,state),0,read(m,state+4)))
    scale=read(m,SCALE);put(m,frame+164,read(m,state+16))
    for j in(0,1,2,4,5,6,8,9,10):put(m,frame+112+4*j,op(2,read(m,frame+112+4*j),scale))
    call(TRANSFORM,(frame+112,0,0xc48a8000,0,frame+176,frame+180,frame+184))
    height=read(m,state+16);delta=op(1,read(m,frame+180),height)
    result=call(RAY,(0,height,0,read(m,frame+176),delta,read(m,frame+184),0,0,frame+88,frame+92,frame+96,0,0,0,0))
    if result==0:
        for j in range(12):m[frame+88+j]=m[frame+176+j]
    for j in range(3):
        v=op(13,read(m,frame+88+4*j));target=read(m,OWNER+20);put(m,target+14+2*j,v,2)
    target=read(m,OWNER+20);m[target+9]=int(m[state+32]==0)
    return m,calls,obs,events,csr,1

class Machine(FactoryOracle):
    def __init__(self,words,c,raw=False,memory=None,entry=ENTRY,arguments=None,connected=None):
        super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,s=p.SYMBOLS,arguments=args(c)if arguments is None else arguments,connected=connected)
        self.c=c;self.raw=raw;self.fcsr=initial_csr(c);self.condition=bool(self.fcsr&0x800000);self.observations=[];self.fp_events=[];self.initial=dict(self.memory);self.before_f=self.f[:];self.provider_count=0;self.frame=home(c)-200
    def execute(self,w):
        op,fmt,ft,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and fmt==16 and fn in(1,2,13):
            a,b=self.f[fs],0 if fn==13 else self.f[ft];self.fp_events.append((fn,a,None if fn==13 else b,self.fcsr&3));self.f[fd],self.fcsr=fp.calc(fn,a,b,self.fcsr)
        else:super().execute(w)
        self.r[0]=0
    def record_call(self,t):
        assert t in ARITY,hex(t)
        if t==RAY:a=(self.f[12],self.f[14],self.r[6],self.r[7])+tuple(read(self.memory,self.r[29]+4*j)for j in range(4,15))
        else:a=self.arguments(ARITY[t])
        a=tuple(map(U,a));self.calls.append((t,a));self.events.append(('CALL',t,a));self.observations.append(observation(self.memory,self.c,t,a,self.fcsr,self.frame));self.provider_count+=1
    def hook(self,t):
        value=effect(self.memory,self.c,t,self.calls[-1][1],self.provider_count,self.frame)
        for j in range(max(4,ARITY[t])):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j
        self.f[:20]=[0xa5000000+j for j in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(value)
        self.fcsr=provider_csr(self.c,self.provider_count);self.condition=bool(self.fcsr&0x800000)
    def verify(self):
        m,calls,obs,events,csr,value=reference(self.initial,self.c)
        assert self.calls==calls,(self.c,'arguments',self.calls,calls)
        assert self.observations==obs,(self.c,'call packets/public state')
        assert public(self.memory,self.c)==public(m,self.c)and self.fp_events==events and self.fcsr==csr and self.r[2]==value,(self.c,'public/FP/return')
        assert self.r[29]==home(self.c)and self.r[16:24]==self.before[16:24]and self.r[28:]==self.before[28:]and self.f[20:]==self.before_f[20:],(self.c,'saved state')
def streams():
    result=[struct.unpack('>123I',(p.O/'original-target.bin').read_bytes())]
    for n in('selected-owner.o','selected-generated.o'):
        blob,refs=p.payload(p.O/n,p.FN);result.append(tuple(p.bound_blob(blob,refs,p.SYMBOLS)))
    return tuple(result)
def corpus():
    for i in range(512):
        yield Case(hit=(0,1,0xffffffff)[i%3],mode=(0,1,255)[i//3%3],model=i%2,offset=(i//2%2)*64,seed=i&255,phase=(i&1)*8,mutation=i//3%64,rm=i//7%4,scale=(0x3e20c49c,0x3f800000,0,0x80000000,0x00800000,0x3faaaaab)[i%6],matrix=tuple(fp.bits(((i+j)%31-15)/7)for j in range(16)),position=tuple(fp.bits(((i+j)%89-44)*1024+.75)for j in range(3)))
    for hit,mode,model,offset,phase,rm in itertools.product((0,1),(0,255),(0,1),(0,64),(0,8),range(4)):yield Case(hit=hit,mode=mode,model=model,offset=offset,phase=phase,rm=rm,mutation=63)
    for x in(-2147483520.,-65536.75,-32768.75,-1.75,-0.,0.,1.75,32767.875,65535.75,2147483520.):
        for rm in range(4):yield Case(position=(fp.bits(x),)*3,projected=(fp.bits(x),)*3,rm=rm)
def main():
    fp.main();programs=streams();seen=[set(),set(),set()];count=0
    for c in corpus():
        machines=[]
        for side,w in enumerate(programs):q=Machine(w,c,raw=side==1).run();q.verify();machines.append(q);seen[side]|={pc for pc in q.visits if ENTRY<=pc<ENTRY+492}
        a,b,n=machines
        assert(a.memory,a.r,a.f,a.hi,a.lo,a.fcsr,a.condition,a.trace,a.calls)==(n.memory,n.r,n.f,n.hi,n.lo,n.fcsr,n.condition,n.trace,n.calls)
        assert(a.memory,a.r,a.hi,a.lo,a.fcsr,a.calls,a.observations,a.fp_events)==(b.memory,b.r,b.hi,b.lo,b.fcsr,b.calls,b.observations,b.fp_events)
        count+=1
    assert seen[0]==seen[1]==seen[2]==set(range(ENTRY,ENTRY+492,4))-{ENTRY+115*4}
    row=dict(cases=count,executions=count*3,reachable_words=122,unreachable_words=[115],all_64_matrix_12_projected_and_12_position_bytes=True,hard_float_F12_F14_and_all_15_ray_words=True,all_four_rounding_modes_and_two_stack_phases=True,arbitrary_public_pointer_height_mode_and_scale_mutations=True,retained_projected_and_matrix_mutations=True,captured_state_and_live_target_pointer=True,three_ordered_truncations_and_low_halfword_stores=True,normalized_literal_memory_registers_FP_status_and_accesses_equal=True,raw_memory_calls_FP_status_and_return_equal=True,raw_caller_saved_FP_scratch_register_identity_not_claimed=True,independent_semantic_contract=True,masked_SSE_reference_and_finite_signed32_conversion_domain=True,hardware_traps_or_gameplay_not_claimed=True,source_installed=False,matching_credit=0)
    (p.O/'semantic-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
