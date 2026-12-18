"""Elevated burst alternate path, height query and ordered effect arguments."""
import struct
from pathlib import Path
from tools.tests.test_game_area_sampler_recovery import AreaOracle
from tools.tests.test_game_queued_segment_writer import STACK

ROOT = Path(__file__).resolve().parents[2]
ENTRY, ACTOR = 0x151C9740,0x22000
SOUND, INIT, QUERY, DRAW, RNG = 0x10010F88,0x1504715C,0x15046C80,0x150ADA68,0x150ADA20
SURFACE, WIDE, SMALL, FLASH, SMOKE = 0x150E7FEC,0x151D5404,0x151D5334,0x151D5514,0x151D3FF4
RING, PARTICLE, STATE, END = 0x150E83AC,0x151541B8,0x15136C3C,0x151C9AC0

def bits(x):
    return int.from_bytes(struct.pack('>f',x),'big')

class Burst(AreaOracle):
    def execute(self, word):
        if word >> 26 == 0 and word & 63 == 27:
            self.hi = self.r[word >> 21 & 31] % self.r[word >> 16 & 31]
        elif word >> 26 == 0 and word & 63 == 16:
            self.r[word >> 11 & 31] = self.hi
        else:
            super().execute(word)

    def record_call(self, target):
        self.calls.append(target)

    def hook(self, target):
        i = self.index
        a,b,c,d = self.r[4:8]
        result = sample = 0
        def point(addr):
            return [self.get(addr+4*k,4) for k in range(3)]
        self.trace.append(target)
        if target == INIT:
            assert b==ACTOR
            self.height=a
        elif target == QUERY:
            assert d==self.height and point(a)==[bits(13.75),bits(129.25),bits(-8.5)]
            self.trace.extend(point(a)+[b,c])
            self.put(d,bits(-42.5),4)
            self.put(d+28,0x80 | ((i>>1)&1),1)
            self.put(a,bits(17),4)
            self.put(a+8,bits(-6),4)
            result=i&1
        elif target in (RNG,DRAW):
            self.roll+=1
            result=(0xFFFFFFFF-i*1307-self.roll*317)&0xFFFFFFFF
            sample=((i+self.roll)%8)*0.125
        else:
            n={SOUND:10,SURFACE:12,WIDE:8,SMALL:7,FLASH:3,SMOKE:3,RING:4,PARTICLE:7,STATE:8,END:3}[target]
            args=list(self.arguments(n))
            if target==SURFACE:
                assert c==self.height+4
                args=[self.f[12],b,*point(d),*args[4:]]
            elif target not in (SOUND,STATE,END):
                args=point(a)+args[1:]
            self.trace.extend(args)
        for reg in (*range(1,16),24,25):
            self.r[reg]=0xBAD00000+reg
        self.f[:20]=[0xDEADBEEF]*20
        self.r[2],self.f[0]=result,bits(sample)

def replay(words):
    seen,records=set(),[]
    for i in range(128):
        memory=dict.fromkeys(range(STACK-512,STACK+128),0xA5)
        memory.update(enumerate(struct.pack('>fff',13.75,-5.75,-8.5),ACTOR+20))
        gate=(i>>2)&3
        memory.update(enumerate(struct.pack('>f',(0.0,-0.0,-3.5,1.25)[gate]),ACTOR+0x2D8))
        args=(0 if i&64 else ACTOR,0xABCD0000|(255 if i<16 else i*17&255),1 if i<16 else 0x92345678+i,0)
        vm=Burst(words,memory,args,entry=ENTRY,phase=i%2*8)
        vm.trace,vm.roll,vm.index=[],0,i
        vm.run()
        seen.update(vm.visits)
        calls=([INIT,QUERY]+[DRAW,RNG,RNG,SURFACE]*(i%4==3)) if gate<2 else []
        calls+=[WIDE,SMALL,FLASH,SMOKE,RNG,RING,DRAW,RNG,PARTICLE]+[STATE]*(gate<2)+[SOUND]+[END]*(gate>=2)
        assert vm.calls==([] if i&64 else calls)
        records.append(vm.trace)
    return seen,records


import unittest
import tempfile
import subprocess
from tools.tests.test_game_projected_packet_draw import native_command


class ElevatedBurstTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rom=(ROOT/'conker/conker.us.bin').read_bytes()
        for off in (0x9D6BC,0xAAD00):
            assert struct.unpack_from('>II',rom,off)==(0x0D4725D0,0x24060001)
        cls.seen,cls.records=replay(struct.unpack_from('>224I',rom,0x1F6BF0))

    def test_guest(self):
        # The unsigned-to-float correction cannot run for 200 + draw % 56.
        self.assertEqual(self.seen,{ENTRY+4*k for k in range(224) if k not in (167,168,169,170)})

    def test_native(self):
        src=(ROOT/'conker/src/game/generated_1F4650.c').read_text()
        body='#include <ultra64.h>\nvoid func_1504715C(void *, u8 *);\n'+src[src.index('typedef struct {\n    f32 height;'):src.index('\n}',src.index('void func_151C9740('))+2]
        expected=[v for row in self.records for v in [*row,0xABCDEF00]]
        harness='\nstatic u32 expected[]={'+','.join(map(hex,expected))+'};\n'
        harness+=r"""

static u8 actor[0x32C] __attribute__((aligned(8)));
static BurstHeight *height;
static u32 i,roll,cursor,bad;
static void emit(u32 x){
    if(cursor>=sizeof(expected)/4 || x!=expected[cursor])bad=1;
    cursor++;
}
static void fp(f32 x){union{f32 f;u32 u;}v;v.f=x;emit(v.u);}
static void point(f32 *p){fp(p[0]);fp(p[1]);fp(p[2]);}
static void owner(void *p){emit(p==actor?0x22000:0);}
u16 func_10010F88(s32 a,u16 b,s16 c,u8 d,s32 e,s16 x,s16 y,s16 z,s16 j,s16 k){
    emit(0x10010F88);emit(a);emit(b);emit(c);emit(d);emit(e);emit(x);emit(y);emit(z);emit(j);emit(k);return 0;
}
void func_1504715C(void *a,u8 *b){
    emit(0x1504715C);height=a;if(b!=actor)bad=1;
}
s32 func_15046C80(f32 *p,u16 b,f32 c,BurstHeight *d){
    emit(0x15046C80);point(p);emit(b);fp(c);if(d!=height)bad=1;
    d->height=-42.5f;d->flags=0x80|((i>>1)&1);p[0]=17;p[2]=-6;return i&1;
}
f32 func_150ADA68(void){emit(0x150ADA68);return ((i+ ++roll)%8)*0.125f;}
u32 func_150ADA20(void){emit(0x150ADA20);return 0xFFFFFFFFu-i*1307- ++roll*317;}
void func_150E7FEC(f32 a,u8 b,s16 *c,f32 *d,u32 e,s32 f,s32 g,s32 h,s32 j,s32 k,u8 l,s32 m){
    emit(0x150E7FEC);fp(a);emit(b);if(c!=height->vertices)bad=1;point(d);
    emit(e);emit(f);emit(g);emit(h);emit(j);emit(k);emit(l);emit(m);
}
void func_151D5404(f32 *p,f32 b,f32 c,f32 d,s32 e,s32 f,u8 g,s32 h){
    emit(0x151D5404);point(p);fp(b);fp(c);fp(d);emit(e);emit(f);emit(g);emit(h);
}
void func_151D5334(f32 *p,f32 b,f32 c,f32 d,s32 e,u8 f,s32 g){
    emit(0x151D5334);point(p);fp(b);fp(c);fp(d);emit(e);emit(f);emit(g);
}
void func_151D5514(f32 *p,u8 b,s32 c){emit(0x151D5514);point(p);emit(b);emit(c);}
void func_151D3FF4(f32 *p,u8 b,s32 c){emit(0x151D3FF4);point(p);emit(b);emit(c);}
void func_150E83AC(f32 *p,s16 b,u8 c,s32 d){emit(0x150E83AC);point(p);emit(b);emit(c);emit(d);}
u8 *func_151541B8(f32 *p,f32 b,f32 c,f32 d,f32 e,u8 f,s32 g){
    emit(0x151541B8);point(p);fp(b);fp(c);fp(d);fp(e);emit(f);emit(g);return NULL;
}
s32 func_15136C3C(u8 *a,u8 b,u8 c,u8 d,u8 e,u8 f,u8 g,s32 h){
    emit(0x15136C3C);owner(a);emit(b);emit(c);emit(d);emit(e);emit(f);emit(g);emit(h);return 0;
}
void func_151C9AC0(u8 *p,u8 b,s32 c){
    emit(0x151C9AC0);owner(p);emit(b);emit(c);
}
static int run(void){
    static const f32 offsets[]={0.0f,-0.0f,-3.5f,1.25f};
    for(i=0;i<128;i++){
        *(f32 *)(actor+20)=13.75f;*(f32 *)(actor+24)=-5.75f;*(f32 *)(actor+28)=-8.5f;
        *(f32 *)(actor+0x2D8)=offsets[(i>>2)&3];roll=0;
        func_151C9740(i&64?0:(u32)actor,i<16?255:i*17,i<16?1:0x92345678+i);
        emit(0xABCDEF00);
        if(bad)return 42;
    }
    return cursor==sizeof(expected)/4?0:42;
}
__attribute__((force_align_arg_pointer)) void _start(void){
    __asm__ volatile("int $0x80" : : "a"(1), "b"(run()) : "memory");
}
"""
        with tempfile.TemporaryDirectory() as td:
            exe=Path(td)/'burst'
            def run(code,opt):
                subprocess.run(native_command(opt)+['-fno-strict-aliasing','-x','c','-','-o',exe],
                               input=code+harness,text=True,cwd=ROOT,check=True)
                return subprocess.run([exe],timeout=10).returncode
            for opt in ('-O0','-O2','-O3'):
                self.assertEqual(run(body,opt),0)
            for old,new in [('0x60D','0x60E'),('flags & 1','flags & 2'),('302 +','301 +'),
                            ('hit ? contact','!hit ? contact'),('135.0f','134.0f'),
                            ('2.4641099f','2.464f'),('!= 0.0f','> 0.0f'),('shade = func_150ADA20();','shade = 0;')]:
                self.assertIn(old,body)
                self.assertEqual(run(body.replace(old,new),'-O2'),42)
