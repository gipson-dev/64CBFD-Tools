"""Line sampling model with typed callback clobbers and observable escaped vectors."""
from tools.experiments.game_line_dispatch_1514c470_match import *
from dataclasses import dataclass,replace
import itertools,math
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating
ENTRY=0x1514c470;TABLE=0x8008aa00;CB=0x19010000;ALT=0x19010004;CTX=0x50000;MARK=0x60000
U=lambda v:v&0xffffffff
half=lambda v:((v&65535)^32768)-32768
def fp(op,a,b):
    a,b=floating(a),floating(b)
    return bits(a+b if op=='add'else a-b if op=='sub'else a*b if op=='mul'else a/b)
@dataclass(frozen=True)
class Case:
    x:int=0x41200000;y:int=0xc1200000;z:int=0x40a00000;ex:int=0xc0400000;ey:int=0x41b00000;ez:int=0x3f800000
    count:int=0x40400000;selector:int=13;arg8:int=0x81234567;arg9:int=0x3f400000;arg11:int=254
    mode:int=1;fail:int=100;mutation:int=0;context:int=1;phase:int=0;seed:int=1;index_seed:int=0
def context(c):return(0,CTX,STACK+c.phase+0x8c,STACK+c.phase+0x98)[c.context]
def fixture(c):
    home=STACK+c.phase;m={home+i:(i*17+c.seed*13+165)&255 for i in range(-512,512)}
    m.update({TABLE+i:0 for i in range(1024)});m.update({CTX+i:(i*7+9)&255 for i in range(12)});m.update({MARK+i:0 for i in range(8)})
    put(m,TABLE+(c.selector&255)*4,CB if c.mode else 0)
    if context(c):
        for i,v in enumerate((1.25,-2.5,3.75)):put(m,context(c)+4*i,bits(v))
    return m
def public(m,c):
    home=STACK+c.phase
    # Only the root private frame and its four unpassed argument homes are
    # private. Parent vectors at +0x8c/+0x98 remain fully observable.
    return{a:v for a,v in m.items()if not home-168<=a<home+16}
def snapshot(m,c):
    return(tuple(read(m,TABLE+4*i)for i in range(28)),tuple(read(m,context(c)+4*i)for i in range(3))if context(c)else(),read(m,MARK),read(m,MARK+4))
def effect(m,c,ordinal):
    put(m,MARK,ordinal+1);put(m,MARK+4,(0x12340000+ordinal)&0xffffffff)
    if ordinal==0:
        if c.mutation&1:put(m,TABLE+(c.selector&255)*4,ALT)
        if c.mutation&2:put(m,TABLE+(c.selector&255)*4,0)
        if c.mutation&4:put(m,TABLE+((c.selector+1)&255)*4,ALT)
    if c.mutation&8 and context(c):
        for i in range(3):put(m,context(c)+4*i,fp('add',read(m,context(c)+4*i),bits((i+1)*.5)))
def reference(initial,c):
    m=dict(initial);calls=[];obs=[];remaining=c.count;px,py,pz=c.x,c.y,c.z;index=c.index_seed;ordinal=0
    if floating(remaining)<2.:return m,calls,obs
    reciprocal=fp('div',0x3f800000,fp('sub',remaining,0x3f800000));deltas=tuple(fp('mul',fp('sub',a,b),reciprocal)for a,b in zip((c.ex,c.ey,c.ez),(c.x,c.y,c.z)))
    for _ in range(40000):
        target=read(m,TABLE+(c.selector&255)*4)
        if target:
            args=(0,U(half(index)),px,py,pz,c.x,c.y,c.z,0,0,0,c.arg8,c.arg9,context(c),c.arg11&255)
            calls.append((target,args));obs.append(snapshot(m,c));effect(m,c,ordinal);stop=ordinal==c.fail;ordinal+=1
            if stop:break
        remaining=fp('sub',remaining,0x3f800000);index=half(index+1);px,py,pz=(fp('add',p,d)for p,d in zip((px,py,pz),deltas))
        if not(0.<floating(remaining)):break
    else:raise AssertionError('Unbounded model input')
    return m,calls,obs
class Machine(FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,extra=None):
        self.c=c;self.cb_count=0;self.injected=False
        args=(0,0,c.z,c.ex,c.ey,c.ez,c.count,c.selector,c.arg8,c.arg9,context(c),c.arg11)
        super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,s=SYMBOLS,arguments=args,connected=extra)
        self.f[12]=c.x;self.f[14]=c.y;self.initial=dict(self.memory);self.before=self.r[:];self.before_f=self.f[:];self.observations=[]
    def execute(self,w):
        if self.c.index_seed and not self.injected and self.current_pc==ENTRY+75*4:
            self.r[16]=U(self.c.index_seed);self.injected=True
        op,rs,rt,rd,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and rs==16 and fn in(6,13):
            if fn==6:self.f[fd]=self.f[rd]
            else:
                v=floating(self.f[rd]);self.f[fd]=U(math.trunc(v))if math.isfinite(v)and -2147483648<=v<2147483648 else 0x80000000
        else:super().execute(w)
        self.r[0]=0
    def record_call(self,t):
        assert t in(CB,ALT),hex(t);a=tuple(map(U,self.arguments(15)));self.calls.append((t,a));self.events.append(('CALL',t,a));self.observations.append(snapshot(self.memory,self.c))
    def hook(self,t):
        ordinal=self.cb_count;self.cb_count+=1;effect(self.memory,self.c,ordinal)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo,self.condition=0xa5000010,0xa5000011,True
        self.r[2]=0 if ordinal==self.c.fail else(1,2,0x80000000,0xffffffff)[self.c.seed%4]
    def verify(self,wanted):
        m,calls,obs=wanted
        assert public(self.memory,self.c)==public(m,self.c),('public memory',self.c)
        assert self.calls==calls,('calls',self.c,self.calls[:3],calls[:3])
        assert self.observations==obs,('snapshots',self.c)
        assert self.r[16:24]==self.before[16:24]and self.r[26:]==self.before[26:]and self.f[20:]==self.before_f[20:]
        return self
def corpus():
    for i,values in enumerate(itertools.product((-1.,0.,1.,1.99999988,2.,2.25,3.,3.5,8.,16.),(0,1),(0,1,100),(0,1,2,4,8,15))):
        count,mode,fail,mutation=values;yield Case(count=bits(count),mode=mode,fail=fail,mutation=mutation,context=i%4,phase=8*(i%2),seed=i,selector=(1,3,13,27)[i%4])
    for value in range(256):
        yield Case(selector=0xffff0000|value,arg11=value,phase=8*(value%2),context=value%4,mutation=8,seed=value+2000,count=bits(2.25))
    for value in(0,0x80000000,1,0x80000001,0x3f800000,0xbf800000,0x7f7fffff,0xff7fffff,0x7f800000,0xff800000,0x7fc12345):
        for count in(2.,3.,3.5):yield Case(x=value,y=value,z=value,ex=value^0x80000000,ey=value,ez=value,context=2,mutation=8,count=bits(count),seed=3000)
    for index in(32766,32767,-32768,-1):yield Case(count=bits(3.),index_seed=index,context=3,mutation=8,seed=4000)
    for count in(2147483520.,float('inf'),float('nan')):yield Case(count=bits(count),fail=0,context=2,seed=5000)
def streams():
    original=tuple(struct.unpack('>130I',(O/'original-target.bin').read_bytes()));raw=tuple(bound_blob(*payload(O/'selected-v10-owner.o',FN),SYMBOLS));normal=tuple(bound_blob(*payload(O/'selected-v10-generated.o',FN),SYMBOLS));assert normal==original;return original,raw,normal
def state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.observations,m.trace)
def main():
    assert not(O/'guest-v12.json').exists()and json.loads((O/'selection-v10.json').read_bytes())['passed']
    seen=set();count=0
    for c in corpus():
        models=[]
        for ws in streams():
            m=Machine(ws,c);m.run().verify(reference(m.initial,c));models.append(m)
        assert state(models[0])==state(models[2]);seen|=models[0].visits;count+=1
        if count%300==0:print(json.dumps(dict(cases=count)),flush=True)
    hit={ENTRY+4*i for i in range(130)if i!=52};assert seen==hit,sorted(map(hex,hit-seen))
    q=dict(passed=True,cases=count,executions=count*3,executable_words=129,all_130_words_retained=True,
           raw_public_calls_snapshots_and_saved_state_equal=True,normalized_complete_states_equal=True,
           all_selector_and_channel_low_bytes=True,large_selector_upper_bits_and_signed_indices=True,
           both_actual_parent_stack_context_offsets_observed=[0x8c,0x98],escaped_vectors_not_hidden_in_stack_exclusion=True,
           dynamic_callback_table_reload_and_null_and_early_stop=True,arbitrary_nonzero_callback_returns=True,
           all_15_arguments_and_private_delta_lifetimes_checked=True,all_volatile_GP_FP_HI_LO_condition_and_outgoing_homes_poisoned=True,
           unpassed_incoming_homes_held_stable=True,signed16_loop_wrap_guest_invariant_cases=4,
           invalid_float_cast_and_nonfinite_extensions_guest_only=True,hardware_FCSR_not_claimed=True,source_installed=False,matching_credit=0)
    (O/'guest-v12.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
