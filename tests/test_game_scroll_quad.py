import itertools,struct
from tools.tests.test_game_area_sampler_recovery import AreaOracle
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_queued_segment_writer import STACK

ENTRY=0x150d1810
VIEW,STATE,TEX,ROT,MUL,PACK=0x1501a490,0x1501a680,0x150950d4,0x151102cc,0x150a7a48,0x150a7790
DL,CAM,MTX,VERT=0x20000,0x24000,0x26000,0x28000

class ScrollQuad(AreaOracle):
    def record_call(self,target):self.calls.append(target)
    def execute(self,w):
        if w>>21==0x230 and w&63==13:
            self.f[w>>6&31]=int(floating(self.f[w>>11&31]))&0xffffffff
        else:super().execute(w)
    def hook(self,target):
        a,b,c,d=self.r[4:8]
        def args(n):return [self.get(self.r[29]+16+4*k,4) for k in range(n)]
        if target==VIEW:
            assert (a,b,c,d)==(DL+32,self.view,0,0) and args(2)==[0,0]
            self.r[2]=a+8
        elif target==STATE:
            assert a==DL+40
            self.r[2]=a+16
        elif target==TEX:
            assert (a,c,d)==(DL+56,0,0) and args(6)==[0,0,2,256,256,3]
            assert bytes(self.memory[b+i] for i in range(11))==struct.pack('>IHHBBB',0xabcde000,4,256,0,3,0)
            self.r[2]=a+24
        elif target==ROT:
            assert (b,c,d)==(0,0,bits(-7.5))
            self.rotation=a
        elif target==MUL:
            assert a==self.rotation and b==CAM+384*self.view+188
            self.combined=c
        else:
            assert target==PACK and a==self.combined and b==MTX+64*self.slot
        self.f[:20]=[bits(-31)]*20

def replay(words):
    seen=set()
    cases=itertools.product((0,0x31,0x32,0x33,0x34,0x3f,0x40),range(4),range(2),(-412.25,-1.25,0,.75,420))
    for j,(scene,view,frame,scroll) in enumerate(cases):
        mem={p:0xcd for p in range(STACK-512,STACK+128)}
        mem.update(dict.fromkeys(range(DL,DL+144),0xa5))
        mem.update(dict.fromkeys(range(VERT,VERT+512),0x5a))
        def put(p,fmt,*args):mem.update(enumerate(struct.pack('>'+fmt,*args),p))
        for p,v in [(0x800be9f0,scene),(0x80082fa4,view),(0x800dbe80,0xabcde000),(0x800be628,CAM),(0x800dbeb0,MTX)]:
            put(p,'I',v)
        put(0x800be9c0,'B',frame)
        put(CAM+384*view+184,'H',0xf123)
        for i in range(8):put(0x800dbe88+4*i,'I',VERT+64*i)
        vm=ScrollQuad(words,mem.copy(),(DL,bits(1),bits(2),bits(3)),entry=ENTRY,phase=j%2*8)
        vm.view=view
        vm.slot=slot=view*2+frame
        for i,v in enumerate([bits(scroll),bits(5),bits(-7.5),0x80000100]):
            vm.put(vm.r[29]+16+4*i,v,4)
        vm.run()
        seen.update(vm.visits)
        assert vm.calls==[VIEW,STATE,TEX,ROT,MUL,PACK] and vm.r[2]==DL+120
        put(DL,'8I',0xd7000002,0xffffffff,0xe7000000,0,0xef082c0f,0xf0a4004,0xfcffffff,0xfffcf279)
        put(DL+80,'10I',0xda380007,MTX+64*slot,0xda380003,0x80089470,0xdb0e0000,0xf123,
            0x01004008,VERT+64*slot,0x06000204,0x406)
        lo,hi=(158,550) if scene in (50,51,63) else (237,612)
        for i,v in enumerate([lo,lo,hi,hi]):
            put(VERT+64*slot+16*i+10,'H',(v*32+int(scroll*81))&65535)
        diff=[(hex(k),v,vm.memory.get(k)) for k,v in mem.items() if not STACK-512<=k<STACK+128 and vm.memory.get(k)!=v]
        assert not diff,(j,diff[:10])
    return seen,j+1

from pathlib import Path
import subprocess
import tempfile
import unittest
from tools.tests.test_game_projected_packet_draw import native_command
ROOT = Path(__file__).resolve().parents[2]


class ScrollQuadTests(unittest.TestCase):
    def test_guest(self):
        rom=(ROOT/'conker/conker.us.bin').read_bytes()
        self.assertEqual(struct.unpack_from('>I',rom,0x22dca0)[0],ENTRY)
        self.assertEqual(rom[0xfefe4:0xfeff0],bytes(12))
        seen,n=replay(struct.unpack_from('>201I',rom,0xfecc0))
        self.assertEqual(n,280)
        self.assertEqual(seen,set(range(ENTRY,ENTRY+804,4)))

    def test_native(self):
        body=(ROOT/'conker/src/game/generated_FECC0.c').read_text()
        harness=r'''
s32 D_800BE9F0=51,D_80082FA4=2;
u8 D_800BE9C0=1;
void *D_800DBE80;
View150D1810 views[4],*D_800BE628=views;
Mtx matrices[8],*D_800DBEB0=matrices,D_80089470;
Vtx vertices[4],*D_800DBE88[4][2];
Gfx commands[20];
int checks;
s32 func_1501A490(Gfx *p,s16 view,s32 a,s32 b,s32 c,s32 d){
    if(p==commands+4&&view==2)checks++;
    return (s32)(p+1);
}
Gfx *func_1501A680(Gfx *p){return p+2;}
Gfx *func_150950D4(Gfx *p,Texture150D1810 *t,s32 a,s32 b,s32 c,s32 d,s32 e,s32 f,s32 g,s32 h){
    if(t->count==4&&t->width==256&&t->y==3&&e==2&&f==256&&g==256&&h==3)checks++;
    return p+3;
}
void func_151102CC(f32 m[4][4],f32 x,f32 y,f32 z){m[0][0]=z;}
void func_150A7A48(f32 a[4][4],f32 b[4][4],f32 c[4][4]){
    if(b==views[2].matrix)c[0][0]=a[0][0];
    else c[0][0]=0;
}
void guMtxF2L(f32 a[4][4],Mtx *b){if(a[0][0]==-7.5f&&b==matrices+5)checks++;}
int run(void){
    D_800DBE88[2][1]=vertices;
    views[2].norm=0xf123;
    if(func_150D1810(commands,1,2,3,-1.25f,5,-7.5f,0)!=commands+15)return 42;
    if(checks!=3||vertices[0].v.tc[1]!=4955||vertices[3].v.tc[1]!=17499)return 42;
    if(commands[10].words.w1!=(u32)(matrices+5)||commands[12].words.w1!=0xf123)return 42;
    if(commands[13].words.w1!=(u32)vertices||commands[14].words.w0!=0x06000204)return 42;
    return 0;
}
__attribute__((force_align_arg_pointer)) void _start(void){
    __asm__ volatile("int $0x80" : : "a"(1), "b"(run()) : "memory");
}
'''
        with tempfile.TemporaryDirectory() as td:
            exe=Path(td)/'quad'
            def run(code,opt):
                subprocess.run(native_command(opt)+['-x','c','-','-o',exe],
                               input=code+harness,text=True,cwd=ROOT,check=True)
                return subprocess.run([exe],timeout=10).returncode
            for opt in ('-O0','-O2','-O3'):
                self.assertEqual(run(body,opt),0)
            for old,new in [('81.0f','80.0f'),('0x33','0x34'),('texture.y = 3','texture.y = 4'),('bottom + 511','bottom + 512')]:
                self.assertIn(old,body)
                self.assertEqual(run(body.replace(old,new),'-O2'),42)
