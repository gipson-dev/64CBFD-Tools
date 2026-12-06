"""Independent sixteen-vertex contract, captured constants, live bank/pointers and FP state."""
from pathlib import Path
from dataclasses import dataclass
import json,struct,sys
from tools.experiments import game_vertex_texture_projection_15109120_match as p;from tools.tests import game_vertex_texture_projection_15109120_fp as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
U=lambda n:n&0xffffffff;S16=lambda n:((n&65535)^32768)-32768
OWNER,VERTICES,VECTORS,MARK=0x200000,0x210000,0x240000,0x250000
SCALE,THRESHOLD,HORIZONTAL,VERTICAL=(p.SYMBOLS[n]for n in('D_800A2498','D_800A249C','D_800A24A0','D_800A24A4'));BANK=p.SYMBOLS['D_800BE9C0']
ROTATE,FIXED,VIEW,TRANSFORM=(p.SYMBOLS[n]for n in('func_150A8050','guMtxF2L','func_15144B34','func_150A7960'));ARITY={ROTATE:4,FIXED:2,VIEW:1,TRANSFORM:7}
@dataclass(frozen=True)
class Case:
    view:int=0;bank:int=0;offset:int=0;seed:int=0;phase:int=0;mutation:int=0;rm:int=0;entry_csr:object=None
    matrix:tuple=tuple(fp.bits((j-7)/4)for j in range(16))
    direction:tuple=(0x40400000,0x40000000,0x40800000)
    projected:tuple=tuple(fp.bits(((i*3+j*7)%41-20)/4)for i in range(16)for j in range(3))
def home(c):return STACK+c.phase
def view(c):return S16(c.view)
def vertex(bank,v):return VERTICES+bank*0x2000+v*0x400
def vector(c):return VECTORS+view(c)*12
def captured(c):return OWNER+0xf8+c.offset
def initial_csr(c):return c.entry_csr if c.entry_csr is not None else c.rm|((c.seed&3)<<2)|((c.seed&8)<<20)
def provider_csr(c,n):return((c.rm+n)&3)|((n&15)<<2)
def data(m,a,n):return bytes(m[a+j]for j in range(n))
def public(m,c):return{a:v for a,v in m.items()if not home(c)-2048<=a<home(c)+512}
def args(c):return OWNER,U(c.view)
def fixture(c):
    assert view(c)in range(4)and c.bank in(0,1)and c.offset in(0,64)
    m={home(c)+j:(j*17+c.seed*13+165)&255 for j in range(-2048,512)}
    regions=[(OWNER-16,544),(VECTORS-16,80),(MARK,32),(SCALE,16),(BANK,4)]+[(vertex(b,v)-16,288)for b in range(2)for v in range(4)]
    for a,n in regions:m.update({a+j:(j*29+c.seed*11+90)&255 for j in range(n)})
    put(m,OWNER+80,c.offset);m[OWNER+16]=0;m[OWNER+18]=4;put(m,OWNER+84,0x80500000)
    for b in range(2):
        for v in range(4):
            put(m,OWNER+88+b*16+v*4,vertex(b,v))
            for i in range(16):
                a=vertex(b,v)+i*16
                for j in range(3):put(m,a+2*j,((c.seed*257+i*307+v*11+b*101+j*19)%65536)-32768,2)
    for off in(0,64):
        a=OWNER+248+off
        for j,x in enumerate((1.25,-2.5,3.,4.,20.+off/8+(c.seed%7)/4)):put(m,a+4*j,fp.bits(x))
    for v in range(4):
        for j,value in enumerate(c.direction):put(m,VECTORS+v*12+4*j,value)
    for a,value in zip((SCALE,THRESHOLD,HORIZONTAL,VERTICAL),(0x3e20c49c,0x38d1b717,0x3e5a1cad,0x3eb74bc7)):put(m,a,value)
    m[BANK]=c.bank;put(m,MARK,0);return m
def observation(m,c,ordinal,csr,frame):
    payload=()
    if ordinal>=1:payload+=(data(m,frame+200,64),)
    if ordinal>=4:payload+=(data(m,frame+148,12),)
    return public(m,c),payload,csr
def effect(m,c,t,a,n,frame):
    selected=None
    if t==TRANSFORM:selected=read(m,OWNER+88+m[BANK]*16+4*view(c))+(n-4)*16
    put(m,MARK,read(m,MARK)+1)
    if c.mutation&1:m[BANK]=(c.bank+n)&1
    if c.mutation&2:
        for b in range(2):
            for v in range(4):put(m,OWNER+88+b*16+v*4,vertex(b^(n&1),v))
    if c.mutation&4:put(m,OWNER+80,64 if n&1 else 0)
    if c.mutation&8:put(m,captured(c)+16,fp.bits((c.seed%11+n)/4))
    if c.mutation&16:
        for address,x in zip((SCALE,THRESHOLD,HORIZONTAL,VERTICAL),((n+c.seed%17+1)/16,.0001 if n&1 else .125,(n%7+1)/16,(n%5+1)/16)):put(m,address,fp.bits(x))
    if c.mutation&64:
        for j in range(3):put(m,vector(c)+j*4,read(m,vector(c)+j*4)^0x80000000)
    if selected is not None and c.mutation&256:put(m,selected,read(m,selected,2)^1,2)
    if t==ROTATE:
        for j,value in enumerate(c.matrix):put(m,a[0]+4*j,value)
    elif t==FIXED:
        for j in range(64):m[a[1]+j]=(c.seed+j*7+n*11)&255
    elif t==TRANSFORM:
        if c.mutation&128 and n>=5:
            for j in range(3):put(m,frame+148+j*4,read(m,frame+148+j*4)^0x80000000)
        for j in range(3):put(m,a[4+j],c.projected[3*(n-4)+j])
    if c.mutation&32 and t!=ROTATE:
        for j,value in enumerate(c.matrix):put(m,frame+200+4*j,value^(0x80000000 if n&1 else 0))
    return vector(c)if t==VIEW else 0xb1000000+n
def reference(initial,c,h=None):
    h=home(c)if h is None else h;frame=h-264;m=dict(initial);calls=[];obs=[];events=[];csr=initial_csr(c)
    def call(t,a):
        nonlocal csr
        a=tuple(map(U,a));obs.append(observation(m,c,len(calls),csr,frame));calls.append((t,a));value=effect(m,c,t,a,len(calls),frame);csr=provider_csr(c,len(calls));return value
    def op(fn,a,b=0):
        nonlocal csr
        events.append((fn,a,None if fn in(4,5,6,7,13,32)else b,csr&3));value,csr=fp.calc(fn,a,b,csr);return value
    state=U(OWNER+read(m,OWNER+80)+248)
    call(ROTATE,(frame+200,read(m,state),0,read(m,state+4)))
    scale=read(m,SCALE);put(m,frame+252,read(m,state+16))
    for j in(0,1,2,4,5,6,8,9,10):put(m,frame+200+4*j,op(2,read(m,frame+200+4*j),scale))
    call(FIXED,(frame+200,OWNER+120+(m[BANK]<<6)))
    direction=call(VIEW,(U(view(c)),));x=read(m,direction);limit=read(m,THRESHOLD)
    high=op(60,limit,op(5,x))
    if not high:high=op(60,limit,op(5,read(m,direction+4)))
    if high:
        first=op(2,x,x);z=read(m,direction+8);second=op(2,z,z);negative=op(7,x);length=op(4,op(0,first,second));inverse=op(3,0x3f800000,length);axis_x=op(2,z,inverse);axis_z=op(2,negative,inverse)
    else:axis_x,axis_z=0x3f800000,0
    scale_h,scale_v=read(m,HORIZONTAL),read(m,VERTICAL)
    for i in range(16):
        current=U(read(m,OWNER+88+(m[BANK]<<4)+view(c)*4)+i*16)
        xyz=tuple(op(32,U(S16(read(m,current+2*j,2))))for j in range(3))
        call(TRANSFORM,(frame+200,*xyz,frame+148,frame+152,frame+156))
        y=op(2,read(m,frame+152),scale_v);left=op(2,read(m,frame+148),axis_x);right=op(2,read(m,frame+156),axis_z)
        y=op(0,y,0x42a20000);x=op(0,left,right);x=op(2,x,scale_h);x=op(0,x,0x41d00000);x=op(2,x,0x42000000);y=op(2,y,0x42000000)
        tx,ty=op(13,x),op(13,y);put(m,current+8,tx,2);put(m,current+10,ty,2)
    return m,calls,obs,events,csr,1

class Machine(FactoryOracle):
    def __init__(self,words,c,raw=False,memory=None,entry=p.ENTRY,arguments=None,connected=None):
        super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,s=p.SYMBOLS,arguments=args(c)if arguments is None else arguments,connected=connected)
        self.c=c;self.raw=raw;self.fcsr=initial_csr(c);self.condition=bool(self.fcsr&0x800000);self.observations=[];self.fp_events=[];self.initial=dict(self.memory);self.before_f=self.f[:];self.provider_count=0;self.frame=home(c)-264
    def execute(self,w):
        op,fmt,ft,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and(fmt==16 and fn in(0,2,3,4,5,6,7,13,60)or fmt==20 and fn==32):
            a=self.f[fs];b=0 if fn in(4,5,6,7,13,32)else self.f[ft];self.fp_events.append((fn,a,None if fn in(4,5,6,7,13,32)else b,self.fcsr&3));value,self.fcsr=fp.calc(fn,a,b,self.fcsr)
            if fn==60:self.condition=bool(value)
            else:self.f[fd]=value
        else:super().execute(w)
        self.r[0]=0
    def record_call(self,t):
        assert t in ARITY,hex(t);a=tuple(map(U,self.arguments(ARITY[t])));self.calls.append((t,a));self.events.append(('CALL',t,a));self.observations.append(observation(self.memory,self.c,self.provider_count,self.fcsr,self.frame));self.provider_count+=1
    def hook(self,t):
        value=effect(self.memory,self.c,t,self.calls[-1][1],self.provider_count,self.frame)
        for j in range(max(4,ARITY[t])):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j
        self.f[:20]=[0xa5000000+j for j in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(value);self.fcsr=provider_csr(self.c,self.provider_count);self.condition=bool(self.fcsr&0x800000)
    def verify(self):
        m,calls,obs,events,csr,value=reference(self.initial,self.c)
        assert self.calls==calls,(self.c,'arguments')
        assert self.observations==obs,(self.c,'helper/public/private/FP observations',next((j for j,(a,b)in enumerate(zip(self.observations,obs))if a!=b),None))
        assert public(self.memory,self.c)==public(m,self.c)and self.fcsr==csr and self.r[2]==value,(self.c,'public/FP/return')
        assert self.r[29]==home(self.c)and self.r[16:24]==self.before[16:24]and self.r[28:]==self.before[28:]and self.f[20:]==self.before_f[20:],(self.c,'saved state')
def streams():
    result=[struct.unpack('>185I',(p.O/'original-target.bin').read_bytes())]
    for name in('selected-owner.o','selected-generated.o'):
        blob,refs=p.payload(p.O/name,p.FN);result.append(tuple(p.bound_blob(blob,refs,p.SYMBOLS)))
    return tuple(result)
def corpus():
    directions=((3.,2.,4.),(0.,0.,0.),(.00001,.5,2.),(.00001,.00001,4.),(-3.,0.,4.),(1.,-1.,-1.))
    for i in range(512):
        magnitude=(1.,8192.,262144.,1048576.)[i//32%4]
        yield Case(view=(i%4)|((i%2)*0xbeef0000),bank=i//4%2,offset=i//8%2*64,seed=i&255,phase=i%2*8,mutation=i%512,rm=i//13%4,direction=tuple(fp.bits(x)for x in directions[i%len(directions)]),matrix=tuple(fp.bits(((i+j)%31-15)/7)for j in range(16)),projected=tuple(fp.bits(((i+j*7)%89-44)/4*magnitude)for j in range(48)))
    for v in range(4):
        for rm in range(4):
            for direction in directions:
                yield Case(view=v,rm=rm,bank=v%2,offset=(v%2)*64,mutation=511,phase=rm%2*8,direction=tuple(fp.bits(x)for x in direction))
def main():
    fp.main();programs=streams();seen=[set(),set(),set()];count=0
    for c in corpus():
        machines=[]
        for side,w in enumerate(programs):q=Machine(w,c,raw=side==1).run();q.verify();machines.append(q);seen[side]|={pc for pc in q.visits if p.ENTRY<=pc<p.ENTRY+740}
        a,b,n=machines
        assert(a.memory,a.r,a.f,a.hi,a.lo,a.fcsr,a.condition,a.trace,a.calls)==(n.memory,n.r,n.f,n.hi,n.lo,n.fcsr,n.condition,n.trace,n.calls)
        assert(a.memory,a.r,a.hi,a.lo,a.fcsr,a.calls,a.observations)==(b.memory,b.r,b.hi,b.lo,b.fcsr,b.calls,b.observations)
        count+=1
    assert seen[0]==seen[1]==seen[2]==set(range(p.ENTRY,p.ENTRY+740,4))-{p.ENTRY+105*4}
    row=dict(cases=count,executions=count*3,reachable_words=184,unreachable_words=[105],loop_iterations_per_case=16,helper_calls_per_case=19,all_three_axis_paths=True,all_four_rounding_modes_and_two_stack_phases=True,signed16_view_with_poisoned_high_bits=True,all_64_matrix_and_12_retained_projected_bytes=True,live_bank_pointer_state_constants_and_vertex_input_mutations=True,retained_matrix_and_projected_mutations=True,captured_state_loop_scales_axes_and_current_vertex=True,ordered_public_writes_and_low_halfword_outputs=True,normalized_literal_memory_registers_FP_status_and_accesses_equal=True,raw_memory_calls_FP_status_and_return_equal=True,raw_caller_saved_FP_scratch_identity_and_intermediate_traps_not_claimed=True,independent_contract=True,masked_SSE_reference_and_finite_signed32_conversion_domain=True,hardware_gameplay_not_claimed=True,source_installed=False,matching_credit=0)
    (p.O/'semantic-screen-v3.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
