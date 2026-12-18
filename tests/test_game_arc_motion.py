"""Arc callback at ROM 0x14c3f0. Trigonometry and game services are controlled hooks."""
import math,struct
from tools.tests.test_game_area_sampler_recovery import AreaOracle
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_queued_segment_writer import STACK
ENTRY=0x1511EF40
OBJ,ARC,ACT=0x20000,0x21000,0x24000
ALLOC,ZERO,RESET,STATE=0x10003c40,0x100226f0,0x151239cc,0x15123934
MARK,READ,COS,SIN=0x15086d48,0x15086cbc,0x15047c00,0x15047d60
def rnd(x):return floating(bits(x))
class ArcOracle(AreaOracle):
    def record_call(self,target):self.calls.append(target)
    def execute(self,w):
        if w>>21==0x230 and w&63 in (3,4,13):
            x=floating(self.f[w>>11&31])
            self.f[w>>6&31]={3:lambda:bits(x/floating(self.f[w>>16&31])),4:lambda:bits(math.sqrt(x)),13:lambda:int(x)&0xffffffff}[w&63]()
        else:super().execute(w)
    def hook(self,target):
        a,b,c,d=self.r[4:8]
        ret=0
        if target==ALLOC:
            assert (a,b,c,d)==(36,1,0,0)
            ret=ARC
        elif target==ZERO:
            assert (a,b)==(ARC,36)
            for j in range(36):self.put(ARC+j,0,1)
        elif target==RESET:assert (a,b)==(ACT,10)
        elif target==STATE:
            assert (a,b,c,d)==(ACT,0x400000,0,123)
            assert bytes(self.memory[self.r[29]+16+j] for j in range(4))==struct.pack('>I',10)
        elif target==MARK:
            assert a==40
            ret=1234
        elif target==READ:
            assert a==1234
            for p,v in zip((b,c,d),(16.5,200,-4.75)):self.put(p,bits(v),4)
        else:
            assert target in (COS,SIN)
            assert self.f[12]==bits(rnd(self.angle*rnd(math.pi))/180)
        for r in (*range(1,16),24,25):self.r[r]=0xBAD00000+r
        self.r[2]=ret
        self.f[:20]=[bits(-555.0)]*20
        self.f[0]=bits(.5 if target==COS else -.75)
def cases():
    for phase in (0,1,2,3):
        for timer in (None,0,-1,1,2,3):
            for mode in (0,1,2):
                for angle in (-90,88,89):
                    yield phase,timer,mode,angle
def replay(words):
    seen=set()
    for j,(phase,timer,mode,angle) in enumerate(cases()):
        mem={p:0xcd for p in range(STACK-512,STACK+128)}
        def put(p,fmt,*v):mem.update(enumerate(struct.pack('>'+fmt,*v),p))
        put(0x800be9e4,'I',2)
        put(0x800a3378,'f',math.pi)
        put(0x800dbff0,'I',ACT-0x9a0)
        put(0x80082fa0,'I',int(mode!=2))
        put(0x800cc2d0+812+20,'fff',10.5,-12.75,3.25)
        put(OBJ+124,'III',0 if timer is None else ARC,phase,1)
        put(OBJ+16,'hhh',11,-22,33)
        put(OBJ+110,'B',0)
        put(ARC,'7fh6x',20,30,40,6,angle,8,-4,timer or 0)
        put(ACT+44,'I',0x400000 if mode==1 else 0)
        put(ACT+308,'I',123)
        for off in (0x2a4,0x2bc,0x2f8):put(ACT+off,'fff',-1,-2,-3)
        vm=ArcOracle(words,mem.copy(),(OBJ,0,0,0),entry=ENTRY,phase=(j%2)*8)
        vm.angle=0 if timer is None else angle
        vm.run()
        seen.update(vm.visits)
        calls=[]
        if timer is None:
            calls.extend([ALLOC,ZERO])
            put(OBJ+124,'I',ARC)
            put(ARC,'36x')
        elif timer>0:
            put(ARC+28,'h',timer-2)
            if timer<=2:calls.append(RESET)
        if phase==1:
            calls.extend([MARK,READ])
            put(OBJ+16,'hhh',10,88,3)
            put(ARC,'7f',13.5,87.25,-.75,5,-90,3,-4)
            put(OBJ+128,'I',2)
        if phase==2:
            if mode!=2:
                if mode==0:calls.append(STATE)
                for off in (0x2a4,0x2bc):put(ACT+off,'fff',11,-22,33)
                put(ACT+0x2f8,'fff',0,300,0)
                put(ARC+28,'h',60)
            calls.extend([COS,SIN])
            put(OBJ+16,'hhh',*((0,0,0) if timer is None else (14,33,43)))
            put(ARC+16,'f',min(vm.angle+2,90))
            if vm.angle+2>90:
                if mode!=2:calls.append(RESET)
                put(OBJ+128,'I',0)
                put(OBJ+110,'B',1)
        assert vm.calls==calls,(j,vm.calls,calls)
        assert {p:v for p,v in vm.memory.items() if not STACK-512<=p<STACK+128}=={p:v for p,v in mem.items() if not STACK-512<=p<STACK+128},j
    return seen,j+1

import subprocess,tempfile,unittest
from pathlib import Path
from tools.tests.test_game_projected_packet_draw import native_command
ROOT = Path(__file__).resolve().parents[2]

class ArcMotionTests(unittest.TestCase):
    def test_guest(self):
        rom=(ROOT/'conker/conker.us.bin').read_bytes()
        self.assertEqual(struct.unpack_from('>I',rom,0x22da68)[0],ENTRY)
        seen,n=replay(struct.unpack_from('>247I',rom,0x14c3f0))
        self.assertEqual(n,216)
        # Word 123 is a duplicate immediate after an unconditional branch's delay slot.
        self.assertEqual(seen,set(range(ENTRY,ENTRY+988,4))-{ENTRY+4*123})

    def test_native(self):
        src=(ROOT/'conker/src/game/generated_142560.c').read_text()
        body=src[src.index('extern f32 D_800A3378;'):src.index('\n}',src.index('void func_1511EF40('))+2]
        header=r'''
typedef unsigned char u8;
typedef short s16;
typedef int s32;
typedef float f32;
#define NULL ((void *)0)
typedef struct {u8 pad[20]; f32 x_position,y_position,z_position; u8 rest[780];} struct127;
struct127 D_800CC2D0[26];
static s32 D_800BE9E4=2,D_80082FA0=1;
f32 D_800A3378=3.14159265f;
u8 actors[4928] __attribute__((aligned(16)));
u8 *D_800DBFF0=actors;
s32 allocate_memory(s32,s32,s32,s32);
void bzero(void *,int);
__attribute__((pure)) float cosf(float),sinf(float);
'''
        harness=r'''
ArcState1511EF40 pool;
int error,resets,states,allocs;
int allocate_memory(int n,int b,int c,int d){
    allocs++; if(n!=36||b!=1||c||d)error=1; return (int)&pool;
}
void bzero(void *p,int n){if(p!=&pool||n!=36)error=1;pool=(ArcState1511EF40){0};}
__attribute__((noinline)) int func_151239CC(u8 *a,int b){if(a!=actors+2464||b!=10)error=1;resets++;return 0;}
int func_15123934(u8 *a,int b,int c,int d,int e){
    if(a!=actors+2464||b!=0x400000||c||d!=123||e!=10)error=1;states++;return 0;
}
int func_15086D48(int n){return n+1;}
int func_15086CBC(int id,float *x,float *y,float *z){
    if(id!=41)error=1;*x=16.5f;*y=200;*z=-4.75f;return 0;
}
float sqrtf(float a){if(a!=25)error=1;return 5;}
float rad;
float cosf(float a){if(a!=rad)__builtin_trap();return .5f;}
float sinf(float a){if(a!=rad)__builtin_trap();return -.75f;}
int run(void){
    u8 *a=actors+2464;
    *(int *)(a+0x134)=123;
    D_800CC2D0[1].x_position=10.5f;
    D_800CC2D0[1].y_position=-12.75f;
    D_800CC2D0[1].z_position=3.25f;
    ArcObject1511EF40 obj={.index=1,.phase=1};
    pool.timer=1;
    func_1511EF40(&obj);
    if(error||allocs!=1||resets||obj.arc!=&pool||obj.phase!=2||obj.y!=88||
       pool.y!=87.25f||pool.x!=13.5f||pool.z!=-.75f||pool.angle!=-90||pool.radius!=5)return 42;
    for(int k=0;k<91;k++){
        rad=(-90+2*k)*D_800A3378/180.f;
        float x=obj.x,y=obj.y,z=obj.z;
        func_1511EF40(&obj);
        if(error||states!=k+1||pool.timer!=60||obj.x!=11||obj.y!=89||obj.z!=2||
           *(float *)(a+0x2A4)!=x||*(float *)(a+0x2C0)!=y||*(float *)(a+0x2AC)!=z||
           *(float *)(a+0x2FC)!=300||obj.done!=(k==90)||resets!=(k==90))return 42;
    }
    if(pool.angle!=90||obj.phase)return 42;
    for(int k=0;k<31;k++)func_1511EF40(&obj);
    D_80082FA0=0;obj.phase=2;obj.done=0;pool.angle=89;
    rad=89*D_800A3378/180.f;
    func_1511EF40(&obj);
    if(!obj.done||states!=91)return 42;
    return error||resets!=2||pool.timer||allocs!=1?42:0;
}
__attribute__((force_align_arg_pointer)) void _start(void){
    __asm__ volatile("int $0x80" : : "a"(1), "b"(run()) : "memory");
}
'''
        with tempfile.TemporaryDirectory() as td:
            exe=Path(td)/'arc'
            def run(code,opt):
                # The out-of-range path skips both actor uses. Only trig calls
                # separate the two tests on that path and neither changes the limit.
                subprocess.run(native_command(opt)+['-Wno-error=maybe-uninitialized','-fno-strict-aliasing','-x','c','-','-o',exe],
                               input=header+code+harness,text=True,cwd=ROOT,check=True)
                return subprocess.run([exe],timeout=10).returncode
            for opt in ('-O0','-O2','-O3'):
                self.assertEqual(run(body,opt),0)
            for old,new in [('> 90.0f','>= 90.0f'),('timer = 60','timer = 59'),
                            ('= 300.0f','= 301.0f'),('<= D_80082FA0','< D_80082FA0')]:
                self.assertIn(old,body)
                self.assertEqual(run(body.replace(old,new),'-O2'),42)
