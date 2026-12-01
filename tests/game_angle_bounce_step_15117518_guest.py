from tools.experiments import game_angle_bounce_step_15117518_packet as target_packet
"""Ordinary-object angular integration, real angle/audio helpers and wrappers."""
from dataclasses import dataclass,replace,asdict
import hashlib,itertools,json,struct
from tools.experiments import game_angle_bounce_step_15117518_compile as r
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_effect_position_payload import complete
ENTRY,ANGLE,SOUND,PLAY,STOP,CANCEL,CALLBACK=0x15117518,0x15048A70,0x15114D24,0x1000FA64,0x1001123C,0x100111C8,0x15114CC4
ACTOR,TABLE,TIME,EPS=0x30000,0x80089260,0x800BE9E4,0x800A2FD8
u32=lambda x:x&0xFFFFFFFF
signed=lambda x:((x&0xFFFFFFFF)^0x80000000)-0x80000000
half=lambda x:((x&65535)^32768)-32768
bits=lambda x:struct.unpack('>I',struct.pack('>f',x))[0]
flt=lambda x:struct.unpack('>f',struct.pack('>I',u32(x)))[0]
roundf=lambda x:flt(bits(x))
def put(m,p,v,n=4):m.update(zip(range(p,p+n),u32(v).to_bytes(4,'big')[-n:]))
def get(m,p,n=4):return int.from_bytes(bytes(m[p+i]for i in range(n)),'big')
def public(m):return{p:v for p,v in m.items()if not STACK-2048<=p<STACK+2048}
@dataclass(frozen=True)
class Case:
    target:int=17
    group:int=1
    sound:int=0x4B5
    angle:int=bits(30.)
    velocity:int=0
    damping:int=bits(.75)
    acceleration:int=bits(.125)
    timestep:int=1
    epsilon:int=0x3C23D70A
    handle:int=0
    mutation:int=0
    phase:int=0
    seed:int=0
    axis:int=-1
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-2048,2048)}
    for base,n in((ACTOR,160),(TABLE-24,12*12)):
        m.update({base+i:(i*29+c.seed*37+91)&255 for i in range(n)})
    for i in range(3):put(m,ACTOR+4*i,c.angle)
    for p,v in((0x10,0x8001),(0x12,0x7FFF),(0x14,0xFFFF),(0x74,c.handle)):put(m,ACTOR+p,v,2)
    for p,v in((0x3C,(c.group<<10)|(c.target&1023)),(0x7C,c.damping),(0x80,c.acceleration),(0x84,c.velocity)):put(m,ACTOR+p,v)
    put(m,TABLE+c.group*12,c.sound,2);put(m,TIME,c.timestep);put(m,EPS,c.epsilon)
    return m
def effects(m,c,stage):
    if not c.mutation:return
    if c.mutation&1:
        for off,v in((0x3C,0x7FFFFFFF),(0x7C,bits(-.5)),(0x80,bits(.25)),(0x84,bits(99.))):put(m,ACTOR+off,v)
        for i in range(3):put(m,ACTOR+4*i,bits(80.+i+stage))
        put(m,TIME,2 if stage&1 else -1);put(m,EPS,bits(.5));put(m,TABLE+c.group*12,0,2)
    if c.mutation&2:
        for i,v in enumerate((0xFFFF,0x8000,0x1234)):put(m,ACTOR+0x10+2*i,v+stage,2)
def angle_reference(current,target):
    delta=roundf(current-target)
    if delta>180.:current=roundf(current-360.)
    elif delta<=-180.:target=roundf(target-360.)
    return roundf(target-current)
def reference(initial,c):
    m=dict(initial);calls=[];stage=0;velocity=flt(c.velocity);angle=flt(c.angle)
    damping=flt(c.damping);accel=roundf(flt(c.acceleration)*roundf(float(signed(c.timestep))));target=float(c.target)
    if angle!=target or velocity!=0.:
        if velocity==0. and c.group and half(c.sound):
            identity=half(c.sound);calls.append((SOUND,(ACTOR,u32(identity),24000,200,2500,0)))
            old=get(m,ACTOR+0x74,2)
            def provider(t,args):
                nonlocal stage
                calls.append((t,tuple(map(u32,args))));effects(m,c,stage);stage+=1
                return 0xABCD0000|((0x3579+c.seed)&65535)
            if identity==-1:
                if old:provider(CANCEL,(old,));put(m,ACTOR+0x74,0,2)
            else:
                if old:provider(STOP,(old,))
                args=(identity&65535,*(half(get(m,ACTOR+off,2))for off in(0x10,0x12,0x14)),24000,2500,200,CALLBACK,ACTOR,0,0,0)
                answer=provider(PLAY,args);put(m,ACTOR+0x74,answer,2)
        calls.append((ANGLE,(bits(angle),bits(target))))
        previous=angle_reference(angle,target)
        angle=roundf(angle+roundf(velocity*roundf(float(signed(get(m,TIME))))))
        calls.append((ANGLE,(bits(angle),bits(target))))
        difference=angle_reference(angle,target)
        if (difference<=0. and previous>0.) or (difference>=0. and previous<0.):
            angle=target;difference=0.;velocity=roundf((-damping)*velocity)
        elif difference>0.:velocity=roundf(velocity+accel)
        else:velocity=roundf(velocity-accel)
        if abs(difference)<2. and abs(velocity)<1.:angle=target;velocity=0.
        elif angle<0.:angle=roundf(angle+360.)
        elif angle>=360.:angle=roundf(angle-360.)
        put(m,ACTOR+0x84,bits(velocity))
    if c.axis>=0:put(m,ACTOR+c.axis,bits(angle))
    return m,calls,bits(angle)
class Oracle(FactoryOracle):
    def execute(self,w):
        if w>>26==17 and w>>21&31==16 and w&63 in(5,7):
            self.f[w>>6&31]=(self.f[w>>11&31]&0x7FFFFFFF)if w&63==5 else(self.f[w>>11&31]^0x80000000)
            return
        return super().execute(w)
    def __init__(self,words,memory,c=Case(),entry=ENTRY,connected=None,arguments=None):
        self.provider_stage=0;self.home=STACK+c.phase
        super().__init__(words,memory,c,entry=entry,s={},connected=connected,arguments=(ACTOR,c.angle)if arguments is None else arguments)
        self.hi,self.lo,self.condition=0x89ABCDEF,0x76543210,False
    def record_call(self,t):
        if t==ANGLE:a=(self.f[12],self.f[14])
        elif t==SOUND:a=tuple(map(u32,self.arguments(6)))
        elif t==ENTRY:a=tuple(map(u32,self.arguments(2)))
        else:
            assert t in(PLAY,STOP,CANCEL),hex(t)
            a=tuple(map(u32,self.arguments(12 if t==PLAY else 1)))
        self.calls.append((t,a));self.events.append(('CALL',t,a))
    def hook(self,t):
        assert t in(PLAY,STOP,CANCEL),hex(t)
        effects(self.memory,self.case,self.provider_stage);self.provider_stage+=1
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xA5000000+i
        self.f[:20]=[0xA5000000+i for i in range(20)]
        self.hi,self.lo=0xA5000010,0xA5000011
        self.r[2]=0xABCD0000|((0x3579+self.case.seed)&65535)
def load():
    syms={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
    data,refs=r.payload(r.O/'selected-owner.o',r.FN);raw=tuple(r.bound_blob(data,refs,syms))
    truth=struct.unpack('>150I',(r.O/'original-func_15117518.bin').read_bytes());assert len(raw)==145
    code={}
    for entry,name,n in((ANGLE,'15048A70',24),(SOUND,'15114D24',120)):
        b=struct.unpack('>'+str(n)+'I',(r.O/('original-func_'+name+'.bin')).read_bytes());code.update(zip(range(entry,entry+4*n,4),b))
    data,refs=r.payload((target_packet.ROOT/target_packet.MANIFEST['object']if target_packet.installed()else r.O/'selected-generated-owner.o'),r.FN);canonical=tuple(r.bound_blob(data,refs,syms));assert canonical==truth
    return(truth,raw,canonical),code
def compare(c,images,helpers):
    initial=fixture(c);expected,calls,result=reference(initial,c);models=[]
    for body in images:
        code=dict(helpers);args=(ACTOR,c.angle);entry=ENTRY;entry_words=body
        if c.axis>=0:
            entry={0:0x15117770,8:0x15117798}[c.axis]
            entry_words=struct.unpack('>10I',(r.O/('original-func_'+format(entry,'X')+'.bin')).read_bytes())
            code.update(zip(range(ENTRY,ENTRY+600,4),body));args=(ACTOR,)
        m=Oracle(entry_words,initial,c,entry=entry,connected=code,arguments=args).run()
        wanted=([(ENTRY,(ACTOR,c.angle))]if c.axis>=0 else[])+calls
        assert m.calls==wanted,('Calls',c,m.calls,wanted)
        assert public(m.memory)==public(expected),('Public memory',c,[(hex(p),v,expected.get(p))for p,v in public(m.memory).items()if v!=expected.get(p)][:8])
        assert m.f[0]==result,('Result',c,hex(m.f[0]),hex(result))
        assert m.r[29]==STACK+c.phase and all(m.r[i]==m.before[i]for i in(*range(16,24),28,30,31)),('ABI preserved',c)
        models.append(m)
    a=models[0]
    for b in models[1:]:assert a.f[0]==b.f[0]and public(a.memory)==public(b.memory)and a.calls==b.calls
    if len(models)==3:assert complete(a)==complete(models[2]),('Canonical complete state',c)
    return a
def cases():
    for target in range(-512,512):
        for mode in range(2):
            yield Case(target=target,angle=bits(float(target)if mode==0 else target+.25),velocity=0 if mode==0 else bits((target%7-3)*.125),group=target%8,sound=(0,-1,1,32767,-32768)[target%5],seed=target&31,phase=(target&1)*8)
    angles=(-720.,-360.,-180.,-0.0,0.,.009999999776482582,.01,17.,179.99998474121094,180.,180.00001525878906,359.9999694824219,360.,360.0000305175781,720.)
    for seed,(angle,velocity,time)in enumerate(itertools.product(angles,(-2.,-.01,-0.,0.,.01,2.),(-1,0,1,2))):
        yield Case(target=(0,17,-180,180)[seed%4],angle=bits(angle),velocity=bits(velocity),damping=bits((0.,.5,1.,-1.)[seed%4]),acceleration=bits((0.,.125,1.,-.125)[seed//4%4]),timestep=time,seed=seed,group=(0,1,7,-1,-2)[seed%5])
    for target,sound,handle,mutation,phase in itertools.product((0,17,-512,511),(0,1,-1,-32768,32767),(0,1,65535),range(4),(0,8)):
        yield Case(target=target,sound=sound,handle=handle,mutation=mutation,phase=phase,seed=target&31,angle=bits(35.))
    for target,angle,velocity,eps in itertools.product((0,17),(0.,.01,.009999999776482582,17.,17.005),(-.01,-0.,0.,.01),(0x3C23D709,0x3C23D70A,0x3C23D70B)):
        yield Case(target=target,angle=bits(angle),velocity=bits(velocity),epsilon=eps,acceleration=0,damping=bits(1.))
    # Distinguish both strict settling thresholds and their adjacent f32 values.
    for target,delta,velocity in itertools.product((0,17),(-2.000000238418579,-2.,-1.9999998807907104,-1.5,-1.,-.5,0.,.5,1.,1.5,1.9999998807907104,2.,2.000000238418579),(-1.0000001192092896,-1.,-.9999999403953552,0.,.9999999403953552,1.,1.0000001192092896)):
        yield Case(target=target,angle=bits(target+delta),velocity=bits(velocity),acceleration=0,timestep=0,group=0)

def main():
    target_packet.prepare()
    images,helpers=load();visits=set();count=0
    for c in cases():
        m=compare(c,images,helpers);visits.update(m.visits);count+=1
    callers=0
    for axis,handle,mutation,velocity,phase in itertools.product((0,8),(0,65535),range(4),(0,bits(-2.)),(0,8)):
        compare(Case(axis=axis,handle=handle,mutation=mutation,velocity=velocity,phase=phase),images,helpers);callers+=1
    controls=[]
    for label,index,word,c in[
        ('wrong-target-width',14,0x00027DC0,Case(target=511,group=0)),
        ('wrong-captured-acceleration',10,0x460A3100,Case()),
        ('wrong-bounce-damping',5,0xC4840080,Case(angle=bits(10.),velocity=bits(10.),target=17)),
    ]:
        bad=list(images[0]);bad[index]=word
        try:compare(c,(tuple(bad),tuple(bad)),helpers)
        except(AssertionError,KeyError):controls.append(label)
        else:raise AssertionError(('Ineffective control',label))
    bad=list(images[2]);assert bad[111]==0xC7A00030;bad[111]=0x44800000
    try:compare(Case(angle=bits(14.),target=17,velocity=0,acceleration=0,timestep=0,group=0),(images[0],images[1],tuple(bad)),helpers)
    except AssertionError:controls.append('wrong-inserted-branch-landing-error')
    else:raise AssertionError('Ineffective inserted-word execution control')
    q=dict(function=r.FN,phase='original-raw-canonical-helper-gate',direct_cases=count,direct_executions=count*3,caller_cases=callers,caller_executions=callers*3,executions=(count+callers)*3,original_words=150,raw_words=145,raw_frame=64,original_frame=64,all_original_reached_words=len(set(range(ENTRY,ENTRY+600,4))&visits),unreached_original_words=[hex(p)for p in sorted(set(range(ENTRY,ENTRY+600,4))-visits)],original_angle_helper_words=24,original_sound_helper_words=120,original_complete_wrappers=2,all_o32_results_public_bytes_and_calls_agree=True,effective_controls=controls,canonical_complete_state_equal=True,source_SHA256=hashlib.sha256((r.O/'selected-source.c').read_bytes()).hexdigest(),source_installed=target_packet.installed(),matching_credit=0,scope='Finite normal-or-zero arithmetic, ordinary disjoint public objects, original helper ISA with bounded nested audio APIs; this execution gate alone does not establish all-path role equivalence or the linked image')
    (r.O/'replay-semantic-guest-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
    return q
