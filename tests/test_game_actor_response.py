"""Actor-specific countdown, projection and state transitions for func_15054F74."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


@unittest.skipUnless(shutil.which("gcc"), "requires GCC")
class ActorResponseTests(unittest.TestCase):
    def test_response_and_countdown(self):
        root = Path(__file__).resolve().parents[2]
        text = (root / "conker/src/game_77AD0.c").read_text()
        start = text.index("void func_15054F74(struct127 *actor)")
        end = text.index("\n}", start) + 2
        program = """#include <stdint.h>
#include <string.h>
#include <assert.h>
typedef float f32;
typedef int32_t s32;
typedef uint32_t u32;
typedef uint16_t u16;
typedef int16_t s16;
typedef uint8_t u8;
typedef struct {
 u8 pad[4],id,p5[15];
 float x_position,y_position,z_position;
 u8 p20[32]; float unk40;
 u8 p44[33],unk65,p66[20]; u16 unk7A;
 u8 p7c[8]; union { u16 uh; } unk84;
 u8 p86[158],unk124,p125[39];
 float xz_scale,y_scale;
 u8 p154[196]; u32 unk218;
 u8 p21c[22],unk232,p233[41]; s32 unk25C;
 u8 p260[132]; s32 unk2E4; u32 gap,unk2EC;
 u8 tail[60];
} struct127;
_Static_assert(sizeof(struct127)==812,"actor stride");
struct127 D_800CC2D0[26];
u8 D_800C3E78=2,D_800BE616;
s32 D_800CC268,D_800BE9E4;
u32 events[20],n;u16 target;
static u32 bits(float x){u32 b;memcpy(&b,&x,4);return b;}
#define PUSH(x) events[n++]=(x)
void func_15052F9C(struct127 *p,float f,int a,int b,int c,int d,int e,int g,int h,int i){
 PUSH(0x15052f9c);PUSH(bits(f));PUSH(a);PUSH(b);PUSH(c);PUSH(d);PUSH(e);PUSH(g);PUSH(h);PUSH(i);
}
void func_1505327C(struct127 *p,float f,float g,int a,int b){
 assert(!p->unk124);PUSH(0x1505327c);PUSH(bits(f));PUSH(bits(g));PUSH(a);PUSH(b);
}
void func_1505A184(u16 a,float b,float c,float*x,float*z,float*y){
 PUSH(0x1505a184);PUSH(a);PUSH(bits(b));PUSH(bits(c));*x=-25.25f;*z=6.75f;*y=9;
}
u16 func_1505A630(float a,float b,int c){
 PUSH(0x1505a630);PUSH(bits(a));PUSH(bits(b));PUSH(c);return target;
}
void func_1508B20C(float a,float b,float c,float d){
 PUSH(0x1508b20c);PUSH(bits(a));PUSH(bits(b));PUSH(bits(c));PUSH(bits(d));
}
int func_10010154(u16 a,void *p,u16 b,s16 c,u16 d){
 PUSH(0x10010154);PUSH(a);PUSH(b);PUSH(c);PUSH(d);return 0;
}
""" + text[start:end] + """
void simulate(struct127 *a,unsigned k,int ticks){
 D_800CC2D0[3].unk65=(k&4)?3:2;
 D_800CC2D0->x_position=20;D_800CC2D0->z_position=-35;
 D_800BE616=(k>>6)&1;D_800CC268=(k>>3)&1;
 D_800BE9E4=ticks;target=k*12347;n=0;
 func_15054F74(a);
}

int main(void) {
    struct127 a = {0};
    a.id = 12;
    a.unk124 = 3;
    a.unk232 = 18;
    simulate(&a, 4, 1);
    assert(!n);
    simulate(&a, 0, 1);
    assert(n == 10 && events[0] == 0x15052f9c && events[1] == bits(50));
    a.unk232 = 0;
    a.unk25C = 1024;
    simulate(&a, 8, 1);
    assert(!a.unk124 && events[0] == 0x1505327c);
    a.id = 75;
    a.unk84.uh = 15;
    a.x_position = 10.75f;
    a.z_position = -11.25f;
    simulate(&a, 0, 1);
    assert(n == 4 && a.unk2EC == 0xfff1fffc && a.unk7A == (u16)-682);
    assert(a.y_scale == 2 && a.xz_scale == 2 && a.unk40 == 90);
    a.id = 27;
    a.unk2E4 = 124;
    simulate(&a, 64, 4);
    assert(n == 5 && events[0] == 0x1508b20c && events[3] == bits(a.z_position));
    assert(a.unk2E4 == 120);
    simulate(&a, 0, 4);
    assert(events[0] == 0x10010154 && events[1] == 0x3a1 && a.unk2E4 == 116);
    simulate(&a, 0, 4);
    assert(!n && a.unk2E4 == 112);
    a.id = 126;
    a.unk218 = 1;
    a.unk2E4 = 4;
    simulate(&a, 0, 4);
    assert(!a.unk218 && a.unk232 == 6 && a.unk2E4 == 4);
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / "response"
            subprocess.run(["gcc", "-std=c11", "-O2", "-ffp-contract=off",
                            "-x", "c", "-", "-o", str(exe)],
                           input=program, text=True, check=True)
            subprocess.run([str(exe)], check=True)
