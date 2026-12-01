"""Independent packet mapping, provider mutations, slot ABI and wrapper return."""
from dataclasses import dataclass,replace
from tools.experiments import game_paired_packet_constructor_151568f8_compile as r
from tools.experiments import game_paired_packet_constructor_151568f8_packet as target_packet
import sys
g=sys.modules[__name__]
from tools.tests import game_point_effect_descriptor_15156d24_guest as d
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
import itertools,json,struct
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK

ENTRY,WIDE,WRAPPER,ALLOCATOR=0x151568F8,0x151539B4,0x15130374,0x15130280
INPUT,OUTPUT=0x30000,0x50000
u32=lambda x:x&0xFFFFFFFF
data=lambda m,p,n:bytes(m[p+i]for i in range(n))
put=lambda m,p,v,n=4:m.update(zip(range(p,p+n),(v&((1<<(8*n))-1)).to_bytes(n,'big')))
get=lambda m,p,n=4:int.from_bytes(data(m,p,n),'big')
public=lambda m:{p:v for p,v in m.items()if not STACK-4096<=p<STACK+4096}
# Independent source/destination field transcription from retail loads and stores.
WIDE_FIELDS=[(0,0x0C,2),(2,0x0E,2),(4,0,12),
 (0x10,0x10,2),(0x14,0x14,2),(0x12,0x12,2),(0x16,0x16,2),
 (0x18,0x18,4),(0x1C,0x1C,4),(0x20,0x20,4),(0x24,0x24,4),
 *[(0x28+i,0x28+i,1)for i in range(9)],
 (0x32,0x32,2),(0x34,0x34,2),(0x36,0x36,2),(0x38,0x38,4),(0x3C,0x3C,4),
 (0x40,0x40,1),(0x41,0x41,1),(0x42,0x42,2),(0x44,0x44,2),(0x46,0x46,1)]
RADIAL_FIELDS=[(0x1D,0x47,1),(8,0x48,2),(4,0x50,4),(0,0x4C,4),(0xC,0x58,4),(0x10,0x5C,4),
 *[(0x14+i,0x60+i,1)for i in range(7)],(0x30,0,12),(0x58,0x80,4),
 (0x1B,0x67,1),(0x1C,0x68,1),(0x62,0x86,1),(0x63,0x87,1),
 (0x1E,0x74,2),(0x20,0x76,2),(0x60,0x84,1),(0x61,0x85,1),
 (0x22,0x78,2),(0x24,0x7C,4),(0xA,0x54,2),(0x28,0x6C,8)]
WIDE_INITIALIZED=sorted({d+i for d,s,n in WIDE_FIELDS for i in range(n)})
RADIAL_INITIALIZED=sorted({d+i for d,s,n in RADIAL_FIELDS for i in range(n)}|set(range(0x48,0x58)))
assert len(WIDE_INITIALIZED)==70 and len(RADIAL_INITIALIZED)==84

@dataclass(frozen=True)
class Case:
    seed:int=0;slot:int=0xE1;mutation:int=0;answer:int=OUTPUT;phase:int=0;stack_input:bool=False

def pointer(c):return STACK+c.phase+24 if c.stack_input else INPUT
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+0xA5)&255 for i in range(-4096,4096)}
    m.update({INPUT+i:(i*29+c.seed*37+91)&255 for i in range(144)})
    m.update({OUTPUT+i:0xCC for i in range(16)})
    for i in range(144):m[pointer(c)+i]=(i*29+c.seed*37+91)&255
    # Cover all FP payload classes without performing arithmetic on them.
    for i,off in enumerate((0,4,8,0x18,0x1C,0x20,0x24,0x38,0x3C,0x6C,0x70,0x7C)):
        values=(0,0x80000000,1,0x7F800000,0xFF800000,0x7FC12345,0x7FA54321,0x7F7FFFFF)
        put(m,pointer(c)+off,values[(c.seed+i)%len(values)])
    return m

def provider_effect(m,c,target):
    if target==WIDE:
        put(m,OUTPUT,0x13579BDF)
        if c.mutation&1:
            for i in range(144):m[pointer(c)+i]^=(i*3+0x5A)&255
    elif target==ALLOCATOR:put(m,OUTPUT+4,0x2468ACE0)
    else:raise AssertionError(hex(target))

def packet(initial,p,n,fields,input):
    out=bytearray(data(initial,p,n))
    for dest,src,size in fields:out[dest:dest+size]=data(initial,input+src,size)
    return out

def reference(initial,c,connected=False):
    m=dict(initial);home=STACK+c.phase;inp=pointer(c)
    wide=bytes(packet(m,home-72,72,WIDE_FIELDS,inp))
    calls=[(WIDE,(home-72,c.slot&255),wide)]
    provider_effect(m,c,WIDE)
    radial=packet(m,home-184,112,RADIAL_FIELDS,inp);radial[0x48:0x58]=bytes(16)
    args=(home-184,m[inp+0x88],0,c.slot&255,0)
    calls.append((WRAPPER,args,bytes(radial)))
    if connected:calls.append((ALLOCATOR,(args[0],args[1],0,args[2],args[3],args[4]),bytes(radial)))
    provider_effect(m,c,ALLOCATOR)
    return m,calls,c.answer&0xFFFFFFFF

class Oracle(FactoryOracle):
    def __init__(self,words,m,c,connected=None):
        self.observed=[]
        super().__init__(words,m,c,entry=ENTRY,s={},connected=connected,arguments=(pointer(c),c.slot))
    def record_call(self,t):
        counts={WIDE:2,WRAPPER:5,ALLOCATOR:6};assert t in counts,hex(t)
        a=tuple(map(u32,self.arguments(counts[t])));n=72 if t==WIDE else 112
        self.observed.append((t,a,data(self.memory,a[0],n)));self.calls.append((t,a));self.events.append(('CALL',t,a))
    def hook(self,t):
        provider_effect(self.memory,self.case,WIDE if t==WIDE else ALLOCATOR)
        # Only the provider's own o32 argument homes are clobbered.
        for i in range(4):self.put(self.r[29]+i*4,0xB5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi=self.lo=0xA5000010
        self.r[2]=0xDEADBEEF if t==WIDE else self.case.answer&0xFFFFFFFF

def truth():return struct.unpack('>151I',(r.O/'original-func_151568F8.bin').read_bytes())
def load(label='selected'):
    raw,refs=r.payload((target_packet.ROOT/target_packet.MANIFEST['object']if label=='production'else r.O/(label+'-owner.o')),r.FN)
    syms={n:s[1]for _,n,s,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
    return tuple(r.bound_blob(raw,refs,syms))
def corpus():
    for slot in range(256):yield Case(seed=slot,slot=slot,mutation=slot&1,answer=(0,OUTPUT,0x80000000,0xFFFFFFFF)[slot%4])
    for seed,(slot,mutation,answer,phase,stack)in enumerate(itertools.product((0xABCD0000,0x123400FF),range(2),(0,OUTPUT,0xFFFFFFFF),(0,8),(False,True))):
        yield Case(seed=seed+256,slot=slot,mutation=mutation,answer=answer,phase=phase,stack_input=stack)
def compare(c,images,connected=False):
    initial=fixture(c);expected,calls,answer=reference(initial,c,connected)
    wrapper=(r.O/'original-func_15130374.bin').read_bytes();code=dict(zip(range(WRAPPER,WRAPPER+len(wrapper),4),struct.unpack('>18I',wrapper)))if connected else{}
    models=[]
    for label,words in images:
        m=Oracle(words,initial,c,connected=code).run()
        assert m.observed==calls,('Packets/calls',label,c,m.observed,calls)
        assert m.r[2]==answer,('Return',label,c,hex(m.r[2]),hex(answer))
        assert public(m.memory)==public(expected),('Public',label,c)
        assert data(m.memory,pointer(c),144)==data(expected,pointer(c),144),('Input mutation',label,c)
        models.append(m)
    traces=[[t for t in m.trace if pointer(c)<=t[1]<pointer(c)+144 or not STACK-4096<=t[1]<STACK+4096]for m in models]
    assert all(t==traces[0]for t in traces),('Input/public access order',c)
    return models
def main():
    target_packet.prepare()
    label='production'if target_packet.installed()else'selected'
    images=[('original',truth()),(label,load(label))];cases=0
    for c in corpus():compare(c,images);cases+=1
    connected=0
    for slot,mutation,answer,phase in itertools.product((0,255),range(2),(0,OUTPUT,0xFFFFFFFF),(0,8)):
        compare(Case(seed=17,slot=slot,mutation=mutation,answer=answer,phase=phase),images,True);connected+=2
    controls=[]
    # Controls are localized in the original machine code, separate from the model.
    original=list(truth())
    for label,index,replacement in [('wrong-wide-count',5,0x860E000E),('wrong-post-provider-kind',73,0x920B0046),('missing-zero',139,0),('wrong-wrapper-return',150,0x00001025)]:
        bad=original[:];bad[index]=replacement
        try:compare(Case(mutation=1,answer=OUTPUT),[(label,tuple(bad))],True)
        except(AssertionError,KeyError):controls.append(label)
        else:raise AssertionError(('Ineffective control',label,index))
    caller=connected_caller_screen()
    report=dict(connected_descriptor_timed_callback_RNG_executions=caller['connected_descriptor_timed_callback_RNG_wrapper_executions'],function=r.FN,cases=cases,executions=cases*2,connected_original_wrapper_executions=connected,
        all72_wide_and112_radial_bytes_checked=True,initialized_wide_bytes=70,initialized_radial_bytes=84,
        retained_wide_bytes=2,retained_radial_bytes=28,physical_stack_addresses_unchanged=True,
        all256_slots_and_upper_register_bits=True,copied_special_FP_payloads=True,
        post_wide_provider_source_mutation=True,return_pointer_or_null_passthrough=True,
        input_public_access_order_equal=True,original_wrapper_words=18,
        wide_and_allocator_leaves_bounded=True,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-semantic-guest-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report


def connected_caller_screen():
    census=json.loads((r.O/'caller-census.json').read_bytes())
    assert census['direct_calls']==[dict(address='0x15156f7c',function='func_15156D24',owner='generated_183640')]
    assert not census['prepared_aligned_pointer_literal_offsets']
    descriptor=struct.unpack('>156I',(r.O/'original-func_15156D24.bin').read_bytes())
    assert descriptor[150]==0x0D455A3E and descriptor[151]==0x93A500AF
    assert descriptor[149]==0x27A40018 and descriptor[152:]==(0x8FBF0014,0x27BD00A8,0x03E00008,0)
    original=g.truth();assert original[-5:]==(0x8FBF0024,0x8FB00020,0x27BD00E0,0x03E00008,0)
    assert original[144]==0x0D44C0DD and original[145]==0x93A700E7
    code={}
    for fn in('func_150ADA20','func_150ADA68','func_15130374'):
        entry=int(fn[5:],16);blob=(r.O/('original-'+fn+'.bin')).read_bytes()
        code.update(zip(range(entry,entry+len(blob),4),struct.unpack('>%dI'%(len(blob)//4),blob)))
    rom=(r.R/'conker/conker.us.bin').read_bytes();code.update(zip(range(d.COPY,d.COPY+44,4),struct.unpack('>11I',rom[0x22EC0:0x22EEC])))
    code.update(zip(range(d.ENTRY,d.ENTRY+624,4),descriptor))
    parent=struct.unpack('>116I',(r.O/'original-func_15156B54.bin').read_bytes())
    elf=(r.B/'conker/build/conker.us.elf').read_bytes();factor=struct.unpack_from('>I',elf,elf_slot_offset(elf,d.FACTOR,4))[0]
    assert factor==0x37800080;executions=0;coverage=set()
    for seed,phase,with_parent in itertools.product(d.SEEDS,(0,8),(False,True)):
        c=d.Case(phase=phase);initial=d.fixture(c);d.put(initial,d.SEED,seed,8);d.put(initial,d.FACTOR,factor)
        if with_parent:
            for i in range(30):
                for j in range(3):d.put(initial,d.TABLE+16*i+4*j,d.bits(2.25+i+j))
            d.put(initial,d.OWNER+0x2C,0,2);d.put(initial,d.OWNER+0x28,1,2);d.put(initial,d.OWNER+0x2A,7,2)
            initial[d.OWNER+0xC]=225;initial[d.OWNER+1]=135;d.put(initial,0x800BE9E4,1)
        models=[]
        for label,words in(('original',original),('selected',g.load())):
            linked=dict(code);linked.update(zip(range(g.ENTRY,g.ENTRY+604,4),words))
            if with_parent:linked.update(zip(range(d.PARENT,d.PARENT+464,4),parent))
            m=d.Oracle(parent if with_parent else descriptor,initial,c,entry=d.PARENT if with_parent else d.ENTRY,
                connected=linked,arguments=(d.OWNER,)if with_parent else None).run()
            observations=[];v=seed
            for _ in range(10 if with_parent else 5):observations.append(v);v=d.next_seed(v)
            assert m.seed_observations==observations and d.get(m.memory,d.SEED,8)==v
            assert any(x[0]==d.WIDE for x in m.observed)and any(x[0]==d.PACKET for x in m.observed)
            models.append(m);coverage.update(m.visits);executions+=1
        assert all(m.observed==models[0].observed and d.public(m.memory)==d.public(models[0].memory)and m.fcsr==models[0].fcsr for m in models)
    assert all(d.RNG+4*i in coverage for i in range(18))and all(d.FRNG+4*i in coverage for i in range(25))
    footprint={s+i for fields in(g.WIDE_FIELDS,g.RADIAL_FIELDS)for _,s,n in fields for i in range(n)}|{0x88}
    assert len(footprint)==127 and not footprint&{0x31,0x4A,0x4B,0x56,0x57,0x69,0x6A,0x6B,0x7A,0x7B,0x8D,0x8E,0x8F}
    report=dict(function=r.FN,sole_original_caller='func_15156D24',call_address='0x15156F7C',aligned_pointer_references=0,
        argument_types=['PointEffectDescriptor15156D24 *','u8'],return_type='void *',caller_ignores_return=True,
        original_wrapper_pointer_return_and_s0_lifetime=True,full_original_descriptor_words=156,full_original_timed_callback_words=116,
        connected_descriptor_timed_callback_RNG_wrapper_executions=executions,seed_transitions=[5,10],all43_RNG_words_reached=True,
        wide_and_allocator_and_outer_event_leaves_bounded=True,source_read_bytes=127,retained_source_bytes_never_read=True,
        descriptor144_wide72_radial112_geometry=True,source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-caller-qualification.json').write_text(json.dumps(report,indent=2)+'\n');return report
