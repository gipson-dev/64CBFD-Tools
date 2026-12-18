import struct,itertools
from tools.tests.test_game_area_sampler_recovery import AreaOracle
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_queued_segment_writer import STACK

ENTRY,FLOAT,INT,EMIT,OFFSET=0x150df4b8,0x150ada68,0x150ada20,0x15149550,0x15143874
POS=0x24000
def rnd(x):return floating(bits(x))

class Radial(AreaOracle):
    def record_call(self,target):self.calls.append(target)
    def execute(self,w):
        if w>>26==0 and w&63==27:
            self.rem=self.r[w>>21&31]%self.r[w>>16&31]
        elif w>>26==0 and w&63==16:self.r[w>>11&31]=self.rem
        else:super().execute(w)
    def hook(self,target):
        a,b,c,d=self.r[4:8]
        i=self.index
        assert target==self.sequence.pop(0)
        if target==FLOAT:self.f[0]=bits(next(self.floats))
        elif target==INT:self.r[2]=next(self.ints)
        elif target==OFFSET:
            assert (a,b,c,d)==(self.angle&255,bits(30),self.packet,self.packet+8)
            self.put(c,bits(3*i),4)
            self.put(d,bits(-4*i),4)
        else:
            assert target==EMIT and (b,c,d)==(10,0,0)
            assert (self.get(self.r[29]+16,4),self.get(self.r[29]+20,4))==(self.channel,self.group)
            if i==0:self.packet=a
            assert a==self.packet
            actual=bytes(self.memory[a+j] for j in range(72))
            scale=1 if not i else .75
            x=scale+self.samples[2*i]*.5
            y=scale+self.samples[2*i+1]*.5
            expected=struct.pack('>8f3h4BH4BiB3x4f',12+3*i,-5,24-4*i,
                rnd(22.6)*x,rnd(57.969)*y,rnd(13.786)*x,rnd(42.714)*y,rnd(118.763)*y,
                0x6231,0x1a4d,150+self.duration%151,0,0,0,255,1,100+self.red%156,255,0,
                int(i==0),0,15,0,10000,.045,.7)
            assert actual[:53]==expected[:53] and actual[56:]==expected[56:],(i,actual.hex(),expected.hex())
            self.index+=1
            self.r[2]=0

def replay(words):
    seen=set()
    for j,(extra,duration,red,channel) in enumerate(itertools.product(range(1,4),(0,150,151,0xffffffff),(0,155,156,0x80000000),(0,73,255))):
        mem={p:0xcd for p in range(STACK-512,STACK+128)}
        def put(p,fmt,*args):mem.update(enumerate(struct.pack('>'+fmt,*args),p))
        put(POS,'fff',12,-5,24)
        put(0x800a0f28,'11f',22.6,13.786,57.969,42.714,118.763,10000,.045,.7,57.969,42.714,118.763)
        vm=Radial(words,mem,(POS,17,23,0x12340000|channel),entry=ENTRY,phase=j%2*8)
        vm.group=0x81234567
        vm.put(vm.r[29]+16,vm.group,4)
        vm.duration,vm.red,vm.channel=duration,red,channel
        vm.angle=0x80000000|j
        vm.ints=iter([duration,red,extra-1]+[vm.angle,duration,red]*extra)
        vm.samples=[0,.5,.75,.25,.125,.875,.5,0]
        vm.floats=iter(vm.samples)
        vm.index=0
        packet=[FLOAT,FLOAT,INT,INT,EMIT]
        vm.sequence=packet+[INT]+([INT,OFFSET]+packet)*extra
        vm.run()
        assert not vm.sequence and vm.index==1+extra
        seen.update(vm.visits)
    return seen,j+1

from pathlib import Path
import subprocess
import tempfile
import unittest
from tools.tests.test_game_projected_packet_draw import native_command
ROOT = Path(__file__).resolve().parents[2]


class RadialBurstTests(unittest.TestCase):
    def test_guest(self):
        rom=(ROOT/'conker/conker.us.bin').read_bytes()
        self.assertEqual(struct.unpack_from('>I',rom,0x234524)[0],ENTRY)
        self.assertEqual(rom[0x10ccc4:0x10ccd0],bytes(12))
        self.assertEqual(rom[0x2459e8:0x245a14],struct.pack('>11f',22.6,13.786,57.969,42.714,118.763,10000,.045,.7,57.969,42.714,118.763))
        seen,n=replay(struct.unpack_from('>215I',rom,0x10c968))
        self.assertEqual(n,144)
        self.assertEqual({i for i in range(215) if ENTRY+4*i not in seen},{72,96,176,185})

    def test_native(self):
        src=(ROOT/'conker/src/game/generated_10C170.c').read_text()
        end=src.index('\n}',src.index('void func_150DF4B8('))+2
        body=src[src.index('typedef struct { f32 x, y, z; } Position150DF4B8;'):end]
        header=r'''
typedef int s32;
typedef unsigned int u32;
typedef unsigned char u8;
typedef short s16;
typedef unsigned short u16;
typedef float f32;
s32 func_150ADA20(void);
'''
        harness=r'''
static int submitted,ints,floats,errors;
static Position150DF4B8 origin={3,4,5};
s32 func_150ADA20(void){
    static const int draws[]={150,155,2,257,0,0,258,0,0,259,0,0};
    return draws[(ints++)%12];
}
float func_150ADA68(void){return floats++%2?.5f:0;}
void func_15143874(s16 angle,float radius,float *x,float *z){
    if(angle!=submitted||radius!=30)errors++;
    *x=angle;*z=-angle;
}
void *func_15149550(Packet150DF4B8 *p,u8 priority,u8 lookup,int mode,u8 channel,int group){
    int i=submitted++;
    if(priority!=10||lookup||mode||channel!=211||group!=-17)errors++;
    if(p->pos.x!=3+2*i||p->pos.y!=4||p->pos.z!=5-i)errors++;
    if(p->code0!=0x6231||p->code1!=0x1a4d||p->duration!=(i?150:300))errors++;
    if(p->secondColor[0]!=(i?100:255)||p->enabled!=!i||p->kind34!=15)errors++;
    if(p->size0!=22.6f*(i?.75f:1.f)||p->delta1!=42.714f*(i?1.f:1.25f))errors++;
    origin.x++;
    return 0;
}
int run(void){
    func_150DF4B8(&origin,0,0,211,-17);
    return !errors&&ints==12&&floats==8&&submitted==4?0:42;
}
__attribute__((force_align_arg_pointer)) void _start(void){
    __asm__ volatile("int $0x80" : : "a"(1), "b"(run()) : "memory");
}
'''
        with tempfile.TemporaryDirectory() as td:
            exe=Path(td)/'burst'
            def run(code,opt):
                subprocess.run(native_command(opt)+['-x','c','-','-o',exe],
                               input=header+code+harness,text=True,cwd=ROOT,check=True)
                return subprocess.run([exe],timeout=10).returncode
            for opt in ('-O0','-O2','-O3'):
                self.assertEqual(run(body,opt),0)
            for old,new in [('% 151','% 150'),('% 156','% 155'),('30.0f','31.0f'),('0.75f','0.5f')]:
                self.assertIn(old,body)
                self.assertEqual(run(body.replace(old,new),'-O2'),42)
