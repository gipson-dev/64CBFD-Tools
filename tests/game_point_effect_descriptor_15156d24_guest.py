"""Independent descriptor model, ordinary guest execution and original RNG/call chain."""
from dataclasses import dataclass,replace
import itertools,json,struct
from tools.experiments import game_point_effect_descriptor_15156d24_compile as r
from tools.experiments import game_point_effect_descriptor_15156d24_packet as target_packet
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.game_interpolated_particle_emitter_150d1204_guest import arithmetic,fp
from tools.tests.test_game_random_selector_outputs_match import next_seed,SEEDS
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
ENTRY,COPY,RNG,FRNG,CTOR=0x15156D24,0x10022EC0,0x150ADA20,0x150ADA68,0x151568F8
WIDE,WRAPPER,PACKET,PARENT,EFFECT=0x151539B4,0x15130374,0x15130280,0x15156B54,0x151602C0
POINT,OUT,OWNER,TABLE,SEED,FACTOR=0x30000,0x50000,0x60000,0x800DCA30,0x800885B0,0x8009F740
GLOBALS=tuple(range(0x800A6040,0x800A6054,4))
bits,flt=fp.bits,fp.floating
u32=lambda x:x&0xFFFFFFFF
put=lambda m,p,v,n=4:m.update(zip(range(p,p+n),(v&((1<<(8*n))-1)).to_bytes(n,'big')))
get=lambda m,p,n=4:int.from_bytes(bytes(m[p+i]for i in range(n)),'big')
public=lambda m:{p:v for p,v in m.items()if not STACK-4096<=p<STACK+4096}
# Independent layout transcription from original stores and consumer field widths.
FIXED={0xC:(10,2),0xE:(30,2),0x10:(0,2),0x12:(-63,2),0x14:(255,2),0x16:(128,2),
       0x32:(5,2),0x34:(10,2),0x36:(0x1601,2),0x40:(100,1),0x41:(155,1),0x42:(4,2),0x44:(63,2),
       0x46:(0,1),0x47:(43,1),0x48:(0x1A01,2),0x4C:(0x200005,4),0x50:(0,4),0x58:(0,4),0x5C:(0,4),
       0x74:(4,2),0x76:(63,2),0x78:(22,2),0x7C:(bits(1.25),4),0x84:(4,1),0x85:(4,1),
       0x86:(255,1),0x87:(255,1),0x88:(1,1),0x89:(1,1),0x8A:(255,1),0x8B:(255,1),0x8C:(255,1)}
FIXED.update({0x28+i:(9 if i==8 else 255,1)for i in range(9)})
FIXED.update({0x60+i:(255,1)for i in range(9)})
WORDS=(0,4,8,0x18,0x1C,0x20,0x24,0x38,0x3C,0x4C,0x50,0x58,0x5C,0x6C,0x70,0x7C,0x80)
HALVES=(0xC,0xE,0x10,0x12,0x14,0x16,0x32,0x34,0x36,0x42,0x44,0x48,0x54,0x74,0x76,0x78)
PADDING=(0x31,0x4A,0x4B,0x56,0x57,0x69,0x6A,0x6B,0x7A,0x7B,0x8D,0x8E,0x8F)
@dataclass(frozen=True)
class Case:
    integers:tuple=(0xFFFFFFFF,0x80000000,1,1)
    sample:int=bits(.5)
    constants:tuple=tuple(bits(x)for x in(.25,1.,2.,3.,4.))
    position:tuple=(0x3FA00000,0xC0200000,0x40800000)
    slot:int=0xE1;alias:int=0;mutation:int=0;phase:int=0;seed:int=0;fcsr:int=0
def pointer(c):return POINT if c.alias==0 else GLOBALS[0]if c.alias==1 else GLOBALS[2]
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-4096,4096)}
    for p,n in((POINT,16),(OUT,32),(GLOBALS[0],28),(OWNER,64),(TABLE,480)):
        m.update({p+i:(i*29+c.seed*37+91)&255 for i in range(n)})
    for i,v in enumerate(c.position):put(m,POINT+4*i,v)
    for p,v in zip(GLOBALS,c.constants):put(m,p,v)
    return m
def effect(m,c,target,ordinal=0):
    if target==RNG and ordinal==0 and c.mutation&1:
        for p,v in zip(GLOBALS,(11.,12.,13.,14.,15.)):put(m,p,bits(v))
        for i in range(3):put(m,pointer(c)+4*i,bits(40.+i))
    if target==FRNG and c.mutation&2:
        for p,v in zip(GLOBALS,(-1.,-2.,-3.,-4.,-5.)):put(m,p,bits(v))
        for i in range(3):put(m,pointer(c)+4*i,bits(-20.-i))
    if target in(CTOR,PACKET):put(m,OUT,0x13579BDF)
def expected_packet(initial,c,integers=None,sample=None,home=None):
    home=STACK+c.phase if home is None else home;p=home-144;packet={p+i:initial[p+i]for i in range(144)}
    for i in range(12):packet[p+i]=initial[pointer(c)+i]
    for off,(v,n)in FIXED.items():put(packet,p+off,v,n)
    constants=[get(initial,a)for a in GLOBALS]
    for off,v in zip((0x20,0x24,0x18,0x1C,0x38,0x3C),(constants[0],constants[0],*constants[1:])):put(packet,p+off,v)
    values=c.integers if integers is None else integers;sample=c.sample if sample is None else sample
    put(packet,p+0x54,values[0]%3+7,2)
    product,f1=arithmetic(sample,bits(150.),2,c.fcsr&3);value,f2=arithmetic(product,bits(196.),0,c.fcsr&3)
    put(packet,p+0x6C,value);put(packet,p+0x70,value)
    put(packet,p+0x80,0xE01|(0x40 if values[2]&1 else 0)|(0x80 if values[3]&1 else 0))
    status=((c.fcsr&~0x3F000)|f1)&~0x3F000
    return bytes(packet[p+i]for i in range(144)),status|f2
def reference(initial,c):
    m=dict(initial);p=STACK+c.phase-144;calls=[(COPY,(p,pointer(c),12))];packet,fcsr=expected_packet(initial,c)
    for ordinal in range(2):calls.append((RNG,()));effect(m,c,RNG,ordinal)
    calls.append((FRNG,()));effect(m,c,FRNG)
    for ordinal in range(2,4):calls.append((RNG,()));effect(m,c,RNG,ordinal)
    calls.append((CTOR,(p,c.slot&255),packet));effect(m,c,CTOR)
    return m,calls,packet,fcsr
class Oracle(FactoryOracle):
    def __init__(self,words,m,c,entry=ENTRY,connected=None,arguments=None):
        self.ordinal=0;self.home=STACK+c.phase;self.observed=[];self.seed_observations=[];self.fcsr=c.fcsr
        super().__init__(words,m,c,entry=entry,s={},connected=connected,arguments=(pointer(c),c.slot)if arguments is None else arguments)
    def execute(self,w):
        op,rs,rt,rd,sh,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        inside=RNG<=self.current_pc<RNG+72 or FRNG<=self.current_pc<FRNG+100
        if op in(55,63):
            prior=self.own_instruction;self.own_instruction=True
            try:
                a=u32(self.r[rs]+((w&65535)^32768)-32768);assert a%8==0
                if op==55:self.r[rt]=self.get(a,8)
                else:self.put(a,self.r[rt],8)
            finally:self.own_instruction=prior
        elif op==0 and fn in(56,58,60,62,63):
            v=self.r[rt]&((1<<64)-1)
            if fn in(56,60):v<<=sh+(32 if fn==60 else 0)
            elif fn in(58,62):v>>=sh+(32 if fn==62 else 0)
            else:v=(v if v<1<<63 else v-(1<<64))>>(sh+32)
            self.r[rd]=v&((1<<64)-1)
        elif op==0 and fn in(37,38)and inside:self.r[rd]=(self.r[rs]|self.r[rt])if fn==37 else(self.r[rs]^self.r[rt])
        elif op==0 and fn==27:
            left,right=u32(self.r[rs]),u32(self.r[rt]);assert right;self.lo,self.hi=left//right,left%right
        elif op==17 and rs==16 and fn in(0,1,2):
            self.f[sh],flags=arithmetic(self.f[rd],self.f[rt],fn,self.fcsr&3);self.fcsr=(self.fcsr&~0x3F000)|flags
        elif op==17 and rs==20 and fn==32:self.f[sh]=bits(float(((self.f[rd]&0xFFFFFFFF)^0x80000000)-0x80000000));self.fcsr&=~0x3F000
        else:
            before=self.r[:];super().execute(w)
            if inside:
                dest=rt if op in(9,12,13,15,35)else rd if op==0 else None
                for i,v in enumerate(before):
                    if i!=dest and v>0xFFFFFFFF:self.r[i]=v
        self.r[0]=0
    def record_call(self,t):
        counts={ENTRY:2,COPY:3,RNG:0,FRNG:0,CTOR:2,WIDE:2,WRAPPER:5,PACKET:6,EFFECT:11};assert t in counts,hex(t)
        args=tuple(map(u32,self.arguments(counts[t])));item=(t,args)
        if t==ENTRY:self.home=self.r[29]
        if t in(RNG,FRNG)and SEED in self.memory:self.seed_observations.append(get(self.memory,SEED,8))
        if t==CTOR:item+=(bytes(self.memory[args[0]+i]for i in range(144)),)
        if t==WIDE:item+=(bytes(self.memory[args[0]+i]for i in range(72)),)
        if t in(WRAPPER,PACKET):item+=(bytes(self.memory[args[0]+i]for i in range(0x70)),)
        self.observed.append(item);self.calls.append((t,args));self.events.append(('CALL',t,args))
    def hook(self,t):
        args=self.calls[-1][1];answer=0xDEADBEEF
        if t==COPY:
            assert args[2]==12
            data=bytes(self.memory[args[1]+i]for i in range(12))
            for i,b in enumerate(data):self.memory[args[0]+i]=b
            answer=args[0]
        elif t==RNG:effect(self.memory,self.case,t,self.ordinal);answer=self.case.integers[self.ordinal%4];self.ordinal+=1
        elif t==FRNG:effect(self.memory,self.case,t);answer=self.case.sample
        elif t in(CTOR,PACKET):effect(self.memory,self.case,t);answer=OUT
        elif t in(WIDE,EFFECT):put(self.memory,OUT+4,0x2468ACE0)
        else:raise AssertionError(hex(t))
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xA5000000+i
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi=self.lo=0xA5000010;self.r[2]=u32(answer)
        if t==FRNG:self.f[0]=answer
def truth():return struct.unpack('>156I',(r.O/'original-func_15156D24.bin').read_bytes())
def load(label='selected'):
    blob,refs=r.payload((target_packet.ROOT/target_packet.MANIFEST['object']if label=='production'else r.O/(label+'-owner.o')),r.FN);syms={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
    return tuple(r.bound_blob(blob,refs,syms))
def corpus():
    for slot in range(256):yield Case(slot=slot,seed=slot)
    for seed,(first,bits2,alias,mode,phase)in enumerate(itertools.product((0,1,2,3,0x7FFFFFFF,0x80000000,0xFFFFFFFF),range(4),range(3),(0,1,2,3),(0,8))):
        yield Case(integers=(first,u32(~first),bits2&1,bits2>>1),alias=alias,mutation=mode,phase=phase,seed=seed)
    for sample,rm in itertools.product((0,0x80000000,bits(.1),bits(1.),bits(-1.),0x7F800000,0x7FC12345),range(4)):
        yield Case(sample=sample,fcsr=rm,position=(0x7FC54321,0x80000000,0x7F800000))
def compare(c,images):
    initial=fixture(c);expected,calls,packet,fcsr=reference(initial,c);models=[]
    for label,words in images:
        m=Oracle(words,initial,c).run()
        assert m.observed==calls,('Calls/packet',label,c,m.observed,calls)
        assert public(m.memory)==public(expected),('Public',label,c)
        assert m.fcsr==fcsr,('FCSR',label,c,m.fcsr,fcsr);models.append(m)
    traces=[[e for e in m.trace if not STACK-4096<=e[1]<STACK+4096]for m in models]
    assert all(t==traces[0]for t in traces),('Public access order',c)
    return models
def connected_screen(images):
    elf=(r.B/'conker/build/conker.us.elf').read_bytes();code={}
    for fn in('func_150ADA20','func_150ADA68','func_151568F8','func_15130374'):
        entry=int(fn[5:],16);blob=(r.O/('original-'+fn+'.bin')).read_bytes();at=elf_slot_offset(elf,entry,len(blob))
        if fn in('func_150ADA20','func_150ADA68','func_15130374'):assert elf[at:at+len(blob)]==blob
        code.update(zip(range(entry,entry+len(blob),4),struct.unpack('>%dI'%(len(blob)//4),blob)))
    rom=(r.R/'conker/conker.us.bin').read_bytes();copy=rom[0x22EC0:0x22EEC];code.update(zip(range(COPY,COPY+44,4),struct.unpack('>11I',copy)))
    factor=struct.unpack_from('>I',elf,elf_slot_offset(elf,FACTOR,4))[0];assert factor==0x37800080
    parent=struct.unpack('>116I',(r.O/'original-func_15156B54.bin').read_bytes());executions=0;coverage=set()
    for seed,phase,with_parent in itertools.product(SEEDS,(0,8),(False,True)):
        c=Case(phase=phase);initial=fixture(c);put(initial,SEED,seed,8);put(initial,FACTOR,factor)
        if with_parent:
            for i in range(30):
                for j in range(3):put(initial,TABLE+16*i+4*j,bits(2.25+i+j))
            put(initial,OWNER+0x2C,0,2);put(initial,OWNER+0x28,1,2);put(initial,OWNER+0x2A,7,2)
            initial[OWNER+0xC]=225;initial[OWNER+1]=135;put(initial,0x800BE9E4,1)
        models=[]
        for label,words in images:
            allcode=dict(code);allcode.update(zip(range(ENTRY,ENTRY+len(words)*4,4),words))
            if with_parent:allcode.update(zip(range(PARENT,PARENT+464,4),parent))
            m=Oracle(parent if with_parent else words,initial,c,entry=PARENT if with_parent else ENTRY,connected=allcode,arguments=(OWNER,)if with_parent else None).run()
            observations=[];v=seed
            for _ in range(10 if with_parent else 5):observations.append(v);v=next_seed(v)
            assert m.seed_observations==observations and get(m.memory,SEED,8)==v
            if not with_parent:
                vals=[];v=seed
                for _ in range(5):v=next_seed(v);vals.append(v&0xFFFFFFFF)
                sample,_=arithmetic(bits(float(vals[2]&65535)),factor,2)
                wanted,_=expected_packet(initial,c,integers=(vals[0],vals[1],vals[3],vals[4]),sample=sample)
                packet=next(x[2]for x in m.observed if x[0]==CTOR);assert packet==wanted
            assert any(x[0]==WIDE for x in m.observed)and any(x[0]==PACKET for x in m.observed)
            models.append(m);coverage.update(m.visits);executions+=1
        assert all(m.observed==models[0].observed and public(m.memory)==public(models[0].memory)and m.fcsr==models[0].fcsr for m in models)
    assert all(RNG+4*i in coverage for i in range(18))and all(FRNG+4*i in coverage for i in range(25))
    return executions
def main():
    target_packet.prepare()
    label='production'if target_packet.installed()else'selected'
    images=[('original',truth()),(label,load(label))];cases=0
    for c in corpus():compare(c,images);cases+=1
    controls=[]
    for label,i,w in(('wrong-tail-byte',47,0xA3A000A4),('wrong-duration-modulus',84,0x24010004),('wrong-unused-draw-target',98,0x00000000),('wrong-float-product',109,0x46100480)):
        bad=list(truth());bad[i]=w
        try:compare(Case(),[(label,tuple(bad))])
        except(AssertionError,KeyError):controls.append(label)
        else:raise AssertionError(('Ineffective guest control',label))
    executions=connected_screen(images)
    q=dict(function=r.FN,cases=cases,executions=cases*2,connected_original_RNG_constructor_and_parent_executions=executions,
        four_integer_and_one_float_draws=True,all144_descriptor_bytes_including13_retained_bytes_checked=True,
        all_slot_bytes_and_three_point_alias_layouts=True,all_rounding_modes=True,public_access_order_equal=True,
        original_integer_RNG_words=18,original_float_RNG_words=25,seed_transitions_per_connected_case=[5,10],
        original_memcpy_words=11,original_constructor_words=151,original_parent_words=116,
        constructor_wide_and_allocator_leaves_bounded=True,effective_controls=controls,all_input_proof=False,
        native_execution=False,source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-semantic-guest-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
