import struct,math,itertools
from tools.tests.test_game_area_sampler_recovery import AreaOracle
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_queued_segment_writer import STACK

ENTRY,VIEW,START,UPDATE=0x151787ac,0x150a6360,0x10010f88,0x1000f91c
OBJ,POINT,CAMERA=0x24000,0x25000,0x26000
def rnd(x):return floating(bits(x))
class Tracker(AreaOracle):
    def record_call(self,target):self.calls.append(target)
    def execute(self,w):
        if w>>21==0x230 and w&63 in (4,13):
            x=floating(self.f[w>>11&31])
            self.f[w>>6&31]=bits(math.sqrt(x)) if w&63==4 else int(x)&0xffffffff
        elif w>>26==0 and w&63==4:
            self.r[w>>11&31]=(self.r[w>>16&31]<<(self.r[w>>21&31]&31))&0xffffffff
        else:super().execute(w)
    def hook(self,target):
        a,b,c,d=self.r[4:8]
        def stack(i):return self.get(self.r[29]+4*i,4)
        x,y,z=self.nextpos
        if target==VIEW:
            i=len(self.calls)-1
            assert (a,b,c,d)==(CAMERA+i*384,0x800d9c10+i*64,bits(x),bits(y))
            assert tuple(stack(n)for n in range(4,8))==(bits(z),bits(100),bits(100),bits(2500))
            result=(self.visible>>i)&1
        else:
            assert target in (START,UPDATE)
            assert (a,b,c,d)==(1186 if target==START else 521,10000,0,0)
            assert tuple(stack(n) for n in range(4,10))==(0,x&0xffffffff,y&0xffffffff,z&0xffffffff,100,800)
            result=733
        for r in (*range(1,16),24,25):self.r[r]=0xbad00000+r
        self.f[:20]=[bits(-555.0)]*20
        self.r[2]=result

def replay(words):
    seen=set()
    cases=itertools.product((False,True),((0,0,0),(1,0,0),(2,0,0),(116,0,0),(117,0,0),(-2,-3,4),(30,-40,120)),(-1,0,3),(0,1,2),(800,821,1400,1580,1600))
    for j,(pointer,delta,last,audio,size) in enumerate(cases):
        mem={p:0xcd for p in range(STACK-512,STACK+128)}
        mem.update(dict.fromkeys(range(OBJ,OBJ+56),0xa5))
        def put(p,fmt,*args):mem.update(enumerate(struct.pack('>'+fmt,*args),p))
        old=(-14,18,-20)
        target=tuple(a+b for a,b in zip(old,delta))
        if pointer:
            if delta==(30,-40,120):target=(16.5,-22.75,100.25)
            put(POINT,'fff',*target)
            put(OBJ+16,'Ih',POINT,-32768)
        else:put(OBJ+16,'hhh',*target)
        lift=10 if delta==(-2,-3,4) else 0
        put(OBJ+24,'iii',*old)
        put(OBJ+46,'Hhh',521 if audio==2 else 0,lift,size)
        put(OBJ+55,'B',int(audio!=0))
        for addr,word in ((0x80082fa0,last),(0x800be628,CAMERA),(0x800be9e4,2),(0x800a71e4,bits(2500))):
            put(addr,'I',word&0xffffffff)
        v=tuple(rnd(b-a)for a,b in zip(old,target))
        length=rnd(math.sqrt(rnd(rnd(rnd(v[0]*v[0])+rnd(v[1]*v[1]))+rnd(v[2]*v[2]))))
        pos=tuple(int(rnd(a+rnd(b*rnd(16/length)))) for a,b in zip(old,v)) if length>1 else old
        vm=Tracker(words,mem.copy(),(OBJ,0,0,0),entry=ENTRY,phase=j%2*8)
        vm.nextpos=pos
        vm.visible=j%16
        vm.run()
        seen.update(vm.visits)
        assert vm.calls==[VIEW]*(last+1)+[[],[START],[UPDATE]][audio]
        put(OBJ+40,'hhh',*old)
        put(OBJ+24,'iii',*pos)
        put(OBJ+54,'B',vm.visible&((1<<(last+1))-1))
        if audio==1:put(OBJ+46,'H',733)
        distance=sum((int(a)+b-c)**2 for a,b,c in zip(target,(0,lift,0),pos))
        put(OBJ+50,'h',min(1600,size+42) if distance>10000 else max(800,size-42))
        diff=[(hex(p),val,vm.memory.get(p))for p,val in mem.items()if not STACK-512<=p<STACK+128 and vm.memory.get(p)!=val]
        assert not diff,(j,delta,last,audio,size,distance,diff)
    return seen,j+1

from pathlib import Path
import subprocess
import tempfile
import unittest
from tools.tests.test_game_projected_packet_draw import native_command
ROOT = Path(__file__).resolve().parents[2]


class TrackerMotionTests(unittest.TestCase):
    def test_guest(self):
        rom=(ROOT/'conker/conker.us.bin').read_bytes()
        self.assertEqual(struct.unpack_from('>I',rom,0x230b30)[0],ENTRY)
        seen,n=replay(struct.unpack_from('>251I',rom,0x1a5c5c))
        self.assertEqual(n,630)
        # Dead duplicate load after the unconditional transfer.
        self.assertEqual(seen,set(range(ENTRY,ENTRY+1004,4))-{ENTRY+225*4})

    def test_native(self):
        self.check_native((ROOT/'conker/src/game/generated_1A5440.c').read_text())

    def check_native(self,src):
        body=src[src.index('extern s32 D_80082FA0,'):src.index('\n}',src.index('void func_151787AC('))+2]
        header=r'''
typedef int s32;
typedef unsigned int u32;
typedef unsigned char u8;
typedef short s16;
typedef unsigned short u16;
typedef float f32;
float sqrtf(float a){float r; __asm__("sqrtss %1,%0":"=x"(r):"x"(a)); return r;}
'''
        harness=r'''
s32 D_80082FA0=1,D_800BE9E4=2;
u8 cameras[768],*D_800BE628=cameras;
float D_800D9C10[2][4][4],point[3]={0,0,200};
int calls,starts,updates;
Tracker151787AC *switch_target;
int func_150A6360(u8 *p,float m[4][4],float x,float y,float z,float a,float b,float c){
    int i=calls++%2;
    if(p!=cameras+i*384||m!=D_800D9C10[i]||a!=100||b!=100||c!=2500) return 0;
    if(calls==3)point[2]=16;
    if(calls==7){
        switch_target->target.point=point;
        switch_target->targetZ=-32768;
    }
    return i;
}
u16 func_10010F88(int id,u16 a,s16 b,u8 c,int d,s16 x,s16 y,s16 z,s16 e,s16 f){
    starts++;return id==0x4a2&&x==16&&a==10000?733:0;
}
void func_1000F91C(u16 id,u16 a,s16 b,u8 c,int d,s16 x,s16 y,s16 z,s16 e,s16 f){
    if(id==733&&z==16)updates++;
}
int run(void){
    Tracker151787AC t={0};
    t.audio=1;t.size=1000;t.target.fixed.x=116;
    func_151787AC(&t);
    if(t.x!=16||t.size!=958||t.sound!=733||t.mask!=2||starts!=1)return 42;
    t.x=0;t.targetZ=-32768;t.target.point=point;
    func_151787AC(&t);
    if(t.z!=16||updates!=1||t.size!=916||calls!=4)return 42;
    t.audio=0;t.lift=101;
    func_151787AC(&t);
    if(t.oldZ!=16||t.size!=958||updates!=1||calls!=6)return 42;
    /* Switch from a far fixed target to a nearby live point during visibility. */
    Tracker151787AC other={0};
    other.target.fixed.x=200;
    other.size=1200;
    switch_target=&other;
    func_151787AC(&other);
    if(other.x!=16||other.size!=1158||calls!=8)return 42;
    return 0;
}
__attribute__((force_align_arg_pointer)) void _start(void){
    __asm__ volatile("int $0x80" : : "a"(1), "b"(run()) : "memory");
}
'''
        with tempfile.TemporaryDirectory() as td:
            exe=Path(td)/'tracker'
            def run(code,opt):
                subprocess.run(native_command(opt)+['-Wno-unused-variable','-x','c','-','-o',exe],
                               input=header+code+harness,text=True,cwd=ROOT,check=True)
                return subprocess.run([exe],timeout=10).returncode
            for opt in ('-O0','-O2','-O3'):
                self.assertEqual(run(body,opt),0)
            # Disabling only the post-callback reload must fail the switch case.
            gate='if ((t->targetZ == -32768) != 0)'
            self.assertEqual(body.count(gate),2)
            head,_,tail=body.rpartition(gate)
            self.assertEqual(run(head+'if (t->size != 1200 && t->targetZ == -32768)'+tail,'-O2'),42)
            for old,new in [('dist >','dist >='),('16.0f /','15.0f /'),('0x4A2','0x4A1'),('y += t->lift','y += 0')]:
                self.assertIn(old,body)
                self.assertEqual(run(body.replace(old,new),'-O2'),42)
