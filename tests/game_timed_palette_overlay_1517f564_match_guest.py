"""Concrete masked-FP guest replay with both complete original renderer callees."""
from tools.experiments.game_timed_palette_overlay_1517f564_match import *
from types import SimpleNamespace
from tools.tests import game_record_mode_registry_1511f990_fp as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests.game_timed_palette_overlay_1517f564_match_proof import streams,ENTRY,LOOKUP,DRAW
fp.p=SimpleNamespace(O=O,R=R,sha=sha)
# The shared helper's operation 36 is TRUNC. Add a distinct test operation
# for CVT.W.S rather than incorrectly treating it as a truncating cast.
fp.SOURCE=fp.SOURCE.replace('case 36: integer = _mm_cvttss_si32(x); break;','case 36: integer = _mm_cvttss_si32(x); break;\n    case 37: integer = _mm_cvtss_si32(x); break;').replace('if (operation == 36) *value','if (operation == 36 || operation == 37) *value')
CURSOR=0x200000;VIEW=0x210000;U=lambda n:n&0xffffffff

def helpers():
    image=(B/'conker/build/conker.us.elf').read_bytes();out={}
    for start,n in((0x150489b0,48),(DRAW,197)):
        at=elf_slot_offset(image,start,n*4);out.update(zip(range(start,start+4*n,4),struct.unpack('>'+str(n)+'I',image[at:at+4*n])))
    at=elf_slot_offset(image,0x8009a220,260);return out,image[at:at+260]
CODE,TABLE=helpers()

def sine(phase):
    q=(phase-64)&255
    if q<=64:index=q;negative=False
    elif q<=128:index=128-q;negative=True
    elif q<=192:index=q-128;negative=True
    else:index=256-q;negative=False
    return struct.unpack_from('>I',TABLE,4*index)[0]^(0x80000000 if negative else 0)

def fixture(c):
    home=STACK+c.phase;m={home+i:(i*17+c.seed*13+165)&255 for i in range(-2048,512)}
    m.update({0x800ddd80+i:0 for i in range(160)})
    for i,b in enumerate(TABLE):m[0x8009a220+i]=b
    for i in range(1536):m[0x8008d010+i]=(i*37+c.seed*13)&255
    for i in range(128):m[CURSOR+i]=0xa5
    for i in range(0x180):m[VIEW+i]=0
    put(m,0x800be628,VIEW)
    for off,value in((0x24,12.75),(0x28,220.5),(0x2c,1.5),(0x30,310.25)):put(m,VIEW+off,fp.bits(value))
    put(m,0x800dde08,c.gate,2);m[0x800ddd8b]=c.alpha;m[0x800ddd8c]=c.mode;m[0x800ddd89]=c.angle;m[0x800ddd8a]=c.palette
    put(m,home-16,c.stale);return m

def expected(c,m):
    if not c.gate or not c.alpha:return None,c.csr
    csr=c.csr;alpha=c.alpha;blend=c.stale
    if c.mode:
        plus,csr=fp.calc(0,sine(c.angle),fp.bits(1.),csr);factor,csr=fp.calc(2,plus,fp.bits(.5),csr)
        av,csr=fp.calc(32,alpha,0,csr);av,csr=fp.calc(2,av,factor,csr);alpha,csr=fp.calc(36,av,0,csr);blend=0
    colors=[];base=0x8008d010+6*c.palette
    for i in range(3):
        start=m[base+i];end=m[base+i+3]
        sv,csr=fp.calc(32,start,0,csr);dv,csr=fp.calc(32,U(end-start),0,csr)
        product,csr=fp.calc(2,dv,blend,csr);value,csr=fp.calc(0,product,sv,csr);value,csr=fp.calc(36,value,0,csr);colors.append(U(value))
    return(CURSOR,U(alpha),*colors,0),csr

class Machine(FactoryOracle):
    def __init__(self,words,c):
        super().__init__(words,fixture(c),c,entry=ENTRY,s={},connected=CODE,arguments=(CURSOR,));self.c=c;self.initial=dict(self.memory);self.fcsr=c.csr;self.before_f=self.f[:];self.draw_entry=None
    def execute(self,w):
        op,fmt,ft,fs,fd,fn=w>>26,(w>>21)&31,(w>>16)&31,(w>>11)&31,(w>>6)&31,w&63
        if op!=17:return super().execute(w)
        if fmt==0:self.r[ft]=U(self.f[fs])
        elif fmt==4:self.f[fs]=U(self.r[ft])
        elif fmt==2:assert fs==31;self.r[ft]=self.fcsr
        elif fmt==6:assert fs==31;self.fcsr=self.r[ft];self.condition=bool(self.fcsr&0x800000)
        elif fmt==16 and fn==6:self.f[fd]=self.f[fs]
        elif fmt==16 and fn==7:self.f[fd]=self.f[fs]^0x80000000
        else:
            assert(fmt,fn)in((16,0),(16,1),(16,2),(16,13),(16,36),(20,32)),('unsupported FP',hex(w))
            tag=32 if fmt==20 else 36 if fn==13 else 37 if fn==36 else fn
            value,self.fcsr=fp.calc(tag,self.f[fs],self.f[ft]if fn in(0,1,2)else 0,self.fcsr);self.f[fd]=U(value)
        self.r[0]=0
    def record_call(self,t):
        assert t in(LOOKUP,0x150489b0,DRAW),hex(t)
        args=tuple(map(U,self.arguments(6 if t==DRAW else 1)));self.calls.append((t,args));self.events.append(('CALL',t,args))
        if t==DRAW:self.draw_entry=(args,self.fcsr)
    def hook(self,t):raise AssertionError(('Unexpected opaque provider',hex(t)))
    def verify(self):
        args,csr=expected(self.c,self.initial)
        assert self.draw_entry==(args,csr)if args is not None else self.draw_entry is None,('draw input',self.c,self.draw_entry,args,hex(csr))
        assert self.r[2]==CURSOR+(40 if args is not None else 0),(self.c,'cursor',hex(self.r[2]))
        assert self.r[16:24]==self.before[16:24]and self.r[26:]==self.before[26:]and self.f[20:]==self.before_f[20:]
        return self

def corpus():
    i=0
    def case(**kw):
        nonlocal i;i+=1
        d=dict(seed=i,phase=8*(i%2),gate=1,alpha=255,mode=1,angle=0,palette=i%256,stale=0x3f800000,csr=(i%4)|((i%32)<<2));d.update(kw);return SimpleNamespace(**d)
    for angle in range(256):
        for rm in range(4):
            for alpha in(1,255):yield case(angle=angle,csr=rm,alpha=alpha)
    for value in(0,0x80000000,1,0x80000001,0x007fffff,0x00800000,0x3f000000,0x3f800000,0xbf800000,0x4f000000,0x7f7fffff,0x7f800000,0xff800000,0x7fc01234,0x7f801234,0xffc01234):
        for rm in range(4):yield case(mode=0,stale=value,csr=rm)
    for i in range(32):
        yield case(gate=0,mode=0,alpha=i);yield case(alpha=0,mode=0)

def main():
    assert not(O/'guest-progress-v11.json').exists();original,raw=streams();coverage=set();n=0
    for c in corpus():
        a,b=[Machine(w,c).run().verify()for w in(original,raw)]
        assert(a.memory,a.calls,a.fcsr,a.r[2])==(b.memory,b.calls,b.fcsr,b.r[2]),('connected state',c)
        coverage|={(pc-ENTRY)//4 for pc in a.visits if ENTRY<=pc<ENTRY+444};n+=1
        if n%500==0:print(json.dumps(dict(guest_cases=n)),flush=True)
    assert len(coverage)==96,len(coverage)
    row=dict(passed=True,cases=n,executions=n*2,full_original_lookup_words=48,full_original_draw_words=197,original_target_words_executed=len(coverage),dead_target_words_proved=15,raw_and_original_full_memory_calls_csr_and_cursor_equal=True,independent_draw_arguments_and_target_FCSR_checked=True,rounding_modes=4,stale_blend_tested_including_special_bits=True,portable_C_stale_branch_not_claimed=True,reference='masked SSE; hardware NaN payload, denormals and trap prefixes not claimed',source_installed=False,matching_credit=0)
    (O/'guest-progress-v11.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
