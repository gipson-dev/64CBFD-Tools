"""Independent quad-renderer reference and complete bounded public wires."""
from tools.experiments.game_double_bank_quad_renderer_1510e120_match import *
from dataclasses import dataclass
from functools import lru_cache
from tools.tests.game_owner_float_payload_oracle import FactoryOracle,data
from tools.tests.test_game_actor_triangle_transform_match import TriangleOracle
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_view_render_pass_oracle import STACK
import itertools,math
ENTRY=0x1510E120;RECORD=0x30000;OWNER=0x50000;OUTPUT=0x70000;MARK=0x90000
BANK=SYMBOLS['D_800BE9C0'];TEXTURE=SYMBOLS['D_800DD1B4'];COLOR=SYMBOLS['D_800DD1C6'];TABLE=SYMBOLS['D_80091770']
REGIONS=((RECORD,0x13A),(OWNER,0x400),(OUTPUT,256),(MARK,32),(TABLE,1024),(BANK,1),(TEXTURE,4),(COLOR,2))
U=lambda x:x&0xFFFFFFFF
S=lambda x:((x&0xFFFFFFFF)^0x80000000)-0x80000000
H=lambda x:((x&65535)^32768)-32768
bits=lambda f:struct.unpack('>I',struct.pack('>f',f))[0]
floating=lambda n:struct.unpack('>f',struct.pack('>I',U(n)))[0]
F=lambda f:floating(bits(f))
PROVIDERS={'func_150A7D00':4,'func_1510D0EC':4,'func_1506196C':2}
ARITIES={SYMBOLS[n]:k for n,k in PROVIDERS.items()}
NAMES={SYMBOLS[n]:n for n in PROVIDERS}
ALPHA=(0,1,127,254,255,0xFFFFFFFF,0x80000000,0x7FFFFFFF)
IMAGES=(0,1,0x80000000,0xFFFFFFFF,0x12345678,0x80012348,0x01008000,0x0BADF00D)
COORDS=((0.,-0.,1.25),(1.5,-2.75,3.25),(-16384.,16383.5,.5),(.0001,-.0001,12.))
@dataclass(frozen=True)
class Case:
    active:int=1
    kind:int=0
    mode:int=0
    bank:int=0
    opacity:int=255
    texture_hit:int=0
    color_hit:int=0
    view:int=0
    pattern:int=0
    mutation:int=0
    phase:int=0
    seed:int=0

def native_valid(c):return(c.active==0 or c.kind in(0,1))and c.mode in(0,2)
def cases():
    for i,(kind,bank,th,ch,mutation,view)in enumerate(itertools.product((0,1),(0,1),(0,1),(0,1),(0,1,2,4,8,15),(0,1,3,0xFFFF))):
        yield Case(kind=kind,mode=2*(i&1),bank=bank,opacity=(0,1,127,128,254,255,3,85)[i%8],texture_hit=th,color_hit=ch,view=view,pattern=(i*3)%8,mutation=mutation,phase=8*(i&1),seed=i%4)
    for value,kind in itertools.product(range(256),(0,1)):yield Case(kind=kind,opacity=value,pattern=value%8,color_hit=value&1,texture_hit=(value>>1)&1,seed=value%4)
    for value,hit in itertools.product(range(256),(0,1)):yield Case(kind=value&1,mode=value,texture_hit=hit,pattern=value%8,seed=value%4)
    for value in range(256):yield Case(active=value,kind=value&1,opacity=37,pattern=value%8,seed=value%4)
    for kind in range(256):yield Case(active=0,kind=kind,pattern=kind%8)
    for view,p in itertools.product((0x7FFF,0x8000,0x80001234,0xFFFF8001),range(8)):yield Case(kind=0,view=view,pattern=p)
    # Emitted guest code only: these read the original uninitialized spill.
    for kind,p in itertools.product((2,255),range(4)):yield Case(kind=kind,pattern=p,seed=p)

def wire(m):return b''.join(data(m,p,n)for p,n in REGIONS)
def initial_owner_alpha(m,c):
    return ALPHA[c.pattern]if c.kind==0 else (m[OWNER+0x8B+H(c.view)]*m[OWNER+0x8A]+255)>>8
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-1024,512)}
    for j,(p,n)in enumerate(REGIONS):
        assert all(p+n<=q or p>=q+k for q,k in REGIONS[:j])
        m.update({p+i:(i*29+c.seed*11+90)&255 for i in range(n)})
    put(m,RECORD+0x110,OWNER)
    for off,f in zip((0x114,0x118,0x11C),COORDS[c.pattern%4]):put(m,RECORD+off,bits(f))
    for off,v in ((0x120,c.kind),(0x121,c.mode),(0x122,c.opacity),(0x123,c.active)):m[RECORD+off]=v&255
    m[BANK]=c.bank;put(m,TEXTURE,c.mode if c.texture_hit else U(c.mode+1))
    if c.kind in(0,1):base=initial_owner_alpha(m,c);alpha=S(U(c.opacity*base+255))>>8
    else:alpha=123
    put(m,COLOR,alpha if c.color_hit else alpha+1,2)
    for i in range(256):put(m,TABLE+4*i,U(0x80000000^(i*0x1020304)^c.seed))
    return m

def matrix(m,args):
    p=args[0];values=[int(F(floating(w)*65536.))for w in args[1:]]
    assert all(-2147483648<=v<2147483648 for v in values)
    for i in range(64):m[p+i]=0
    for i in(0,5,10,15):put(m,p+2*i,1,2)
    for i,v in enumerate(values):put(m,p+2*(12+i),v>>16,2);put(m,p+2*(28+i),v,2)

def effect(m,c,target,args,number,record=RECORD):
    name=NAMES[target];put(m,MARK,target);put(m,MARK+4,number);put(m,MARK+8,c.mutation)
    if name=='func_150A7D00':
        matrix(m,args)
        if c.mutation&1:
            m[BANK]^=1;m[record+0x121]^=2
            at=TABLE+4*m[record+0x121];put(m,at,read(m,at)^0x01020304)
    elif name=='func_1510D0EC'and c.mutation&2:
        m[record+0x122]^=0x55;m[record+0x120]^=1
    elif name=='func_1506196C'and c.mutation&4:m[record+0x122]^=255
    if c.mutation&8:put(m,COLOR,0xFEDC,2)
    if name=='func_1510D0EC':return IMAGES[c.pattern]
    if name=='func_1506196C':return ALPHA[c.pattern]
    return 0xDEADBEEF

def reference(initial,c,record=RECORD,output=OUTPUT,return_memory=False):
    m=dict(initial);g=output;calls=[];before=[];after=[]
    def call(name,*args):
        target=SYMBOLS[name];a=tuple(map(U,args));calls.append((target,a));before.append(wire(m));value=effect(m,c,target,a,len(calls),record);after.append(wire(m));return value
    def command(a,b):
        nonlocal g
        put(m,g,a);put(m,g+4,b);g=U(g+8)
    if m[record+0x123]:
        call('func_150A7D00',record+(m[BANK]<<6)+0x10,read(m,record+0x114),read(m,record+0x11C),read(m,record+0x118))
        # The first command store precedes the bank reload in the original.
        put(m,g,0xDA380003);put(m,g+4,record+(m[BANK]<<6)+0x10);g+=8
        mode=m[record+0x121]
        if read(m,TEXTURE)!=mode:
            put(m,TEXTURE,mode)
            image=call('func_1510D0EC',read(m,TABLE+4*m[record+0x121]),0,0x3E,0)
            command(0xE7000000,0);command(0xFD900000,image);command(0xF3000000,0x077FF000)
        command(0xE7000000,0);command(0xD9FFF9FF,0)
        opacity=m[record+0x122];kind=m[record+0x120]
        if kind==0:alpha=call('func_1506196C',read(m,record+0x110),U(H(c.view)))
        elif kind==1:
            owner=read(m,record+0x110);alpha=(m[owner+0x8B+H(c.view)]*m[owner+0x8A]+255)>>8
        else:alpha=read(m,STACK+c.phase-8) # binary-only malformed-record case
        alpha=S(U(opacity*alpha+255))>>8
        if alpha!=H(read(m,COLOR,2)):
            put(m,COLOR,alpha,2);command(0xE7000000,0)
            # SDK stores primitive color's low word first; both are observed.
            put(m,g+4,alpha&255);put(m,g,0xFA000100);g+=8
        put(m,g,0x01004008);put(m,g+4,record+(m[BANK]<<6)+0x90);g+=8
        command(0x05000204,0);command(0x05000406,0);command(0xE7000000,0)
    state=(wire(m),calls,before,after,U(g))
    return (m,*state[1:])if return_memory else state

class Machine(FactoryOracle):
    run=TriangleOracle.run
    def __init__(self,words,c,memory=None,entry=ENTRY,connected=None,arguments=None):
        super().__init__(words,dict(fixture(c)if memory is None else memory),c,entry=entry,s={},connected=connected,arguments=arguments or(OUTPUT,RECORD,U(c.view)))
        self.before=self.r[:];self.before_r=self.r[:];self.before_f=self.f[:];self.saved_f=self.f[20:].copy();self.boundary_wires=[];self.after_wires=[];self.active_record=RECORD
    def snapshot(self):return wire(self.memory)
    def record_call(self,t):
        assert t in ARITIES,hex(t);a=tuple(map(U,self.arguments(ARITIES[t])));self.calls.append((t,a));self.events.append(('CALL',t,a));self.boundary_wires.append(self.snapshot())
    def hook(self,t):
        value=effect(self.memory,self.case,t,self.calls[-1][1],len(self.calls),self.active_record)
        for i in range(4):put(self.memory,self.r[29]+4*i,0xB5000000+i)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xA5000000+j
        self.f[:20]=[0xA5000000+j for j in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=U(value);self.after_wires.append(self.snapshot())

@lru_cache(None)
def original_words():return struct.unpack('>154I',(O/'original-target.bin').read_bytes())
@lru_cache(None)
def raw_words():return tuple(bound_blob(*payload(O/'candidate-v13-owner.o',FN),SYMBOLS))
@lru_cache(None)
def normal_words():return tuple(bound_blob(*payload(O/'selected-v16-generated.o',FN),SYMBOLS))
def public_state(m):return(m.snapshot(),m.calls,m.boundary_wires,m.after_wires,m.r[2])
def preserved(m):return m.r[16:24]==m.before_r[16:24]and m.r[28:]==m.before_r[28:]and m.f[20:]==m.before_f[20:]
def main():
    dest=O/'guest-v26.json';assert not dest.exists();seen=[set(),set(),set()];count=0;native=0
    for c in cases():
        initial=fixture(c);want=reference(initial,c)
        for i,words in enumerate((original_words(),raw_words(),normal_words())):
            m=Machine(words,c,initial).run();assert preserved(m)
            assert public_state(m)==want,('Reference disagreement',i,c,public_state(m)[-1],want[-1],[(j,a,b)for j,(a,b)in enumerate(zip(public_state(m)[0],want[0]))if a!=b][:12])
            seen[i]|={(p-ENTRY)//4 for p in m.visits if ENTRY<=p<ENTRY+616}
        count+=1;native+=native_valid(c)
    row=dict(passed=True,cases=count,executions=3*count,native_valid_direct_cases=native,all3_original_raw_padded_streams=True,body_words=154,frame=40,reachable_words=[len(s)for s in seen],unreachable_words=[sorted(set(range(154))-s)for s in seen],public_bytes=sum(n for p,n in REGIONS),complete_record_bytes=314,owner_bytes=1024,output_bytes=256,fixture_table_bytes=1024,independent_scalar_matrix_and_GBI_reference=True,all_public_and_every_provider_before_after_wire_equal=True,helper_mutations_global_reloads_and_cached_opacity_checked=True,all_saved_GPR_FPR_SP_and_entry_RA_preserved=True,malformed_active_kinds_only_emitted_guest_binary_cases=True,native_domain_excludes_malformed_active_kinds_and_unconstructed_resource_indices=True,SDK_deep_providers_FCSR_and_hardware_not_claimed=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
