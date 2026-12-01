"""Independent descriptor/payload model, original RNG/allocation/copy and caller."""
from dataclasses import dataclass,replace
import itertools,json,struct
from tools.experiments import game_paired_oscillation_constructor_15159890_compile as r
from tools.experiments import game_paired_oscillation_constructor_15159890_packet as target_packet
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_random_colored_effect_descriptor_oracle import Oracle as RngInstructions
from tools.tests.test_game_random_selector_outputs_match import next_seed,SEEDS
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.game_view_render_pass_oracle import STACK

ENTRY=0x15159890;CALLER=0x15159BB0;RNG=0x150ADA20;RF=0x150ADA68
FACTORY=0x151303BC;WRAPPER=0x15130374;CORE=0x15130280;ALLOC=0x15167A68;COPY=0x10022EC0
INPUT=0x30000;VELOCITY=0x30100;OUTPUT=0x50000;PARAMS=0x60000;SEED=0x800885B0;SCALE=0x8009F740
CONSTANTS=(0x3E19999A,0x3E19999A,0x3DCCCCCD,0x3DA3D70A,0x3DCCCCCD,0x3DA3D70A,0x3A83126F)
INTS=(0,1,0xFFFFFFFF,0x80000000,24,25,100,101,4,5,0x7FFFFFFF)
FLOATS=(0.0,0.25,0.5,0.75,1.0,-0.0,-0.125,1.125)
ORDER=(RNG,RNG,RNG,RNG,RF,RNG,RNG,RF,RF,RNG,RNG,RF,RF,RF)
data=lambda m,p,n:bytes(m[p+i]for i in range(n))
get=lambda m,p,n=4:int.from_bytes(data(m,p,n),'big')
put=lambda m,p,v,n=4:m.update(zip(range(p,p+n),(v&((1<<(8*n))-1)).to_bytes(n,'big')))
public=lambda m:{p:v for p,v in m.items()if not STACK-4096<=p<STACK+4096}
f32=lambda x:floating(bits(x))

@dataclass(frozen=True)
class Case:
    seed:int=0;phase:int=0;success:int=1;mutation:int=0;connected:bool=False;wrapped:bool=False

def pointers(c):
    home=STACK+c.phase
    return(home-12,home-24)if c.wrapped else(INPUT,VELOCITY)

def fixture(c):
    m={STACK+i:(i*17+c.seed*13+0xA5)&255 for i in range(-4096,4096)}
    for p,n in((INPUT,12),(VELOCITY,12),(OUTPUT,256),(PARAMS,32)):
        m.update({p+i:(i*29+c.seed*37+91)&255 for i in range(n)})
    for i in range(3):
        values=(0,0x80000000,1,0x7F800000,0xFF800000,0x7FC12345,0x7FA54321,0x7F7FFFFF)
        put(m,INPUT+4*i,values[(c.seed+i)%8]);put(m,VELOCITY+4*i,values[(c.seed+i+3)%8])
    for i,v in enumerate(CONSTANTS):put(m,0x800A63A8+4*i,v)
    put(m,SEED,c.seed,8);put(m,SCALE,bits(1.0/65535.0));return m

def provider_effect(m,c,ordinal):
    if c.mutation&1 and ordinal==0:
        for p in pointers(c):
            for i in range(12):m[p+i]^=(i*7+0x5B)&255
    if c.mutation&2:
        for i in range(7):put(m,0x800A63A8+4*i,bits((i+ordinal+1)*0.015625))

def reference(initial,c):
    m=dict(initial);home=STACK+c.phase-(48 if c.wrapped else 0);p=home-156;d=home-112
    pos,vel=pointers(c)
    if c.wrapped:
        for i in range(3):put(m,pos+4*i,get(m,INPUT+4*i));put(m,vel+4*i,0)
    for off,v,n in((0,0x200005,4),(4,0,4),(8,0xC01,2),(12,0,4),(16,0,4),(28,255,1),(29,47,1),(34,0,2),(36,0,4),(88,0x3207,4),(96,5,1),(97,5,1),(98,4,1),(99,255,1)):
        put(m,d+off,v,n)
    for i in range(7):put(m,d+20+i,0,1)
    for i in range(3):put(m,d+48+4*i,get(m,pos+4*i));put(m,d+60+4*i,0);put(m,d+72+4*i,get(m,vel+4*i))
    for i in(4,5,24,25):put(m,p+i,0,1)
    for off,value in((16,4.0),(20,0.25),(36,1000.0)):put(m,p+off,bits(value))
    ni=nf=ordinal=0
    def random(integer=True):
        nonlocal ni,nf,ordinal
        provider_effect(m,c,ordinal);ordinal+=1
        if c.connected:
            seed=next_seed(get(m,SEED,8));put(m,SEED,seed,8)
            result=seed&0xFFFFFFFF if integer else f32(float(seed&65535)*floating(get(m,SCALE)))
        elif integer:result=INTS[(ni+c.seed)%len(INTS)]
        else:result=FLOATS[(nf+c.seed)%len(FLOATS)]
        if integer:ni+=1
        else:nf+=1
        return result
    if random()&1:put(m,d+88,get(m,d+88)|64)
    if random()&1:put(m,d+88,get(m,d+88)|128)
    put(m,d+10,random()%25+30,2);put(m,d+30,30,2);put(m,d+32,8,2)
    put(m,d+27,random()%101+100,1)
    scale=f32(f32(random(False)*20.0)+49.0)
    for at in(d+40,p,d+44):put(m,at,bits(scale))
    put(m,p+6,random()%5+4,1);put(m,p+7,random()%5+4,1)
    for off,constant in((8,0x800A63A8),(12,0x800A63AC)):
        value=random(False);put(m,p+off,bits(f32(f32(f32(value*.25)+floating(get(m,constant)))*floating(get(m,p)))))
    put(m,p+26,random()%5+4,1);put(m,p+27,random()%5+4,1)
    for off,constant in((28,0x800A63B0),(32,0x800A63B8)):
        value=random(False);put(m,p+off,bits(f32(f32(f32(value*floating(get(m,constant)))+floating(get(m,constant+4)))*floating(get(m,p)))))
    value=random(False);put(m,d+84,bits(f32(f32(f32(value*254.0)+108.0)*floating(get(m,0x800A63C0)))))
    descriptor,payload=data(m,d,112),data(m,p,40)
    if c.success:
        m.update(zip(range(OUTPUT+16,OUTPUT+128),descriptor));m[OUTPUT+0x9C]=0
        m.update(zip(range(OUTPUT+0xA8,OUTPUT+0xD0),payload))
    return m,descriptor,payload

class Oracle(RngInstructions):
    def __init__(self,words,m,c,connected=None):
        self.ni=self.nf=self.ordinal=0;self.descriptors=[];self.payloads=[];self.target_calls=[]
        args=(0,0,get(m,INPUT+8),0x8BADF00D,0x81234567,0xFEDCBA98,PARAMS)if c.wrapped else(INPUT,VELOCITY,0x8BADF00D,0xFEDCBA98)
        FactoryOracle.__init__(self,words,m,c,entry=CALLER if c.wrapped else ENTRY,s={},connected=connected,arguments=args)
        if c.wrapped:self.f[12]=get(m,INPUT);self.f[14]=get(m,INPUT+4)
        self.before_r=self.r[:];self.before_f=self.f[:]
    def record_call(self,t):
        counts={ENTRY:4,RNG:0,RF:0,FACTORY:3,WRAPPER:5,CORE:6,ALLOC:6,COPY:3};assert t in counts,hex(t)
        args=tuple(x&0xFFFFFFFF for x in self.arguments(counts[t]));self.calls.append((t,args))
        if t==ENTRY:self.target_calls.append(args)
        if t in(RNG,RF):
            provider_effect(self.memory,self.case,self.ordinal);self.ordinal+=1
            if t==RNG:self.ni+=1
            else:self.nf+=1
        if t==FACTORY:
            assert args==(STACK+self.case.phase-(48 if self.case.wrapped else 0)-112,2,40),('Factory ABI',args)
            self.descriptors.append(data(self.memory,args[0],112))
        if t==COPY and args[2]==40:self.payloads.append(data(self.memory,args[1],40))
    def hook(self,t):
        c=self.case;a=self.calls[-1][1]
        if t==RNG:value=INTS[(self.ni-1+c.seed)%len(INTS)]
        elif t==RF:value=bits(FLOATS[(self.nf-1+c.seed)%len(FLOATS)])
        elif t in(FACTORY,ALLOC):
            value=OUTPUT if c.success else 0
            if value and t==FACTORY:
                self.memory.update(zip(range(value+16,value+128),self.descriptors[-1]));self.memory[value+0x9C]=0
        else:
            assert t==COPY;src=data(self.memory,a[1],a[2]);self.memory.update(zip(range(a[0],a[0]+a[2]),src));value=a[0]
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011
        if t==RF:self.f[0]=value
        else:self.r[2]=value

def truth():return struct.unpack('>200I',(r.O/'original-func_15159890.bin').read_bytes())
def load(label='selected'):
    if label=='selected'and target_packet.installed():label='production'
    raw,refs=r.payload((target_packet.ROOT/target_packet.MANIFEST['object']if label=='production'else r.O/(label+'-owner.o')),r.FN)
    syms={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
    return tuple(r.bound_blob(raw,refs,syms))
def helper_code():
    code={}
    for fn,entry,n in(('func_150ADA20',RNG,18),('func_150ADA68',RF,25),('func_151303BC',FACTORY,12),('func_15130374',WRAPPER,18),('func_15130280',CORE,61),('memcpy',COPY,11)):
        words=struct.unpack('>'+str(n)+'I',(r.O/('original-'+fn+'.bin')).read_bytes());code.update(zip(range(entry,entry+4*n,4),words))
    return code
def compare(c,images):
    initial=fixture(c);wanted,descriptor,payload=reference(initial,c);models=[]
    for label,words in images:
        code=helper_code()if c.connected else{}
        if c.wrapped:
            code.update(zip(range(ENTRY,ENTRY+4*len(words),4),words));words=struct.unpack('>22I',(r.O/'original-func_15159BB0.bin').read_bytes())
        m=Oracle(words,initial,c,code).run()
        assert m.descriptors==[descriptor],('Descriptor',label,c,[(i,a,b)for i,(a,b)in enumerate(zip(m.descriptors[0],descriptor))if a!=b])
        assert m.payloads==([payload]if c.success else[]),('Payload',label,c)
        assert public(m.memory)==public(wanted),('Public',label,c)
        assert m.r[2]==(OUTPUT if c.success else 0),('Pointer return',label,c)
        assert tuple(t for t,a in m.calls if t in(RNG,RF))==ORDER
        assert [n for n in (*range(16,24),30)if m.r[n]!=m.before_r[n]]==[]
        assert m.f[20:]==m.before_f[20:]and m.r[29]==STACK+c.phase
        if c.wrapped:assert m.target_calls==[(*pointers(c),initial[PARAMS+12],initial[PARAMS+1])]
        models.append(m)
    assert all((m.memory,m.r,m.f,m.hi,m.lo,m.calls,m.trace)==(models[0].memory,models[0].r,models[0].f,models[0].hi,models[0].lo,models[0].calls,models[0].trace)for m in models)
    return models
def corpus():
    for seed,phase,success,mutation in itertools.product(range(16),(0,8),(0,1),range(4)):yield Case(seed,phase,success,mutation)

def caller_window_screen():
    from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
    start,end,table=0x15134B78,0x15134BF4,0x80089AFC
    window=struct.unpack('>31I',(r.O/'original-spawn-window.bin').read_bytes());assert window[-2:]==(0x0320F809,0)
    rom=(r.R/'conker/conker.us.bin').read_bytes()
    class CallerOracle(Oracle):
        def record_call(self,t):
            if t==CALLER:
                a=(self.f[12],self.f[14],self.r[6],self.r[7],*self.arguments(7)[4:])
                assert a==(bits(1.5),bits(.25),bits(5.5),bits(2.),bits(-3.),bits(4.),PARAMS),a
                self.calls.append((t,a));return
            super().record_call(t)
    executions=0;controls=[]
    def run(words,c,slot=2):
        initial=fixture(c)
        for i,v in enumerate((1.5,.25,5.5)):put(initial,INPUT+4*i,bits(v))
        initial.update({PARAMS+i:(i*7+0xA5)&255 for i in range(64)});initial[PARAMS+0x27]=slot
        put(initial,PARAMS+0x1C,bits(2.))
        home=STACK+c.phase
        for off,v in((0x90,1.),(0x94,2.),(0x98,3.),(0x8C,4.)):put(initial,home+off,bits(v))
        for i in range(7):put(initial,table+4*i,struct.unpack_from('>I',rom,0x22E5BC+4*i)[0])
        wanted,descriptor,payload=reference(initial,c)
        code=helper_code();code.update(zip(range(ENTRY,ENTRY+4*len(words),4),words));code.update(zip(range(CALLER,CALLER+88,4),struct.unpack('>22I',(r.O/'original-func_15159BB0.bin').read_bytes())));code[end]=0
        m=CallerOracle(window,initial,c,code)
        # Start at the actual enclosing function's already-established frame.
        m.entry=start;m.code={**code,**dict(zip(range(start,end,4),window))};m.code=WindowCode(m.code,m);m.code.ends=(end,)
        m.r[16]=PARAMS;m.r[17]=table
        for reg,value in((0,.125),(20,.25),(22,4.),(24,.5),(26,.75),(28,2.),(30,-3.)):m.f[reg]=bits(value)
        m.before=m.r[:];m.before_f=m.f[:];m.saved_f=m.f[20:].copy()
        try:m.run()
        except WindowBoundary:pass
        else:raise AssertionError('Missing caller continuation')
        assert m.descriptors==[descriptor]and m.payloads==([payload]if c.success else[])
        assert public(m.memory)==public(wanted)and m.r[2]==(OUTPUT if c.success else 0)
        assert m.r[16]==PARAMS and m.r[17]==table and m.r[29]==home and m.f[20:]==m.before_f[20:]
        return m
    for seed,phase,success,mutation in itertools.product(SEEDS,(0,8),(0,1),(0,2)):
        c=Case(seed,phase,success,mutation,True,True);a=run(truth(),c);b=run(load(),c)
        assert(a.memory,a.r,a.f,a.calls,a.trace)==(b.memory,b.r,b.f,b.calls,b.trace);executions+=2
    try:run(truth(),Case(connected=True,wrapped=True),slot=1)
    except(AssertionError,KeyError):controls.append('wrong-table-slot')
    else:raise AssertionError('Ineffective table control')
    return dict(executions=executions,caller_words=31,indirect_JALR='0x15134BEC',table='D_80089AFC[2]',mixed_float_stack_ABI=True,all_original_helpers_connected=True,effective_controls=controls,complete_parent_not_claimed=True)

def main():
    target_packet.prepare()
    label='production'if target_packet.installed()else'selected'
    images=[('original',truth()),(label,load(label))];cases=0
    for c in corpus():compare(c,images);cases+=1
    connected=wrapped=0
    for seed,phase,success,mutation in itertools.product(SEEDS,(0,8),(0,1),(0,3)):
        for caller in(False,True):
            compare(Case(seed,phase,success,mutation,True,caller),images)
            if caller:wrapped+=2
            else:connected+=2
    controls=[]
    original=truth();div=next(i for i,w in enumerate(original)if w==0x0041001B)
    length=next(i for i,w in enumerate(original)if w==0x24060028)
    for name,index,value in(('wrong-flags',8,0x37180004),('signed-remainder',div,0x0041001A),('wrong-payload-length',length,0x24060027),('wrong-return',195,0x00001025)):
        bad=list(truth());bad[index]=value
        try:compare(Case(seed=0,success=1),[(name,bad)])
        except(AssertionError,KeyError):controls.append(name)
        else:raise AssertionError(('Ineffective guest control',name))
    window=caller_window_screen()
    q=dict(function=r.FN,cases=cases,executions=cases*2,connected_original_helpers_executions=connected,original_spawn_window=window,
        original_caller_and_helpers_executions=wrapped,all112_descriptor_and40_payload_bytes=True,
        all16_untouched_descriptor_bytes_seeded_and_copied=True,snapshot_input_vectors_before_providers=True,
        provider_mutations_and_global_constant_read_lifetimes=True,unsigned_moduli_and_exact_binary32_order=True,
        saved_GPR_FPR_and_SP_preserved=True,pointer_or_null_return=True,identical_complete_guest_states=True,
        effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-semantic-guest-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
