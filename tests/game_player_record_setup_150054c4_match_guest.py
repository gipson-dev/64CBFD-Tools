"""Independent setup reference and literal SDK bzero execution.

Other services are typed bounded models. Their adversarial mutations exercise
capture/reload order within valid disjoint initialized backing; they are not
claims that the retail providers perform those mutations in gameplay.
"""
from tools.experiments.game_player_record_setup_150054c4_match import *
from dataclasses import dataclass
from collections import Counter
import itertools
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import TrackedCode
from tools.tests.game_animation_timeline_oracle import bits,floating,signed
ENTRY=0x150054C4;ZERO=0x100226F0;POP=0x151239CC;SETUP=0x15124B18
TRIG=0x15124AB4;RESET=0x15125394;QUEUE=0x1512D66C;RESOURCE=0x151298C0
STATE=0x1512D6F0;UPDATE=0x15125924;OBJECT=0x15085430;DISPATCH=0x15005A60
ARENA_A,ARENA_B,LEVEL_A,LEVEL_B,ACTOR_A,ACTOR_B=0x30000,0x60000,0x80000,0x81000,0x90000,0xA0000
RECORD=0x9A0;ACTOR=0x32C;U=lambda n:n&0xFFFFFFFF;H=lambda n:((n&65535)^32768)-32768
SIGNATURES={ZERO:2,POP:2,SETUP:1,TRIG:1,RESET:1,QUEUE:1,RESOURCE:2,STATE:1,UPDATE:1,OBJECT:3,DISPATCH:2}
VOLATILE=(1,2,3,*range(4,16),24,25,31)
PATTERNS=(0,0x80000000,1,0x80000001,0x007FFFFF,0x00800000,0x3F800000,0xBF800000,
          0x7F7FFFFF,0xFF7FFFFF,0x7F800000,0xFF800000,0x7FC12345,0xFFC23456,0x7F812345,0xFF823456)
MUTATIONS=(0,1,2,4,8,16,32,64,128,256,512,3,15,255,511,1023)
GLOBALS=(('D_800BE624',4),('D_800B0DF0',4),('D_800BE2B0',16),('D_80089520',4),
         ('D_800C3671',1),('D_80089524',16),('D_80089534',16),
         ('D_800959E0',4),('D_800959E4',4),('D_800959E8',4),('D_800959EC',4))
@dataclass(frozen=True)
class Case:
    record_slot:int=0;arena:int=0;index:int=0;key:int=0;mode:int=0;scale:int=216
    level_count:int=0;alias:int=0;mutation:int=0;selector:int=0;phase:int=0;seed:int=0
def record_address(c):return (ARENA_B if c.arena else ARENA_A)+RECORD*c.record_slot
def f32(v):return floating(bits(v))
def span_data(m,p,n):return bytes(m[p+i]for i in range(n))
def private(c,p):return STACK+c.phase-4096<=p<STACK+c.phase+256
def constant_bytes():
    from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
    image=(B/'conker/build/conker.us.elf').read_bytes();out={}
    for name in('D_800959E0','D_800959E4','D_800959E8','D_800959EC'):
        at=elf_slot_offset(image,SYMBOLS[name],4)
        out.update({SYMBOLS[name]+i:v for i,v in enumerate(image[at:at+4])})
    return out
CONSTANTS=constant_bytes()
class PublicMemory(dict):
    def __init__(self,initial,c):
        super().__init__(initial)
        self.addresses=tuple(sorted(p for p in initial if not private(c,p)))
        self.positions={p:i for i,p in enumerate(self.addresses)}
        self.public_bytes=bytearray(initial[p]for p in self.addresses)
    def __setitem__(self,p,v):
        assert p in self,('Unmapped write',hex(p))
        v&=255
        if p in self.positions:self.public_bytes[self.positions[p]]=v
        super().__setitem__(p,v)
    def update(self,*args,**kwargs):
        for p,v in dict(*args,**kwargs).items():self[p]=v
    def validate_view(self):
        assert bytes(self[p]for p in self.addresses)==self.public_bytes,'Cached public view drift'
    def snapshot(self):return hashlib.sha256(self.public_bytes).digest()
def actor_pointer(c,slot):
    return (ACTOR_A,ACTOR_B,SYMBOLS['D_800CC2D0']+ACTOR*slot,
            SYMBOLS['D_800CC2D0']+ACTOR*((slot+1)&3))[c.alias]
def fixture(c):
    home=STACK+c.phase
    m={home+i:(i*17+c.seed*13+165)&255 for i in range(-4096,256)}
    ranges=[(ARENA_A-32,4*RECORD+64),(ARENA_B-32,4*RECORD+64),
        (SYMBOLS['D_800CC2D0']-32,26*ACTOR+64),
        (ACTOR_A-32,ACTOR+64),(ACTOR_B-32,ACTOR+64),
        (LEVEL_A-32,128+64),(LEVEL_B-32,128+64)]
    ranges +=[(SYMBOLS[n]-16,size+32)for n,size in GLOBALS]
    for base,n in ranges:
        assert base+n<=home-4096 or base>=home+256,('Stack overlaps public backing',hex(base),n)
        for i in range(n):m[base+i]=(i*29+c.seed*11+90)&255
    for slot in range(26):
        p=SYMBOLS['D_800CC2D0']+slot*ACTOR
        put(m,p+0x318,record_address(c));put(m,p+0x31C,actor_pointer(c,slot&3))
    for i in range(4):put(m,SYMBOLS['D_800BE2B0']+4*i,0xB0000+0x100*i+c.seed*4)
    put(m,SYMBOLS['D_800BE624'],U(c.scale));put(m,SYMBOLS['D_800B0DF0'],LEVEL_A)
    put(m,LEVEL_A+2,c.level_count,2);put(m,LEVEL_B+2,c.level_count^0xFFFF,2)
    m[LEVEL_A+0xE]=m[LEVEL_B+0xE]=c.selector
    m.update(CONSTANTS)
    return m
def effect(m,c,t,args):
    r=record_address(c);slot=m[r+0x23D];seed=c.seed
    if t==POP:
        j=args[1];assert 0<=j<21 and args[0]==r
        put(m,r+0x1B6+2*j,0x8000+j*37+seed,2)
        if c.mutation&1:m[r+0x23D]=(c.index+j+seed)&3
        if c.mutation&2:put(m,SYMBOLS['D_800BE624'],U(c.scale^U((j+1)*0x80000001)))
    elif t==SETUP:
        for j,off in enumerate((0x2A4,0x2A8,0x2AC,0x3A0)):put(m,r+off,PATTERNS[(seed+j)&15])
        put(m,r+0x5F0,U(0x10203041*seed))
        if c.mutation&4:put(m,SYMBOLS['D_800B0DF0'],LEVEL_B)
    elif t==TRIG:
        if c.mutation&8:
            for j,off in enumerate((0x2A4,0x2A8,0x2AC)):put(m,r+off,PATTERNS[(seed+j+7)&15])
    elif t==RESET:
        if c.mutation&16:m[r+0x23D]=(slot+1)&3
    elif t==QUEUE:
        if c.mutation&16:m[r+0x23D]=(slot+2)&3
        for i in range(4):
            put(m,SYMBOLS['D_800CC2D0']+i*ACTOR+0x31C,actor_pointer(c,(i+seed)&3))
    elif t==RESOURCE:
        assert args==(r,U(H(c.key))),('Resource key ABI',args,c)
        put(m,r+0x3A0,PATTERNS[(seed+3)&15])
        if c.mutation&64:put(m,r+0x3D4,actor_pointer(c,(slot+1)&3))
    elif t==STATE:
        for j,off in enumerate((0x2BC,0x2C0,0x2C4,0x2F8,0x2FC,0x300)):
            put(m,r+off,PATTERNS[(seed+j+4)&15])
    elif t==UPDATE:
        put(m,r+0x3A0,PATTERNS[(seed+9)&15])
        if c.mutation&128:put(m,r+0x3D0,SYMBOLS['D_800CC2D0']+ACTOR*((slot+1)&3))
    elif t==OBJECT:
        assert args==(read(m,r+0x3D0),U(c.mode),0),('Object setup ABI',args,c)
        if c.mutation&256:m[r+0x23D]=(slot+3)&3
        if c.mutation&32:
            for i in range(4):put(m,SYMBOLS['D_800BE2B0']+4*i,0xC0000+0x100*i+seed*4)
    else:
        assert t==DISPATCH and args==(r,U(H(c.key)))
        for j,off in enumerate((0x2BC,0x2C0,0x2C4,0x2F8,0x2FC,0x300)):
            put(m,r+off,PATTERNS[(seed+j+11)&15])
        if c.mutation&256:m[r+0x23D]=(slot+1)&3
        if c.mutation&512:
            for i in range(4):put(m,SYMBOLS['D_800BE2B0']+4*i,0xD0000+0x100*i+seed*4)
def reference(initial,c,observer=None):
    m=PublicMemory(initial,c);calls=[];observations=[];r=record_address(c)
    def event(t,args):
        args=tuple(map(U,args));calls.append((t,args));observations.append((t,args,m.snapshot()))
        if observer is not None:observer(t,args,m)
        if t==ZERO:
            assert args==(r,RECORD)
            for j in range(RECORD):m[r+j]=0
        else:effect(m,c,t,args)
    event(ZERO,(r,RECORD));m[r+0x23C]=1;m[r+0x23D]=c.index&255
    for state in range(21):event(POP,(r,state));put(m,r+0x1B6+2*state,999,2)
    scale=f32(float(signed(read(m,SYMBOLS['D_800BE624']))))
    put(m,r+0x5D4,bits(f32(scale*60.0)/216.0))
    slot=m[r+0x23D];obj=SYMBOLS['D_800CC2D0']+ACTOR*slot
    for off,v,n in((0x2C,1,4),(0xDC,0,4),(0x3D0,obj,4),(0x24C,0x3F800000,4),
        (0x250,0x3F800000,4),(0x3CC,slot,2)):
        put(m,r+off,v,n)
    scale=f32(float(signed(read(m,SYMBOLS['D_800BE624']))))
    put(m,r+0x5D8,bits(f32(scale*40.0)/216.0));put(m,obj+0x318,r)
    for off,v,n in((0x134,1,4),(0x84,14,4),(0x240,0,4),(0x1E0,13,2),(0x1B4,3,2),
                  (0x5CC,0x3F800000,4),(0x3A8,0,4)):put(m,r+off,v,n)
    event(SETUP,(r,))
    for off,v,n in((0x272,0xFFFF,2),(0x5FA,1,2),(0x3E8,1,1)):put(m,r+off,v,n)
    put(m,r+0x67C,bits(float(read(m,read(m,SYMBOLS['D_800B0DF0'])+2,2))))
    for src,dst in ((0x2A4,0x2B0),(0x2A8,0x2B4),(0x2AC,0x2B8)):put(m,r+dst,read(m,r+src))
    put(m,r+0x5F0,read(m,r+0x5F0)|0x80000000);put(m,r+0x384,read(m,SYMBOLS['D_800959E0']))
    event(TRIG,(r,));event(RESET,(r,))
    put(m,r+0x5FC,10,2);put(m,r+0x26C,0x3F800000);event(QUEUE,(r,))
    slot=m[r+0x23D];obj=SYMBOLS['D_800CC2D0']+slot*ACTOR
    for off,v,n in ((0x238,0xFFFFFFFF,4),(0x3CC,slot,2),(0x368,slot,2),(0x3D0,obj,4),(0x3D4,read(m,obj+0x31C),4)):
        put(m,r+off,v,n)
    event(RESOURCE,(r,H(c.key)))
    value=read(m,SYMBOLS['D_800959E4'])
    for off,v in ((0x7CC,2),(0x3F4,0xBF800000),(0x3F8,0xBF800000),(0x7BC,value),(0x3E0,read(m,r+0x3A0))):
        put(m,r+off,v)
    put(m,read(m,r+0x3D4)+0x18C,value)
    event(STATE,(r,));event(UPDATE,(r,));put(m,r+0x674,0x3F800000)
    event(OBJECT,(read(m,r+0x3D0),c.mode,0));event(DISPATCH,(r,H(c.key)))
    put(m,r+0x364,read(m,SYMBOLS['D_800959E8']))
    for src,dst in ((0x2BC,0x2E0),(0x2F8,0x2EC)):
        chunk=span_data(m,r+src,12)
        for j,v in enumerate(chunk):m[r+dst+j]=v
    put(m,r+0x7E8,0x42480000);put(m,r+0x86C,read(m,SYMBOLS['D_800959EC']))
    put(m,r+0x8BC,read(m,SYMBOLS['D_800BE2B0']+4*m[r+0x23D]))
    put(m,SYMBOLS['D_80089520'],0);m[SYMBOLS['D_800C3671']]=0
    for name in ('D_80089524','D_80089534'):put(m,SYMBOLS[name]+4*m[r+0x23D],0)
    put(m,r+0x5FE,60,2);m[r+0x23C]=1
    return m,calls,observations

ZERO_WORDS=struct.unpack('>40I',(O/'inventory-v1/bzero.bin').read_bytes())
class Machine(FactoryOracle):
    def __init__(self,words,c):
        initial=fixture(c);connected=dict(zip(range(ZERO,ZERO+160,4),ZERO_WORDS))
        super().__init__(words,initial,c,entry=ENTRY,s=SYMBOLS,
            arguments=(record_address(c),U(c.index),U(c.key),U(c.mode)),connected=connected)
        self.c=c;self.initial=dict(self.memory);self.memory=PublicMemory(self.memory,c)
        self.code=TrackedCode(self.code,self);self.before_f=self.f[:]
    def record_call(self,t):
        assert t in SIGNATURES,hex(t)
        args=tuple(map(U,self.arguments(SIGNATURES[t])))
        self.calls.append((t,args));self.events.append(('CALL',t,args))
        if self.c.seed==0:self.memory.validate_view()
        self.observations.append((t,args,self.memory.snapshot()))
    def hook(self,t):
        assert t!=ZERO,'The original bzero must execute'
        effect(self.memory,self.c,t,self.calls[-1][1])
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for r in VOLATILE:self.r[r]=0xA5000000+r
        self.f[:20]=[0xA5000000+i for i in range(20)]
        self.hi,self.lo,self.condition=0xA5000010,0xA5000011,True
    def verify(self):
        self.memory.validate_view()
        expected,calls,observations=reference(self.initial,self.c)
        expected.validate_view()
        assert self.memory.public_bytes==expected.public_bytes,('Public bytes',self.c)
        assert self.calls==calls,('Call ABI',self.c,self.calls,calls)
        assert self.observations==observations,('Pre-call state',self.c,
            next(i for i,(a,b)in enumerate(zip(self.observations,observations))if a!=b))
        assert self.r[16:24]==self.before[16:24]and self.r[26:]==self.before[26:]
        assert self.f[20:]==self.before_f[20:]
        assert len(calls)==31
def streams():
    result=[]
    for name in('original-v12.o','selected-v15-owner.o','selected-v15-generic.o'):
        data,refs=payload(O/name,FN);result.append(tuple(bound_blob(data,refs,SYMBOLS)))
    return tuple(result)
def corpus():
    i=0
    for slot,mutation,arena in itertools.product(range(4),MUTATIONS,range(2)):
        yield Case(record_slot=slot,arena=arena,index=U(slot+i*0x80000100),key=(0,0x7FFF,0x8000,0xFFFF,0x10000,0x7FFFFFFF,0x80000000,0xFFFFFFFF)[i%8],
            mode=U(0x12345678+i*0x80000001),scale=(0,1,216,0x7FFFFFFF,0x80000000,0xFFFFFFFF)[i%6],
            level_count=(0,1,32767,32768,65535)[i%5],alias=i%4,mutation=mutation,selector=i%27,phase=8*(i&1),seed=i)
        i+=1
    for j in range(64):
        yield Case(record_slot=j&3,arena=(j>>2)&1,index=U((j&3)+j*0x1000100),key=(0,0x7FFF,0x8000,0xFFFF,0x10000,0x7FFFFFFF,0x80000000,0xFFFFFFFF)[j%8],
            mode=U(0x80000000+j*0x10208001),scale=(0,1,215,216,217,0x7FFFFFFF,0x80000000,0xFFFFFFFF)[j//8],
            level_count=(0,32767,32768,65535)[j%4],alias=j%4,mutation=MUTATIONS[j%16],selector=j%27,phase=8*(j&1),seed=i+j)
def main():
    dest=O/'guest-v18.json';assert not dest.exists()
    assert json.loads((O/'selection-v15.json').read_bytes())['passed']
    # Discriminating cache control: a bypassed dict mutation must be rejected.
    first=next(corpus());probe=PublicMemory(fixture(first),first);p=probe.addresses[0]
    probe.update({p:probe[p]^1});probe.validate_view()
    dict.update(probe,{p:probe[p]^2})
    try:probe.validate_view()
    except AssertionError:pass
    else:raise AssertionError('Ineffective public-view cache control')
    programs=streams();coverage=[set(),set(),set()];helper=set();total=0
    for total,c in enumerate(corpus(),1):
        models=[Machine(words,c).run()for words in programs]
        for j,m in enumerate(models):
            m.verify();coverage[j]|={p for p in m.visits if ENTRY<=p<ENTRY+len(programs[j])*4}
            helper|={p for p in m.visits if ZERO<=p<ZERO+160}
        assert models[0].memory==models[2].memory
        assert models[0].memory.public_bytes==models[1].memory.public_bytes
        assert models[0].r==models[1].r==models[2].r
        assert models[0].f==models[1].f==models[2].f
        assert (models[0].hi,models[0].lo)==(models[1].hi,models[1].lo)==(models[2].hi,models[2].lo)
        if total%32==0:print(json.dumps(dict(completed_cases=total)),flush=True)
    assert total==192 and list(map(len,coverage))==[210,211,210]and len(helper)==29
    result=dict(passed=True,cases=total,executions=total*3,
        original_raw_normalized_independently_checked=True,all_31_call_arguments_and_every_pre_call_public_byte_hashed=True,
        final_public_bytes_compared_directly=True,complete_two_record_arenas_26_objects_two_actors_two_levels_and_global_guards=True,
        literal_original_bzero_window_words=40,bzero_words_visited=29,aligned_original_bulk_path_executed=True,
        root_words_visited=list(map(len,coverage)),public_view_batch_and_single_writes_qualified=True,cache_bypass_control_effective=True,retail_unsigned16_correction_three_words_unreachable=True,
        full32_scale_and_mode_signed16_keys_and_unsigned16_level_count=True,all_float_copy_bit_patterns_including_sNaN_preserved=True,
        live_record_index_object_link_level_pointer_auxiliary_pointer_and_coordinate_mutations=True,
        actual_actor_and_primary_object_aliases=True,helpers_except_bzero_are_explicit_bounded_models=True,
        noncanonical_key_high_bits_and_mutations_are_explicit_extensions=True,guest_float_execution_is_RNE=True,
        native_complete_callers_guard_link_cut_images_and_production_pending=True,
        source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
