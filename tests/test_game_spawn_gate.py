import struct,itertools
from tools.tests.test_game_area_sampler_recovery import AreaOracle
from tools.tests.game_animation_timeline_oracle import bits
from tools.tests.test_game_queued_segment_writer import STACK

ENTRY=0x150825c0
VIEW,SPAWN=0x150a6360,0x15082a44

class SpawnGate(AreaOracle):
    def execute(self,w):
        if w>>26==32:
            addr=(self.r[w>>21&31]+((w&65535)^32768)-32768)&0xffffffff
            self.r[w>>16&31]=((self.get(addr,1)^128)-128)&0xffffffff
        elif w>>26==0 and w&63==4:
            self.r[w>>11&31]=(self.r[w>>16&31]<<(self.r[w>>21&31]&31))&0xffffffff
        else:super().execute(w)
    def record_call(self,target):
        self.calls.append(target)
        self.observed.append((target,*self.arguments(8 if target==VIEW else 5)))
    def hook(self,target):
        assert target in (VIEW,SPAWN)
        self.r[2]=self.responses.pop(0) if target==VIEW else 0x1234
        self.f[:20]=[bits(-777.)]*20

def replay(words,pool):
    def cases():
        for idx,flags,n,hit in itertools.product([4,5],range(16),[-1,0,2],[-1,0,2]):
            yield idx,flags,n,hit,0,0,0,0,0,1,0
        for mask,radius in [(2,650),(4,1300),(6,2750)]:
            for delta,axis,ch,count in itertools.product([-1,0,1],[0,1],[0,1,255],[-1,0,1,3]):
                yield 6,mask|8,1,-1,0,0,0,radius+delta,axis,count,ch
        for reason,timer,tick in itertools.product(range(4),[0,1,2,3,65535],[0,2,255]):
            yield 5,0,0,-1,reason,timer,tick,0,0,1,0
    seen=set()
    for j,(idx,flags,n,hit,reason,timer,tick,dist,axis,count,ch) in enumerate(cases()):
        mem={i:0xcd for i in range(STACK-512,STACK+128)}
        mem.update(enumerate(pool,0x8009cc30))
        def write(a,fmt,*args):mem.update(enumerate(struct.pack('>'+fmt,*args),a))
        rec=0x20000+48*idx
        for ptr,value in ((0x800d20fc,0x20000),(0x800d210c,0x21000),(0x800d2110,0x22000),(0x800be628,0x23000)):
            write(ptr,'I',value)
        write(0x21000+idx,'B',reason==1)
        write(rec+1,'BB',flags,reason==2)
        write(rec+6,'hhh',32767 if reason==3 else -300,32760,45)
        write(0x22000+2*idx,'H',timer)
        write(0x800be9a0,'B',tick)
        write(0x8008fd8c,'b',count)
        write(0x800d2340,'H',1)
        write(0x80082fa0,'i',n)
        for k in range(count):
            addr=0x800cc2d0+k*812
            write(addr,'I',k!=0 or count==1)
            write(addr+0x127,'B',ch if k==count-1 else 255)
            write(addr+20,'fff',-300+(0 if axis else dist),0,45+(dist if axis else 0))
        vm=SpawnGate(words,mem,(idx,0x12300 if j%2 else 0,0,0),entry=ENTRY,phase=j%2*8)
        vm.responses=[int(k==hit) for k in range(n+1)]
        vm.observed=[]
        vm.run()
        seen.update(vm.visits)
        assert vm.get(0x22000+2*idx,2)==(timer if reason else max(0,timer-tick))
        allow=not (reason or timer)
        if idx>=5 and flags&6:
            allow=allow and count>0 and ch==0 and dist<={2:650,4:1300,6:2750}[flags&6]
        calls=[]
        if allow and flags&8:
            calls=[(VIEW,0x23000+k*384,0x800d9c10+k*64,*map(bits,[-300,32910,45,150,150,20000])) for k in range(n+1)]
            allow=not 0<=hit<=n
        if allow:calls.append((SPAWN,rec,idx,0,0,0))
        assert vm.observed==calls,(j,vm.observed,calls)
        assert vm.r[2]==(0x1234 if allow else 0),j
    return seen,j+1


import subprocess,tempfile,unittest
from pathlib import Path
from tools.tests.test_game_projected_packet_draw import native_command
ROOT = Path(__file__).resolve().parents[2]


class SpawnGateTests(unittest.TestCase):
    def test_retail(self):
        rom=(ROOT/'conker/conker.us.bin').read_bytes()
        for site in (0xafe5c,0xecd70,0xecee4):
            self.assertEqual(struct.unpack_from('>I',rom,site)[0],0x0d420970)
        seen,n=replay(struct.unpack_from('>231I',rom,0xafa70),rom[0x2416f0:0x241700])
        self.assertEqual(n,564)
        self.assertEqual({i for i in range(231) if ENTRY+4*i not in seen},{31})

    def test_native(self):
        src=(ROOT/'conker/src/game/generated_AEB40.c').read_text()
        body=src[src.rindex('typedef struct {',0,src.index('} IndexRecord15083E0C;')):src.index('\n}',src.index('s32 func_150825C0('))+2]
        header=r'''
typedef int s32; typedef float f32; typedef unsigned char u8; typedef signed char s8;
typedef unsigned short u16; typedef short s16;
u8 D_800CC2D0[812*2] __attribute__((aligned(4)));
'''
        harness=r'''
static IndexRecord15083E0C records[6];
IndexRecord15083E0C *D_800D20FC=records;
static u8 disabled[6], cameras[768];
static u16 delay[6];
u8 *D_800D210C=disabled, *D_800BE628=cameras;
u16 *D_800D2110=delay;
u8 D_800BE9A0=2, D_800D2138[524] __attribute__((aligned(4)));
s8 D_8008FD8C=2;
s32 D_80082FA0=1;
f32 D_800D9C10[2][4][4];
static int calls, bad, visible;
s32 func_150A6360(u8 *camera,f32 matrix[4][4],f32 x,f32 y,f32 z,f32 a,f32 b,f32 c){
    int k=calls++%2;
    if(camera!=cameras+k*384 || matrix!=D_800D9C10[k] || x!=-30 || y!=32910 || z!=15 ||
       a!=150 || b!=150 || c!=20000)bad=1;
    return visible && !k;
}
s32 func_15082A44(IndexRecord15083E0C *p,int i,int a,int b,int c){
    if(p!=records+i || i!=5 || a || b || c)bad=1;
    return 13;
}
static int run(void){
    u8 *actor=D_800CC2D0+812;
    records[5].x=-30; records[5].y=32760; records[5].z=15;
    records[5].flags=10;
    delay[5]=1;
    if(func_150825C0(5,0) || delay[5])return 42;
    if(func_150825C0(5,0) || calls)return 42;
    *(s32 *)actor=1;
    *(f32 *)(actor+20)=620; *(f32 *)(actor+28)=15;
    *(u16 *)(D_800D2138+520)=1;
    visible=1;
    if(func_150825C0(5,disabled) || calls!=2)return 42;
    visible=0;
    if(func_150825C0(5,0)!=13 || calls!=4 || bad)return 42;
    *(f32 *)(actor+20)=621;
    if(func_150825C0(5,0) || calls!=4)return 42;
    return 0;
}
void _start(void){
    __asm__ volatile("int $0x80" : : "a"(1), "b"(run()) : "memory");
}
'''
        with tempfile.TemporaryDirectory() as td:
            exe=Path(td)/'gate'
            def run(code,opt):
                subprocess.run(native_command(opt)+['-Wno-unused-parameter','-x','c','-','-o',exe],
                               input=header+code+harness,text=True,cwd=ROOT,check=True)
                return subprocess.run([exe],timeout=10).returncode
            for opt in ('-O0','-O2','-O3'):
                self.assertEqual(run(body,opt),0)
            for old,new in [('422500.0f','422499.0f'),('<= distance','< distance'),('y + 150','y + 149'),('i <= D_80082FA0','i < D_80082FA0')]:
                self.assertIn(old,body)
                self.assertEqual(run(body.replace(old,new),'-O2'),42)
