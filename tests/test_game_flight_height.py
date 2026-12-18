import struct,itertools
from tools.tests.test_game_area_sampler_recovery import AreaOracle
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_queued_segment_writer import STACK

ENTRY=0x150b1484
DIST,HEIGHT,MOVE,STUN=0x1505a6f8,0x15058ea4,0x15056b08,0x150585f0
TURN,ANGLE,ALIVE,END=0x15059140,0x15052760,0x150535f4,0x1502178c
OBJ,TABLE,PATHS,PATH=0x24000,0x26000,0x27000,0x28000

class Flight(AreaOracle):
    def record_call(self,target):self.calls.append(target)
    def execute(self,w):
        if w>>21==0x230 and w&63==3:
            self.f[w>>6&31]=bits(floating(self.f[w>>11&31])/floating(self.f[w>>16&31]))
        else:super().execute(w)
    def hook(self,target):
        a,b,c,d=self.r[4:8]
        assert self.get(OBJ+128,1)==10
        if target!=DIST:assert a==OBJ
        if target==DIST:
            assert a==0x800cc2d0+812*2 and b==OBJ
            self.f[0]=bits(128)
        if target==HEIGHT:
            rate,limit=(3,12) if self.kind==68 else (5,35)
            assert (b,c,d)==(bits(self.height),bits(rate),bits(self.height))
            assert [self.get(self.r[29]+k,4)for k in (16,20,24)]==list(map(bits,(-rate,limit,-limit)))
        if target==STUN:assert b==bits(.05)
        if target in (STUN,MOVE):
            self.memory.update(enumerate(struct.pack('>H',0x5000),OBJ+122))
            self.memory.update(enumerate(struct.pack('>H',42),OBJ+118))
        if target==TURN:assert self.get(OBJ+64,4)==bits(-157.5)
        if target==ANGLE:assert b==0xfffffff9
        if target==END:assert (b,c)==(0,0xffffffff)
        self.r[2]=self.alive

def replay(words):
    seen=set()
    cases=itertools.product((5,68,80,173,174,175,9),(0,1,3,14),(0,-3,10000),range(4))
    for j,(kind,mode,offset,flag) in enumerate(cases):
        mem={p:0xcd for p in range(STACK-512,STACK+128)}
        mem.update(dict.fromkeys(range(OBJ,OBJ+812),0xa5))
        def put(p,fmt,*args):mem.update(enumerate(struct.pack('>'+fmt,*args),p))
        def field(off,fmt,*args):put(OBJ+off,fmt,*args)
        field(4,'B',kind)
        field(24,'f',50)
        field(32,'ff',8,3)
        field(60,'f',16)
        field(118,'h',-7)
        field(256,'B',64 if flag==1 else 0)
        field(260,'B',int(flag==3))
        field(319,'B',1)
        field(384,'f',70)
        field(542,'B',2)
        field(546,'BBh',2,mode,offset)
        field(556,'H',8 if flag==2 else 0)
        put(0x800d20fc,'I',TABLE)
        put(TABLE+56,'h',-30)
        put(0x800cc2e8,'f',55)
        put(0x800cc2e8+1624,'f',102)
        put(0x800d2104,'I',PATHS)
        put(PATHS+4,'I',PATH)
        put(PATH+26,'h',234)
        vm=Flight(words,mem.copy(),(OBJ,0,0,0),entry=ENTRY,phase=j%2*8)
        vm.kind=kind
        vm.alive=j%3==1
        calls=[]
        field(128,'B',10)
        if flag==3:calls.append(STUN)
        else:
            if flag!=2:field(184,'f',0 if mode==3 else -4)
            if mode==14:
                calls.append(DIST)
                field(32,'ff',(52+offset)/8,0)
            elif flag!=1:
                calls.append(HEIGHT)
                vm.height=265 if mode==1 else 180
                if offset:vm.height=offset*8+(70 if kind in (9,68) else 0)
                if kind==68 or offset==10000:vm.height=234
            calls.append(MOVE)
        calls.append(TURN)
        if kind not in (9,80):calls.append(ANGLE)
        calls.append(ALIVE)
        if not vm.alive:calls.append(END)
        field(64,'f',-157.5)
        field(118,'H',42)
        field(122,'H',0x5000)
        vm.run()
        seen.update(vm.visits)
        assert vm.calls==calls
        diff=[(hex(k),v,vm.memory.get(k)) for k,v in mem.items() if not STACK-512<=k<STACK+128 and vm.memory.get(k)!=v]
        assert not diff,(j,diff)
    return seen,j+1

from pathlib import Path
import subprocess
import tempfile
import unittest
from tools.tests.test_game_projected_packet_draw import native_command
ROOT = Path(__file__).resolve().parents[2]


class FlightHeightTests(unittest.TestCase):
    def test_guest(self):
        rom=(ROOT/'conker/conker.us.bin').read_bytes()
        self.assertEqual(struct.unpack_from('>I',rom,0x22aaf8)[0],ENTRY)
        seen,n=replay(struct.unpack_from('>214I',rom,0xde934))
        self.assertEqual(n,336)
        self.assertEqual({i for i in range(214) if ENTRY+4*i not in seen},{86,155})

    def test_native(self):
        src=(ROOT/'conker/src/game/generated_DE5A0.c').read_text()
        end=src.index('\n}',src.index('void func_150B1484('))+2
        body=src[src.index('typedef struct { u8 pad[8]; s16 y;'):end]
        header=src[:src.index('extern f32 D_8009F8A0')]+r'''
f32 func_1505A6F8(struct127 *,struct127 *);
s32 *D_800D2104;
void func_15058EA4(struct127 *,f32,f32,f32,f32,f32,f32);
s32 func_15056B08(s32);
void func_15059140(struct127 *);
s32 func_150535F4(struct127 *);
void func_1502178C(void *,s32,s32);
'''
        harness=r'''
struct127 D_800CC2D0[3],actor;
PlayerY150B1484 D_800CC2E8[3];
Height150B1484 rows[2],*D_800D20FC=rows;
int moves,angles,stuns,ends,checks;
float func_1505A6F8(struct127 *p,struct127 *q){return p==D_800CC2D0+2?128:64;}
void func_15058EA4(struct127 *p,float a,float b,float c,float d,float e,float f){
    if(a==180&&b==5&&c==180&&d==-5&&e==35&&f==-35)checks++;
}
s32 func_15056B08(s32 p){moves++;actor.unk76=30;return 0;}
void func_15059140(struct127 *p){}
s32 func_150535F4(struct127 *p){return 0;}
void func_1502178C(void *p,s32 a,s32 b){if(!a&&b==-1)ends++;}
void func_150585F0(struct127 *p,float a){if(a==.05f)stuns++;}
s32 func_15052760(struct127 *p,s16 a){if(a==-7)angles++;return 0;}
int run(void){
    struct127 *p=&actor;
    rows[1].y=-30;p->unk13F=1;p->unk76=-7;p->id=5;p->unk7A=0x5000;p->y_velocity=8;
    func_150B1484(p);
    if(p->unk80!=10||p->unk40!=-157.5f||p->unkB8!=-4||checks!=1||angles!=1)return 42;
    D_800CC2E8[2].y=102;p->unk222=2;p->unk223=14;p->unk224=-4;
    p->xz_velocity=16;p->y_position=50;p->gravity=10;
    func_150B1484(p);
    if(p->gravity||p->y_velocity!=6)return 42;
    p->stunned=1;func_150B1484(p);
    return moves==2&&stuns==1&&ends==3?0:42;
}
__attribute__((force_align_arg_pointer)) void _start(void){
    __asm__ volatile("int $0x80" : : "a"(1), "b"(run()) : "memory");
}
'''
        with tempfile.TemporaryDirectory() as td:
            exe=Path(td)/'flight'
            def run(code,opt):
                subprocess.run(native_command(opt)+['-x','c','-','-o',exe],
                               input=header+code+harness,text=True,cwd=ROOT,check=True)
                return subprocess.run([exe],timeout=10).returncode
            for opt in ('-O0','-O2','-O3'):
                self.assertEqual(run(body,opt),0)
            for old,new in [('0.05f','0.06f'),('0x4000','0x4001'),('210.0f','211.0f'),('gravity = 0.0f','gravity = 1.0f')]:
                self.assertIn(old,body)
                self.assertEqual(run(body.replace(old,new),'-O2'),42)
