"""Independent packet/ABI reference and full-state original/raw/natural MIPS."""
from tools.tests.game_extended_point_effect_1513a24c_match_qualify import *
from dataclasses import dataclass,replace
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating
ENTRY=0x1513A24C;EMIT=0x1515080C;COMMAND=0x15133E3C
POINT=0x80010000;ACTOR=0x80020000;SELECTORS=0x80030000;SCALES=0x80040000;TRANSFORM=0x80050000;MARK=0x80060000
TABLE=0x800A4258;GLOBALS=0x800A4938;LEVEL=0x800BE9F0;ENABLED=0x800BE616
U=lambda v:v&0xFFFFFFFF
FLOATS=(0,0x80000000,1,0x80000001,0x00800000,0x80800000,0x3F800000,0xBF800000,0x3EAAAAAB,0xBEAAAAAB,0x7F7FFFFF,0xFF7FFFFF)
OPAQUE=FLOATS+(0x7F800000,0xFF800000,0x7FC12345,0x7FA54321,0xFFFFFFFF)

@dataclass(frozen=True)
class Case:
    seed:int=0;kind:int=0;identity:int=0;index:int=0;scale:int=0x3F800000
    enabled:int=0;level:int=60;channel:int=0;context:int=0x80000000;limit:int=13
    mutation:int=0;alias:int=0;phase:int=0

def point(c):return GLOBALS if c.alias else POINT

def arguments(c):return tuple(map(U,(point(c),SELECTORS,SCALES,c.limit,c.scale,c.kind,c.identity,ACTOR,TRANSFORM,c.channel,c.context)))

def ranges():return((POINT-16,48),(ACTOR-16,352),(SELECTORS-16,160),(SCALES-16,160),(TRANSFORM-16,96),(MARK,32),(TABLE-4,16),(GLOBALS-4,32),(LEVEL-4,12),(ENABLED-4,12))

def fixture(c):
    m={STACK+c.phase+i:(i*17+c.seed*13+0xA5)&255 for i in range(-1024,512)}
    for start,n in ranges():m.update({start+i:(i*29+c.seed*7+0x5A)&255 for i in range(n)})
    for i in range(6):put(m,GLOBALS+4*i,OPAQUE[(c.seed+3*i)%len(OPAQUE)])
    if not c.alias:
        for i in range(3):put(m,POINT+4*i,OPAQUE[(c.seed+5*i)%len(OPAQUE)])
    for i in range(4):put(m,TABLE+2*i,((0x83,0x81,0x82,0x84)[i]^(c.seed*0x101))&65535,2)
    put(m,LEVEL,c.level);m[ENABLED]=c.enabled;m[ACTOR+0x128]=c.index
    return m

def public(m):return{a:b for a,b in m.items()if not STACK-1024<=a<STACK+1024}

def data(m,p,n):return bytes(m[p+i]for i in range(n))

def effect(m,c,ordinal,a):
    put(m,MARK,U(read(m,MARK)^0x13579BDF^ordinal))
    if ordinal==1 and c.mutation&1:
        for i in range(6):put(m,GLOBALS+4*i,OPAQUE[(c.seed+i+9)%len(OPAQUE)])
        for i in range(4):put(m,TABLE+2*i,0xFF00+i,2)
        m[ENABLED]^=255;put(m,LEVEL,59);m[ACTOR+0x128]^=255
        for i in range(3):put(m,point(c)+4*i,OPAQUE[(c.seed+i+11)%len(OPAQUE)])
    if ordinal==1 and c.mutation&2:
        m[a[0]+64]^=0x5A;put(m,a[4],9)
        if c.kind==1:put(m,a[4]+8,0xA1B2C3D4)
    if ordinal==1 and c.mutation&4:
        for i in range(11):put(m,STACK+c.phase+4*i,0xC5000000+i)

def reference(initial,c,a=None,home=None):
    m=dict(initial);a=arguments(c)if a is None else a;home=STACK+c.phase if home is None else home;cfg=home-68;aux=home-80
    for off,v,n in ((0,40,4),(4,0,4),(20,0,2),(22,255,2),(24,-64,2),(26,12,2),(44,480,2),(46,240,2)):
        put(m,cfg+off,v,n)
    for i in range(3):put(m,cfg+8+4*i,read(m,a[0]+4*i))
    for off,v in ((28,bits(13.)),(32,bits(5.)),(36,read(m,GLOBALS)),(40,read(m,GLOBALS+4)),(48,a[4]),(52,a[4]&0x80000000),(56,read(m,GLOBALS+8)),(60,bits(1.))):put(m,cfg+off,v)
    m[cfg+64]=a[6]&255;put(m,aux,4);variant=0xFFFFFFFF;kind=a[5]&255
    if kind==1:
        index=min(m[a[7]+0x128],3);put(m,aux+4,read(m,TABLE+2*index,2),2);m[aux+6]=6;put(m,aux+8,3);variant=1
    elif kind==13:
        put(m,cfg+24,-46,2);put(m,cfg+26,20,2)
        for off,v in ((28,bits(15.)),(32,bits(8.)),(36,read(m,GLOBALS+12)),(40,read(m,GLOBALS+16)),(56,read(m,GLOBALS+20))):put(m,cfg+off,v)
    elif kind==19 and read(m,LEVEL)==60:put(m,cfg+60,0)
    first=(cfg,a[1],a[2],a[3],aux,12,6,1,variant,a[8],bits(5.),1,int(m[ENABLED]!=0),a[9]&255,a[10])
    observations=[(data(m,cfg,68),data(m,aux,12))];calls=[(EMIT,first),(COMMAND,(0,69))]
    effect(m,c,1,first);effect(m,c,2,(0,69))
    return m,calls,observations

class Machine(FactoryOracle):
    def __init__(self,words,c):
        self.c=c;super().__init__(words,fixture(c),c,entry=ENTRY,arguments=arguments(c),s=SYMBOLS)
        self.initial=dict(self.memory);self.before_f=self.f[:];self.packet_observations=[]
    def record_call(self,t):
        assert t in(EMIT,COMMAND),hex(t);a=tuple(map(U,self.arguments(15 if t==EMIT else 2)))
        if t==EMIT:self.packet_observations.append((data(self.memory,a[0],68),data(self.memory,a[4],12)))
        self.calls.append((t,a));self.events.append(('CALL',t,a))
    def hook(self,t):
        effect(self.memory,self.c,len(self.calls),self.calls[-1][1])
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=U(0x12345678+self.c.seed+len(self.calls))

def cases():
    for byte in range(256):
        yield Case(seed=byte,kind=byte,identity=byte^0xA5,index=byte,scale=FLOATS[byte%len(FLOATS)],enabled=byte,channel=byte,mutation=byte&7,alias=byte&1,phase=(byte&1)*8,level=(59,60,61)[byte%3],context=U(byte*0x1020304),limit=U(0x80000000+byte))
        yield Case(seed=256+byte,kind=1,identity=byte,index=byte,scale=FLOATS[(byte+3)%len(FLOATS)],enabled=byte,channel=255-byte,mutation=byte&7,phase=(byte&1)*8,context=U(0xFFFFFFFF-byte),limit=byte)
        yield Case(seed=512+byte,kind=19,identity=byte,index=byte,scale=FLOATS[(byte+7)%len(FLOATS)],enabled=byte,channel=byte,mutation=byte&7,alias=byte&1,phase=(byte&1)*8,level=60)
        yield Case(seed=768+byte,kind=13,identity=byte,index=byte,scale=FLOATS[(byte+5)%len(FLOATS)],enabled=byte,channel=byte,mutation=byte&7,alias=(byte//2)&1,phase=(byte&1)*8)
    for scale in FLOATS:
        for kind in(0,1,13,19):
            for level in(0,59,60,61,0xFFFFFFFF):yield Case(seed=1024+kind,kind=kind,scale=scale,level=level,index=255,enabled=255,mutation=3,context=0xFFFFFFFF,limit=0xFFFFFFFF)

def programs():
    raw=tuple(bound_blob(*payload(RAW,FN),SYMBOLS));truth=struct.unpack('>144I',(O/'original-target.bin').read_bytes());fit=tuple(bound_blob(*payload(O/'selected-v19-canonical.o',FN),SYMBOLS));assert raw==truth==fit;return raw,truth,fit

def state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.calls,m.packet_observations,m.trace,m.current_pc,m.delay_of)

def check(words,c):
    m=Machine(words,c).run();expected,calls,observations=reference(m.initial,c)
    assert m.calls==calls,(c,'provider arguments',m.calls,calls)
    assert m.packet_observations==observations,(c,'complete packet and modifier object representations')
    assert public(m.memory)==public(expected),(c,'public memory')
    assert m.r[16:24]==m.before[16:24]and m.r[28:]==m.before[28:]and m.f[20:]==m.before_f[20:]
    return m

def main():
    dest=O/'model-v20.json';assert not dest.exists();ws=programs();seen=set();count=0
    for c in cases():
        mm=[check(w,c)for w in ws];assert state(mm[0])==state(mm[1])==state(mm[2]);seen.update(mm[0].visits);count+=1
    missing=[i for i in range(144)if ENTRY+4*i not in seen]
    row=dict(passed=True,cases=count,runs=count*3,reachable_words=144-len(missing),unexecuted_indices=missing,
        original_raw_and_natural_full_machine_state_identical=True,independent_reference=True,all11_root_and15_emitter_arguments=True,
        all256_kind_identity_actor_index_channel_and_enable_bytes=True,clamp_boundary_three_four_and255=True,
        signed_zero_and_finite_scale_extremes_preserved=True,raw_position_and_global_float_representations_preserved=True,
        only_scalar_arithmetic_domain_finite_binary32_RNE_without_FCSR_model=True,level60_special_case_and_mutating_provider=True,
        complete68byte_configuration_and12byte_guest_modifier_representations_checked=True,
        modifier_unset_bytes_and_configuration_padding_preserve_seeded_guest_stack=True,
        guest_home_mutations_not_portable_C_claim=True,callee_saved_state_restored=True,void_result_not_specified=True,
        provider324word_body_still_unrecovered_in_production=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
