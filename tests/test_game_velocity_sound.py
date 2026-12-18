import struct,itertools
from tools.tests.test_game_area_sampler_recovery import AreaOracle
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_queued_segment_writer import STACK

ENTRY,PROBE,STEP=0x1511650c,0x15116888,0x1511515c
START,UPDATE,STOP=0x10010f88,0x1000f91c,0x100111c8
OBJ=0x24000
def rnd(x):return floating(bits(x))
def signed(x):return (x^0x80000000)-0x80000000

class Motion(AreaOracle):
    def record_call(self,target):self.calls.append(target)
    def execute(self,w):
        op,s,t,r,d,f=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==53:
            self.f[t]=struct.unpack('>d',self.get(self.r[s]+(w&65535),8).to_bytes(8,'big'))[0]
        elif op==17 and s==20 and f==33:self.f[d]=float(signed(self.f[r]))
        elif op==17 and s==17 and f==2:self.f[d]=self.f[r]*self.f[t]
        elif op==17 and s==17 and f==13:self.f[d]=int(self.f[r])&0xffffffff
        elif op==17 and s==16 and f==5:self.f[d]=self.f[r]&0x7fffffff
        elif op==17 and s==16 and f==13:self.f[d]=int(floating(self.f[r]))&0xffffffff
        else:super().execute(w)
    def hook(self,target):
        a,b,c,d=self.r[4:8]
        result=0
        if target==PROBE:
            assert (a,b,c,d)==(0xfffffff6,30,OBJ+124,0x800cc2d0)
            result=self.impulse&0xffffffff
        elif target==STEP:
            assert a==OBJ and self.get(OBJ+60,4)==self.velocity
            self.memory.update(enumerate(struct.pack('>f',self.speed),OBJ+100))
        elif target==STOP:assert a==77
        else:
            assert target in (START,UPDATE)
            level=min(1,rnd(abs(self.speed)*rnd(.1)))
            assert (a,b,c,d)==(1580 if target==START else 77,int(rnd(20000+rnd(12767*level))),int(rnd(rnd(level*500)-500))&0xffffffff,0)
            assert [self.get(self.r[29]+i,4) for i in range(16,40,4)]==[0xffffffff,0xfffffff6,20,30]+([1000,6000] if target==START else [200,2000])
            result=145
        self.r[2]=result

def replay(words):
    seen=set()
    cases=itertools.product((-800,-1,0,1,900),(-1,0,1,5),((0,0,0),(4,0,-9),(4,1,-9),(4,1,17)),((0,77,2),(1580,0,.01),(1580,77,-3),(1580,0,4.5),(1580,77,15)))
    for j,(value,timer,(flags,mode,probe),(sound,handle,speed)) in enumerate(cases):
        mem={p:0xcd for p in range(STACK-512,STACK+128)}
        mem.update(dict.fromkeys(range(OBJ,OBJ+132),0xa5))
        def put(p,fmt,*args):mem.update(enumerate(struct.pack('>'+fmt,*args),p))
        put(OBJ+16,'hhh',-10,20,30)
        put(OBJ+60,'hH',value,0xa55a)
        put(OBJ+79,'B',flags)
        put(OBJ+116,'H',handle)
        put(OBJ+128,'i',timer)
        put(0x800a2fb8,'dfffff',-.0032,.1,12767,20000,.01,.01)
        put(0x800be9e4,'i',2)
        vm=Motion(words,mem.copy(),(OBJ,mode,sound,bits(500)),entry=ENTRY,phase=j%2*8)
        impulse=max(0,probe>>3) if mode else probe>>3
        v=value+impulse
        if impulse:timer=0
        if timer>0:
            v+=1 if v>0 else -1
            timer=timer-2 if timer>2 else -1
        else:
            v+=int(-.0032*v)
            if v:
                v+=-1 if v>0 else 1
                if not v and not impulse:timer=20 if not timer else 0
        vm.impulse=probe
        vm.speed=rnd(speed)
        vm.velocity=((v&65535)<<16)|0xa55a
        vm.run()
        seen.update(vm.visits)
        calls=([PROBE] if flags else [])+[STEP]
        if sound and vm.speed>rnd(.01):
            calls.append(UPDATE if handle else START)
            if not handle:handle=145
        elif sound and handle:
            calls.append(STOP)
            handle=0
        assert vm.calls==calls
        put(OBJ+60,'I',vm.velocity)
        put(OBJ+100,'f',speed)
        put(OBJ+116,'H',handle)
        put(OBJ+128,'i',timer)
        assert all(vm.memory.get(k)==v for k,v in mem.items() if not STACK-512<=k<STACK+128)
    return seen,j+1


from pathlib import Path
import subprocess
import tempfile
import unittest
from tools.tests.test_game_projected_packet_draw import native_command
ROOT = Path(__file__).resolve().parents[2]


class VelocitySoundTests(unittest.TestCase):
    def test_guest(self):
        rom=(ROOT/'conker/conker.us.bin').read_bytes()
        for p in (0xeb6ec,0xf4d68,0xf4d78):
            self.assertEqual(struct.unpack_from('>I',rom,p)[0],0x0c000000|(ENTRY>>2))
        seen,n=replay(struct.unpack_from('>223I',rom,0x1439bc))
        self.assertEqual(n,400)
        self.assertEqual({i for i in range(223) if ENTRY+4*i not in seen},{74,*range(133,151)})

    def test_native(self):
        src=(ROOT/'conker/src/game/generated_142560.c').read_text()
        end=src.index('\n}',src.index('void func_1511650C('))+2
        body=src[src.rindex('s32 func_15116888(',0,end):end]
        header=r'''
typedef int s32;
typedef unsigned int u32;
typedef unsigned char u8;
typedef short s16;
typedef unsigned short u16;
typedef float f32;
typedef double f64;
s32 D_800BE9E4=2;
u8 D_800CC2D0[16];
float fabsf(float a){return __builtin_fabsf(a);}
void func_1511515C(u8 *);
'''
        harness=r'''
double D_800A2FB8=-.0032;
float D_800A2FC0=.1f,D_800A2FC4=12767,D_800A2FC8=20000,D_800A2FCC=.01f,D_800A2FD0=.01f;
int probes,steps,starts,updates,stops;
float speed;
s32 func_15116888(int x,int z,void *scratch,void *actor){
    probes++;return -9;
}
void func_1511515C(u8 *p){steps++;((Motion1511650C*)p)->speed=speed;}
u16 func_10010F88(int id,u16 a,s16 b,u8 c,int d,s16 x,s16 y,s16 z,s16 e,s16 f){
    starts++;return id==1580&&a==32767&&b==0&&e==1000&&f==6000?73:0;
}
void func_1000F91C(u16 id,u16 a,s16 b,u8 c,int d,s16 x,s16 y,s16 z,s16 e,s16 f){
    if(id==73&&a==26383&&b==-250&&e==200&&f==2000)updates++;
}
void func_100111C8(u16 id){if(id==73)stops++;}
int run(void){
    Motion1511650C m={0};
    /* Seed the union member read by C independently on this little-endian host. */
    m.velocity.high=1;m.flags=4;speed=15;
    func_1511650C(&m,1,1580,500);
    if(m.timer!=20||m.sound!=73||m.velocity.word!=1||starts!=1)return 42;
    m.velocity.high=5;m.timer=2;speed=5;
    func_1511650C(&m,1,1580,500);
    if(m.timer!=-1||m.velocity.word!=0x60005||updates!=1)return 42;
    m.velocity.high=900;speed=.01f;
    func_1511650C(&m,0,1580,500);
    if(m.timer||m.velocity.word!=(895<<16|900)||m.sound||stops!=1)return 42;
    if(steps!=3||probes!=3)return 42;
    return 0;
}
__attribute__((force_align_arg_pointer)) void _start(void){
    __asm__ volatile("int $0x80" : : "a"(1), "b"(run()) : "memory");
}
'''
        with tempfile.TemporaryDirectory() as td:
            exe=Path(td)/'motion'
            def run(code,opt):
                subprocess.run(native_command(opt)+['-x','c','-','-o',exe],
                               input=header+code+harness,text=True,cwd=ROOT,check=True)
                return subprocess.run([exe],timeout=10).returncode
            for opt in ('-O0','-O2','-O3'):
                self.assertEqual(run(body,opt),0)
            for old,new in [('timer = 20','timer = 19'),('>> 3','>> 2'),('> D_800A2FD0','>= D_800A2FD0'),('200, 2000','200, 2001')]:
                self.assertIn(old,body)
                self.assertEqual(run(body.replace(old,new),'-O2'),42)
