'''Six directional point updates through the actor callback table.'''
import struct
from pathlib import Path
from tools.tests.test_game_area_sampler_recovery import AreaOracle
from tools.tests.test_game_queued_segment_writer import STACK
from tools.tests.game_animation_timeline_oracle import bits, floating

ROOT = Path(__file__).resolve().parents[2]
ENTRY, ACTOR, HANDLES, POINTS = 0x150D1C30,0x22000,0x23000,0x24000
MATRIX, ROTATE, SAMPLE = 0x150A8050,0x150A7960,0x150AC9C0
AXES = ((0,10,0),(0,-10,0),(10,0,0),(-10,0,0),(0,0,10),(0,0,-10))

class Points(AreaOracle):
    def record_call(self,target):
        self.calls.append(target)

    def hook(self,target):
        a,b,c,d=self.r[4:8]
        result=0
        if target==MATRIX:
            self.matrix=a
            assert (b,c,d)==tuple(bits(x) for x in (2.5,-5,7.5))
        elif target==ROTATE:
            assert a==self.matrix
            j=self.indices.pop(0)
            self.j=j
            assert (b,c,d)==tuple(bits(x) for x in AXES[j])
            for addr,x in zip(self.arguments(7)[4:],AXES[j]):
                self.put(addr,bits(x+1),4)
        else:
            assert target==SAMPLE
            j=self.j
            args=self.arguments(15)
            assert self.f[12]==bits(11) and self.f[14]==bits(12) and c==bits(13)
            assert tuple(args[3:8])==(*[bits(x+1) for x in AXES[j]],0,0)
            assert not any(args[12:])
            result=self.hit>>j&1
            for addr,x in zip(args[8:12],(j+2.75,-j-4.5,j*3.25,self.factor)):
                self.put(addr,bits(x),4)
        for reg in (*range(1,16),24,25):
            self.r[reg]=0xBAD00000+reg
        self.f[:20]=[0xDEADBEEF]*20
        self.r[2]=result

def replay(words,rom):
    assert struct.unpack_from('>I',rom,0x22EFA8+46*4)[0]==ENTRY
    seen,records=set(),[]
    for i in range(132):
        memory={a:0xCC for a in range(STACK-512,STACK+128)}
        for a,n in [(ACTOR,128),(HANDLES,384),(POINTS,384),(0x800BE9A4,4)]:
            memory.update(dict.fromkeys(range(a,a+n),0xA5))
        p=0x22EF80+0x800A08F0-0x8008A4C0
        memory.update(enumerate(rom[p:p+72],0x800A08F0))
        vm=Points(words,memory,(ACTOR,),entry=ENTRY,phase=i%2*8,fcsr=(i%2)*4)
        active=i>=64
        mask=i&63 if i<128 else 63
        vm.hit=(i*13+4)&63 if i<128 else 63
        vm.factor=(0.75,-1.5,268435456.0,536870912.0)[max(0,i-128)]
        vm.indices=[j for j in range(6) if mask>>j&1]
        vm.put(ACTOR+17,46,1)
        vm.put(ACTOR+108,0x80+active,1)
        vm.put(0x800BE9A4,bits(0.5),4)
        vm.put(ACTOR+100,bits(8.5),4)
        for j,x in enumerate((11,12,13,2,-4,6,1,-2,3)):
            vm.put(ACTOR+40+4*j,bits(x),4)
        for j in range(6):
            vm.put(ACTOR+76+j*4,HANDLES+64*j if mask>>j&1 else 0,4)
            vm.put(HANDLES+64*j+20,POINTS+64*j,4)
        vm.run()
        seen.update(vm.visits)
        assert vm.calls==([MATRIX]+[ROTATE,SAMPLE]*mask.bit_count() if active else [])
        points=bytes(vm.memory[POINTS+j] for j in range(384))
        for j in range(6):
            expected=bytearray([0xA5]*64)
            if mask>>j&1:
                hit=active and vm.hit>>j&1
                expected[9]=int(not hit)
                if hit:
                    struct.pack_into('>hhh',expected,14,j+2,-j-4,int(j*3.25))
                    expected[47]=(6,255,0,255)[max(0,i-128)]
            assert points[64*j:64*j+64]==expected,(i,j)
        records.append(points)
    return seen,records

import subprocess
import tempfile
import unittest
from tools.tests.test_game_projected_packet_draw import native_command


class DirectionalPointTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rom=(ROOT/'conker/conker.us.bin').read_bytes()
        cls.words=struct.unpack_from('>207I',rom,0xFF0E0)
        cls.seen,cls.records=replay(cls.words,rom)

    def test_guest(self):
        # Both dead words follow a branch and its delay slot. No incoming edge.
        self.assertEqual(set(range(ENTRY,ENTRY+828,4))-self.seen,{ENTRY+4*i for i in (144,152)})
        for i in (144,152):
            self.assertEqual(self.words[i-2]>>16,0x1000)
            for j,w in enumerate(self.words):
                if w>>26 in (1,4,5,6,7,20,21,22,23):
                    self.assertNotEqual(j+1+((w&65535)^32768)-32768,i)
                elif w>>26 in (2,3):
                    self.assertNotEqual(w&0x3ffffff,((ENTRY>>2)+i)&0x3ffffff)

    def test_native(self):
        src=(ROOT/'conker/src/game/generated_FF0E0.c').read_text()
        body=src[src.index('typedef struct {',src.index('/* Actor commands')):src.index('\n}',src.index('void func_150D1C30('))+2]
        header=r'''
typedef unsigned char u8;
typedef short s16;
typedef int s32;
typedef float f32;
typedef struct { f32 x,y,z; } CommandVector;
'''
        # Check only defined float-to-byte conversions on native GCC.
        data=[]
        for record in self.records[:129]:
            for k in range(6):
                p=record[64*k:64*k+64]
                data.extend((p[9],*struct.unpack_from('>hhh',p,14),p[47]))
        harness='static const int expected[]={'+','.join(map(str,data))+r'''};
CommandVector D_800A08F0[]={{0,10,0},{0,-10,0},{10,0,0},{-10,0,0},{0,0,10},{0,0,-10}};
f32 D_800BE9A4=0.5f;
static int bad,matrices,mask,hits,slot,calls;

void func_150A8050(f32 m[4][4],f32 x,f32 y,f32 z){
    matrices++;m[0][0]=123.5f;
    if(x!=2.5f || y!=-5 || z!=7.5f)bad=1;
}
void func_150A7960(f32 m[4][4],f32 x,f32 y,f32 z,f32 *dx,f32 *dy,f32 *dz){
    while(slot<6 && !(mask>>slot&1))slot++;
    if(slot>=6 || m[0][0]!=123.5f || x!=D_800A08F0[slot].x || y!=D_800A08F0[slot].y ||
        z!=D_800A08F0[slot].z)bad=1;
    *dx=x+1;*dy=y+1;*dz=z+1;
}
s32 func_150AC9C0(f32 x,f32 y,f32 z,f32 dx,f32 dy,f32 dz,int a,void *b,
                   f32 *px,f32 *py,f32 *pz,f32 *factor,int *c,int d,f32 e){
    int j=slot++;
    if(j>=6 || x!=11 || y!=12 || z!=13 || a || b || c || d || e ||
       dx!=D_800A08F0[j].x+1 || dy!=D_800A08F0[j].y+1 || dz!=D_800A08F0[j].z+1)bad=1;
    *px=j+2.75f;*py=-j-4.5f;*pz=j*3.25f;*factor=0.75f;
    calls++;
    return hits>>j&1;
}
static int run(void){
    int cursor=0;
    for(int i=0;i<129;i++){
        ProjectionActor actor={0};
        ProjectedPoint p[6];ProjectedHandle h[6];
        ProjectionState *s=&actor.state;
        s->origin=(CommandVector){11,12,13};
        s->angles=(CommandVector){2,-4,6};s->velocity=(CommandVector){1,-2,3};
        s->scale=8.5f;s->flags=128+(i>=64);
        mask=i<128?i&63:63;hits=i<128?(i*13+4)&63:63;
        matrices=slot=calls=0;
        int count=0;
        for(int j=0;j<6;j++){
            for(unsigned n=0;n<sizeof(p[j]);n++)((u8 *)&p[j])[n]=165;
            h[j].point=&p[j];
            if(mask>>j&1){s->handles[j]=&h[j];count++;}
        }
        func_150D1C30(&actor);
        if(bad || matrices!=(i>=64) || calls!=(i>=64?count:0))return 42;
        for(int j=0;j<6;j++){
            if(p[j].hidden!=expected[cursor++] || p[j].x!=expected[cursor++] ||
               p[j].y!=expected[cursor++] || p[j].z!=expected[cursor++] ||
               p[j].intensity!=expected[cursor++])return 42;
        }
    }
    return 0;
}
__attribute__((force_align_arg_pointer)) void _start(void){
    __asm__ volatile("int $0x80" : : "a"(1), "b"(run()) : "memory");
}
'''
        with tempfile.TemporaryDirectory() as td:
            exe=Path(td)/'points'
            def run(code,opt):
                subprocess.run(native_command(opt)+['-x','c','-','-o',exe],
                               input=header+code+harness,text=True,cwd=ROOT,check=True)
                return subprocess.run([exe],timeout=10).returncode
            for opt in ('-O0','-O2','-O3'):
                self.assertEqual(run(body,opt),0)
            for old,new in [('flags & 1','flags & 2'),('i < 6','i < 5'),('angles.x +=','angles.x -='),
                            ('scale * factor','scale + factor'),('point->hidden = 1','point->hidden = 0')]:
                self.assertIn(old,body)
                self.assertEqual(run(body.replace(old,new),'-O2'),42)
