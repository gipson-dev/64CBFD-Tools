"""Line-camera dispatch with inherited guest stack words for every kind byte."""
from pathlib import Path
from dataclasses import dataclass
import itertools,math,struct
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_point_transform_match import put


from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests.test_game_projected_packet_draw import native_command
import subprocess, tempfile, unittest

R=Path(__file__).resolve().parents[2]
C=R/'conker'
ENTRY=0x1512dea4
OWNER=0x320000
CALLER=0x151283b8
HELPER=0x150495b0

@dataclass(frozen=True)
class Case:
    kind:int
    phase:int=0


def fixture(c):
    m={STACK+i:(i*17+0xa5)&255 for i in range(-512,512)}
    m.update({OWNER+i:(i*29+0x35)&255 for i in range(-16,0xa00)})
    for offset,value in ((0x874,4.),(0x878,5.),(0x87c,6.),(0x2bc,1.),(0x2c0,1.),(0x2c4,2.),
                         (0x880,.5),(0x884,.25),(0x888,-.5),(0x890,2.),(0x894,3.)):
        put(m,OWNER+offset,bits(value))
    m[OWNER+0x870]=c.kind
    put(m,STACK+c.phase-0x14,bits(7.));put(m,STACK+c.phase-0x0c,bits(-9.))
    return m

class Camera(FactoryOracle):
    def __init__(self,c,words,memory,caller,helper):
        code={ENTRY+i*4:w for i,w in enumerate(words)}
        code.update({HELPER+i*4:w for i,w in enumerate(helper)})
        FactoryOracle.__init__(self,caller,memory,c,entry=CALLER,s={},arguments=(OWNER,),connected=code)

    def record_call(self,t):
        assert t in (ENTRY,HELPER)
        self.calls.append((t,tuple(self.arguments(1 if t==ENTRY else 6))))

    def hook(self,t):raise AssertionError(hex(t))

    def execute(self,word):
        op,rs,rt,rd,fd,fn=word>>26,word>>21&31,word>>16&31,word>>11&31,word>>6&31,word&63
        if op==17 and rs==16 and fn==7:self.f[fd]=self.f[rd]^0x80000000;return
        if op==17 and rs==16 and fn==4:self.f[fd]=bits(math.sqrt(floating(self.f[rd])));return
        return super().execute(word)


def cases(elf,rom):
    caller=struct.unpack_from('>67I',rom,0x155868)
    helper=struct.unpack_from('>54I',rom,0x76a60)
    words=struct.unpack_from('>166I',rom,0x15b354)
    for addr,seq in [(CALLER,caller),(HELPER,helper),(ENTRY,words)]:
        pos=elf_slot_offset(elf,addr,len(seq)*4)
        assert struct.unpack_from('>'+str(len(seq))+'I',elf,pos)==seq
    expected=[]
    seen=set()
    for kind,snap,phase in itertools.product(range(256),[0,1],[0,8]):
        c=Case(kind,phase)
        m=fixture(c)
        m[OWNER+0x23c]=snap
        put(m,OWNER+0x2c,0x800000)
        # The dispatcher allocates 24 bytes before calling the line consumer.
        put(m,STACK+phase-24-20,bits(11.+phase))
        put(m,STACK+phase-24-12,bits(-15.-phase))
        for off,v in [(0x898,4.),(0x89c,3.),(0x8a0,.25),(0x8a4,-.5),(0x2f8,1.),(0x2fc,2.),(0x300,3.),(0x3c0,.125),(0x3c4,-.25),(0x3c8,.5),(0x7b4,.25)]:put(m,OWNER+off,bits(v))
        for off in (0,4):put(m,0x800a3710+off,struct.unpack_from('>I',rom,0x2481d0+off)[0])

        vm=Camera(c,words,m,caller,helper).run()
        assert vm.calls[0]==(ENTRY,(OWNER,)) and len(vm.calls)==(1 if snap else 6)
        seen.update(vm.visits)
        expected.append(bytes(vm.memory[OWNER+j] for j in range(0x9a0)))
    assert len(expected)==1024 and [i for i in range(166) if ENTRY+i*4 not in seen]==[53]
    return expected

FIELDS=(0x898,0x89c,0x8a0,0x8a4,0x2f8,0x2fc,0x300,0x3c0,0x3c4,0x3c8,0x8a8,0x8ac,0x8b0)
HARNESS=r'''
static struct108 cam;
static int phase,reads,bad;
f32 D_800A3710=1.4f, D_800A3714=1.4f;
f32 lineCameraStackFloat(s32 off) {
    if (off != (reads ? -12 : -20)) bad=1;
    reads++;
    return off==-20 ? 11.0f+phase : -15.0f-phase;
}
f32 sqrtf(f32 x) {
    __asm__("sqrtss %1,%0":"=x"(x):"x"(x));
    return x;
}
static int run(void) {
    static const unsigned offsets[]={0x898,0x89c,0x8a0,0x8a4,0x2f8,0x2fc,0x300,0x3c0,0x3c4,0x3c8,0x8a8,0x8ac,0x8b0};
    static const float before[]={4,3,.25,-.5,1,2,3,.125,-.25,.5,0,0,0};
    u8 *p=(u8 *)&cam;
    unsigned i,k,s,index=0;
    for (k=0;k<256;k++) for(s=0;s<2;s++) for(phase=0;phase<=8;phase+=8) {
        for(i=0;i<13;i++) *(f32 *)(p+offsets[i])=before[i];
        p[0x23c]=s;
        p[0x870]=k;
        *(f32 *)(p+0x7b4)=.25f;
        *(f32 *)(p+0x874)=4;
        *(f32 *)(p+0x878)=5;
        *(f32 *)(p+0x87c)=6;
        *(f32 *)(p+0x2bc)=1;
        *(f32 *)(p+0x2c0)=1;
        *(f32 *)(p+0x2c4)=2;
        *(f32 *)(p+0x880)=.5f;
        *(f32 *)(p+0x884)=.25f;
        *(f32 *)(p+0x888)=-.5f;
        *(f32 *)(p+0x890)=2;
        *(f32 *)(p+0x894)=3;
        reads=0;
        func_1512DEA4(&cam);
        if(bad || reads!=(k<4 ? 0 : 2))return 42;
        for(i=0;i<13;i++) if(*(u32 *)(p+offsets[i])!=gold[index++])return 42;
    }
    return 0;
}
void _start(void){
    __asm__ volatile("int $0x80" : : "a"(1), "b"(run()) : "memory");
}
'''
def native(src,expected):
    helper_src=(R/'conker/src/game/generated_76A60.c').read_text()
    helper_src=helper_src[helper_src.index('void func_150495B0('):helper_src.index('f32 func_15048A70')]
    fields=','.join(hex(struct.unpack_from('>I',row,off)[0]) for row in expected for off in FIELDS)
    h=helper_src+'\nstatic const u32 gold[]={'+fields+'};\n'+HARNESS
    with tempfile.TemporaryDirectory() as td:
        exe=Path(td)/'line'
        def run(t,opt):
            cmd=native_command(opt)+['-mstackrealign','-fno-strict-aliasing','-ffunction-sections','-Wl,--gc-sections','-x','c','-','-o',exe]
            p=subprocess.run(cmd,input=t+h,cwd=R,capture_output=True,text=True)
            assert not p.returncode,p.stderr[:1000]
            return subprocess.run([exe],timeout=10).returncode
        for opt in ('-O0','-O2','-O3'):
            rc=run(src,opt)
            assert rc==0,(opt,rc)
        for a,b in [('StackFloat(-20)','StackFloat(-12)'),('StackFloat(-12)','StackFloat(-20)'),('lateral * -line->z','lateral * line->z'),('40.0f','39.0f')]:
            assert a in src and run(src.replace(a,b),'-O2')==42,a


class LineCameraTests(unittest.TestCase):
    def test_dispatch_and_native(self):
        expected=cases((C/'build/conker.us.elf').read_bytes(),(C/'conker.us.bin').read_bytes())
        native((C/'src/game_15B200.c').read_text(),expected)
