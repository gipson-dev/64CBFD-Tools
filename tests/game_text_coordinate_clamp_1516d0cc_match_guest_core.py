"""Independent text rectangle model and real 88-word cosine execution."""
from tools.experiments.game_text_coordinate_clamp_1516d0cc_match import O,R,B,payload,bound_blob,SYMBOLS
from dataclasses import dataclass,replace
import itertools,json,math,struct
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating,signed
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG
ENTRY=0x1516d0cc;COS=0x15047c00;OWNER=0x30000;VIEW0=0x60000;VIEW1=0x70000
VIEW=0x800be628;RES0=0x80090562;RES1=0x80090582
COS_BLOB=(O/'interfaces-v2/cosf.bin').read_bytes()
POOL=json.loads((O/'cosine-v9.json').read_bytes())['pools']
CONSTANTS=struct.unpack('>2I',(O/'interfaces-v2/two-clamp-constants.bin').read_bytes())
U=lambda v:v&0xffffffff
def f32(v):return floating(bits(v))
def add(a,b):return f32(a+b)
def sub(a,b):return f32(a-b)
def mul(a,b):return f32(a*b)
def divide(a,b):
    if b:return f32(a/b)
    if not a:return math.nan
    return math.copysign(math.inf,math.copysign(1.,a)*math.copysign(1.,b))
def integer(v):return math.trunc(v)if math.isfinite(v)and -2147483648.0 <= v < 2147483648.0 else -2147483648

@dataclass(frozen=True)
class Case:
    x:int=0x42c90000;y:int=0x424b0000;width:int=0x42000000;height:int=0x41200000
    scale:int=0x3f800000;angle:int=0;cosine:int=0x3f000000;resolution0:int=320;resolution1:int=320
    bounds:int=0;view:int=0;mutation:int=0;real:int=0;alias:int=0;phase:int=0;seed:int=1;null:int=0
def actor(c):return 0 if c.null else OWNER
def outputs(c):
    p=actor(c)
    return((p+0x5c,p+0x60),(p+0x5c,p+0x5c),(p+0x28,p+0x3c),(VIEW0+0x2c,VIEW0+0x24),(p+0x58,p+0x60),(p+0x60,p+0x5c),(p+0x5c,VIEW))[c.alias]
def limits(c,index):
    return((0.,100.,0.,200.),(-50.,50.,-100.,100.),(30.,20.,40.,10.),(-1.e6,1.e6,-1.e6,1.e6),(0.,0.,0.,0.))[((c.bounds+index)%5)]
def fixture(c):
    m={STACK+c.phase+i:(i*17+c.seed*13+165)&255 for i in range(-2048,512)}
    for base,n in((actor(c),100),(VIEW0,52),(VIEW1,52)):
        m.update({base+i:(i*29+c.seed*11+90)&255 for i in range(n)})
    for at,v in((0x28,c.scale),(0x38,c.width),(0x3c,c.height),(0x58,c.angle),(0x5c,c.x),(0x60,c.y)):put(m,actor(c)+at,v)
    for i,base in enumerate((VIEW0,VIEW1)):
        for j,v in enumerate(limits(c,i)):put(m,base+0x24+4*j,bits(v))
    put(m,VIEW,VIEW1 if c.view else VIEW0);put(m,RES0,c.resolution0,2);put(m,RES1,c.resolution1,2)
    for i,v in enumerate(CONSTANTS):put(m,0x800a6de4+4*i,v)
    for row in POOL.values():
        for i,v in enumerate(row['words']):put(m,int(row['address'],0)+4*i,v)
    x,y=outputs(c);put(m,x,c.x);put(m,y,c.y)
    return m
def public(m,c):return{a:b for a,b in m.items()if not STACK+c.phase-2048<=a<STACK+c.phase+512}
def snapshot(m,c):
    return(bytes(m[actor(c)+i]for i in range(100)),bytes(m[VIEW0+i]for i in range(52)),bytes(m[VIEW1+i]for i in range(52)),read(m,VIEW),read(m,RES0,2),read(m,RES1,2))
def effect(m,c):
    p=actor(c);x,y=outputs(c)
    if c.mutation&1:
        put(m,p+0x38,bits(48.));put(m,p+0x3c,bits(13.));put(m,p+0x28,bits(2.));put(m,x,bits(-7.25));put(m,y,bits(17.75))
    if c.mutation&2:put(m,VIEW,VIEW1 if read(m,VIEW)==VIEW0 else VIEW0)
    if c.mutation&4:
        at=read(m,VIEW)
        for i,v in enumerate((-12.,37.,-23.,61.)):put(m,at+0x24+4*i,bits(v))
    if c.mutation&8:put(m,p+0x58,bits(-2.))
    if c.mutation&16:put(m,RES0,7,2);put(m,RES1,11,2)

def real_cosine(word):
    v=floating(word);exponent=(signed(word)>>22)&511
    value=lambda n,i=0:floating(POOL[n]['words'][i])
    if exponent<0x136:
        a=v if v>0. else -v;p=add(mul(a,value('D_80085EA0')),.5)
        period=integer(add(p,.5)if p>=0. else sub(p,.5));p=sub(f32(float(period)),.5)
        z=sub(a,mul(p,value('D_80085EA4')));z=sub(z,mul(p,value('D_80085EA8')));square=mul(z,z)
        poly=add(mul(value('D_80098D70',4),square),value('D_80098D70',3))
        poly=add(mul(poly,square),value('D_80098D70',2));poly=add(mul(poly,square),value('D_80098D70',1))
        answer=add(z,mul(mul(z,square),poly));return bits(answer if period&1==0 else -answer)
    return POOL['D_8002C920']['words'][0]if v!=v else POOL['D_80085EAC']['words'][0]

def reference(initial,c):
    m=dict(initial);p=actor(c);x,y=outputs(c);rf=lambda a:floating(read(m,a))
    margin=mul(mul(mul(divide(rf(p+0x38),f32(read(m,RES0,2))),f32(read(m,RES1,2))),.25),rf(p+0x28))
    argument=bits(add(rf(p+0x58),floating(CONSTANTS[0])));calls=[(COS,(argument,))];obs=[snapshot(m,c)]
    if not c.real:effect(m,c)
    cosine=floating(real_cosine(argument)if c.real else c.cosine)
    half=mul(rf(p+0x38),.5);height=rf(p+0x3c);old_x,old_y=rf(x),rf(y)
    center=sub(add(mul(mul(mul(cosine,half),floating(CONSTANTS[1])),rf(p+0x28)),old_x),margin)
    left,right,top=sub(center,half),add(half,center),sub(old_y,height)
    if p:
        bounds=read(m,VIEW)
        if top<rf(bounds+0x24):put(m,y,bits(add(rf(bounds+0x24),height)));bounds=read(m,VIEW)
        elif rf(bounds+0x28)<old_y:put(m,y,read(m,bounds+0x28));bounds=read(m,VIEW)
        if left<rf(bounds+0x2c):put(m,x,bits(sub(rf(x),sub(left,rf(bounds+0x2c)))))
        elif rf(bounds+0x30)<right:put(m,x,bits(add(rf(x),sub(rf(bounds+0x30),right))))
        put(m,x,bits(f32(float(integer(rf(x))))));put(m,y,bits(f32(float(integer(rf(y))))))
    return m,calls,obs

class Machine(FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,extra=None):
        self.c=c;self.observations=[];connected=dict(extra or{})
        if c.real:connected.update(zip(range(COS,COS+352,4),struct.unpack('>88I',COS_BLOB)))
        super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,s=SYMBOLS,arguments=(actor(c),*outputs(c),actor(c)+0x58),connected=connected);self.saved_f=self.f[20:].copy()
    def execute(self,w):
        if w>>26==17 and w>>21&31==16 and w&63==7:
            self.f[w>>6&31]=self.f[w>>11&31]^0x80000000
        elif w>>26==17 and w>>21&31==16 and w&63 in(3,13):
            fs,ft,fd=w>>11&31,w>>16&31,w>>6&31
            self.f[fd]=bits(divide(floating(self.f[fs]),floating(self.f[ft])))if w&63==3 else U(integer(floating(self.f[fs])))
        else:super().execute(w)
    def record_call(self,t):
        assert t==COS,hex(t);args=(self.f[12],);self.calls.append((t,args));self.events.append(('CALL',t,args));self.observations.append(snapshot(self.memory,self.c))
    def hook(self,t):
        assert t==COS and not self.c.real;effect(self.memory,self.c)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.f[0]=self.c.cosine
    def verify(self,wanted):
        m,calls,obs=wanted
        assert public(self.memory,self.c)==public(m,self.c),('memory',self.c,[(hex(a),v,m.get(a))for a,v in public(self.memory,self.c).items()if m.get(a)!=v][:10])
        assert self.calls==calls,('calls',self.c,self.calls,calls);assert self.observations==obs,('snapshot',self.c)
        assert self.r[16:24]==self.before[16:24]and self.r[26:]==self.before[26:]and self.f[20:]==self.saved_f
        return self

def corpus():
    seed=0
    for x,y,bounds in itertools.product((-201.,-100.,-1.5,0.,.75,25.,99.5,100.,100.5,200.,201.,1000.),(-51.,-1.,0.,9.5,10.,10.5,50.,100.,101.),range(3)):
        seed+=1;yield Case(x=bits(x),y=bits(y),bounds=bounds,seed=seed,phase=8*(seed%2))
    for width,height,scale,cosine in itertools.product((-32.,0.,1.,32.,1920.),(-5.,0.,10.,200.),(-1.,0.,.5,1.,2.),(-1.,0.,.5,1.,math.nan)):
        seed+=1;yield Case(width=bits(width),height=bits(height),scale=bits(scale),cosine=bits(cosine),seed=seed,phase=8*(seed%2))
    for r0,r1,mutation in itertools.product((1,7,320,65535),(0,1,640,65535),(0,1,2,4,8,16,31)):
        seed+=1;yield Case(resolution0=r0,resolution1=r1,mutation=mutation,seed=seed,view=seed&1)
    for alias,mutation,view in itertools.product(range(1,6),(0,1,2,4,8,16,31),(0,1)):
        seed+=1;yield Case(alias=alias,mutation=mutation,view=view,seed=seed,x=bits(7.25),y=bits(11.75))
    for angle,bounds,alias in itertools.product((-100.,-7.,-math.pi,-1.,-0.,0.,.5,1.,math.pi,7.,100.,1.e10,math.inf,math.nan),range(3),(0,1,4)):
        seed+=1;yield Case(real=1,angle=bits(angle),bounds=bounds,alias=alias,seed=seed,phase=8*(seed%2))
    for value in(-100.,-1.,0.,10.,100.,200.):
        word=bits(value)
        neighbors=(0x80000001,0,1)if word==0 else(word+1,word,word-1)if word&0x80000000 else(word-1,word,word+1)
        for at in neighbors:
            seed+=1;yield Case(x=at,y=bits(10.),width=0,height=0,scale=0,seed=seed)

def screen_programs():
    return(tuple(struct.unpack('>133I',(O/'original-target.bin').read_bytes())),tuple(bound_blob(*payload(O/'candidate-v10-owner.o','func_1516D0CC'),SYMBOLS)))
def state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.observations,m.trace)
def qualify(programs,receipt):
    assert not(O/receipt).exists();seen=set();providers=set();count=0
    for c in corpus():
        wanted=reference(fixture(c),c);ms=[Machine(w,c).run().verify(wanted)for w in programs]
        if len(programs)==3:assert state(ms[0])==state(ms[2])
        seen|={p for p in ms[0].visits if ENTRY<=p<ENTRY+532};providers|={p for p in ms[0].visits if COS<=p<COS+352};count+=1
        if count%500==0:print(json.dumps(dict(cases=count)),flush=True)
    excluded={11,12,13,20,21,22,82,103,131,132};expected=set(range(133))-excluded
    assert{(p-ENTRY)//4 for p in seen}==expected,sorted(expected-{(p-ENTRY)//4 for p in seen})
    extra_cases=[Case(null=1),Case(null=1,real=1),Case(x=0x7fc00000),Case(y=0x7f800000),Case(x=0x4f000000),Case(x=0xcf000001),Case(resolution0=0)]
    extra_count=0
    for c in extra_cases:
        wanted=reference(fixture(c),c);ms=[Machine(w,c).run().verify(wanted)for w in programs]
        if len(programs)==3:assert state(ms[0])==state(ms[2])
        extra_count+=1
    report=dict(passed=True,cases=count,executions=count*len(programs),programs=len(programs),target_words_visited=len(seen),proven_unreachable_retained_words=sorted(excluded),actual_cosine_provider_words_visited=len(providers),actual_cosine_provider_words=88,raw_public_memory_ordered_calls_full_entry_snapshots_and_saved_state_equal=True,normalized_complete_states_equal=len(programs)==3,captured_margin_and_reloaded_post_cosine_fields=True,ordinary_same_type_output_and_record_bound_aliases=True,late_null_check_and_invalid_signed_cast_cases_guest_only=extra_count,guest_only_executions=extra_count*len(programs),FCSR_hardware_or_arbitrary_NaN_payload_acceptance_claimed=False,source_installed=False,matching_credit=0)
    (O/receipt).write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
def main():qualify(screen_programs(),'guest-screen-v14.json')
if __name__=='__main__':main()
