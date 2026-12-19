"""Player action selection from 4096 retail guest cases."""
import hashlib
from pathlib import Path
import platform
import random
import struct
import shutil
import subprocess
import sys
import tempfile
import unittest


@unittest.skipUnless(sys.platform.startswith("linux") and platform.machine() in ("x86_64", "i686")
                     and shutil.which("gcc"), "requires Linux x86 GCC and 32-bit execution")
class PlayerActionSelector(unittest.TestCase):
    def test_player_action_selector(self):
        root = Path(__file__).resolve().parents[2]
        text = (root / "conker/src/game/generated_90840.c").read_text()
        start = text.index("extern u32 D_800CC28C;")
        body = text[start:text.index("#undef PLAYER", start)]
        def bits(x):
            return struct.unpack("<I", struct.pack("<f", x))[0]

        # Reproduce the exact input stream used to capture the retail digest.
        stream = bytearray()
        for k in range(4096):
            rng = random.Random(k)
            pick = rng.choice
            values = [
                pick([0, 0x4000, 0x8000, 0xc000, 0xffffffff]), bits(pick([-1, 0, 0, 0, 2])),
                int(k % 9 == 0), int(k % 11 == 0), rng.getrandbits(32), 0xffff8001,
                pick([0, 1]), bits(pick([-2, 0, 0.5, 1, 2])), bits(pick([-1884, -884, -1882, 2])),
                bits(pick([100, 105])), pick([99, 100, 255]), pick([0, 0, 32]), pick([0, 0, 0, 255]),
                k % 15 if k < 1500 else 0, int(k % 13 == 0), pick([0, 0, 1, 2, 17, 18]),
                int(k % 7 == 0), int(k % 3 == 0), pick([0, 0, 65535]), int(k % 5 == 0),
                65500, pick([0, 99, 100, 101]), int(k % 4 != 0), 0xffb0, k % 2,
                pick([0, 0, 0, 45, 43, 48, 52]), pick([0, 1024, 2048]), 0xffffffff,
            ]
            stream.extend(struct.pack("<28I", *values))

        prefix = r"""
#include <ultra64.h>
#include "structs.h"
#define BITS(x) (*(u32 *)&(x))
#define F(t,p,n) (*(t *)((u8 *)(p)+(n)))
static float root32(float x){float y;__asm__("sqrtss %1,%0":"=x"(y):"x"(x));return y;}
#define sqrtf root32
static struct127 actor,other;
static u32 H[120],M[100],out[4096][41],*cursor;
static void emit(u32 v){*cursor++=v;}
static void check(int v){if(!v)__builtin_trap();}
u32 D_800CC28C;
s32 D_800D1580,D_800BE9F0,D_800E9D00;
u8 D_800BE616;
f32 D_800997D0=.8f,D_800997D4=-1884,D_800997D8=.001f,D_800997DC=1.15f,D_800997E0=1.6f,D_800997E4=1.35f;
void func_15074664(void){emit(0x15074664);emit(D_800D1580);}
struct127 *func_1505F0AC(s32 id){emit(0x1505f0ac);emit(id);return &other;}
void func_15060A30(s32 id,struct127 *a){check(a==&actor);emit(0x15060a30);emit(id);}
u8 *func_15083568(u8 *a,s32 id,f32 rate,s32 arg){check(a==(u8*)&actor);emit(0x15083568);emit(id);emit(BITS(rate));emit(arg);return 0;}
void func_150836CC(struct127 *a,s32 id){check(a==&actor);emit(0x150836cc);emit(id);}
void func_1505E650(u8 *a,u16 id,f32 rate,f32 blend,f32 x,f32 y,s32 arg){
 check(a==(u8*)&actor);emit(0x1505e650);emit(id);emit(BITS(rate));emit(BITS(blend));emit(BITS(x));emit(BITS(y));emit(arg);}
u16 func_1505A630(f32 x,f32 z,s32 arg){emit(0x1505a630);emit(BITS(x));emit(BITS(z));emit(arg);return 44000;}
void func_1505A184(u16 h,f32 s,f32 p,f32*x,f32*z,f32*y){
 emit(0x1505a184);emit(h);emit(BITS(s));emit(BITS(p));*x=3;*z=-4;*y=2;}
void func_1505A250(f32 x,f32 z,f32 scale,f32 *a,f32 *b){
 check(a==&actor.unk16C && b==&actor.unk170);emit(0x1505a250);emit(BITS(x));emit(BITS(z));emit(BITS(scale));*a=2;*b=-1;}
"""
        suffix = r"""
extern u32 inputs[][28];
__asm__(".pushsection .rodata\ninputs:\n.incbin \"inputs.bin\"\n.popsection\n");
#define A (&actor)
#define B (&other)
void _start(void){
 unsigned k;
 for(k=0;k<4096;k++){
  u32 *p=inputs[k];cursor=out[k];
  F(u16,A,118)=17;
  F(u8,A,128)=17;
  F(u8,A,129)=17;
  F(u8,A,131)=17;
  F(u16,A,132)=17;
  F(u8,A,137)=17;
  F(u8,A,138)=17;
  F(u32,A,24)=17;
  F(u32,A,32)=17;
  F(u32,A,364)=17;
  F(u32,A,368)=17;
  F(u32,A,460)=17;
  F(u32,H,40)=17;
  F(u32,H,44)=17;
  F(u8,H,48)=17;
  F(u8,H,123)=17;
  F(u8,H,282)=17;
  F(u32,B,740)=17;
  F(u32,B,744)=17;
  D_800CC28C=17;
  D_800D1580=17;
  F(void*,A,796)=H;
  F(u32,A,740)=p[4];F(u32,A,744)=p[5];F(u8,A,173)=p[6];F(u32,A,40)=p[7];
  F(u32,A,20)=p[8];F(u32,A,28)=p[9];F(u8,A,316)=p[10];F(u32,A,604)=p[11];F(u8,A,137)=p[12];
  F(u8,H,123)=p[13];F(u8,H,408)=p[14];F(u8,H,78)=p[15];F(u8,H,117)=p[16];F(u8,H,124)=p[17];
  F(u16,H,8)=p[18];F(u8,H,132)=p[19];F(u16,H,76)=p[20];
  F(u32,B,740)=p[21];F(void*,B,468)=p[22]?M:0;F(u16,M,346)=p[23];
  D_800BE616=p[24];D_800BE9F0=p[25];D_800E9D00=p[26];D_800CC28C=p[27];
  func_150642AC(A,p[0],*(f32*)&p[1],p[2],p[3]);
  check(cursor<=out[k]+20);cursor=out[k]+20;
  emit(F(u16,A,118));
  emit(F(u8,A,128));
  emit(F(u8,A,129));
  emit(F(u8,A,131));
  emit(F(u16,A,132));
  emit(F(u8,A,137));
  emit(F(u8,A,138));
  emit(F(u32,A,24));
  emit(F(u32,A,32));
  emit(F(u32,A,364));
  emit(F(u32,A,368));
  emit(F(u32,A,460));
  emit(F(u32,H,40));
  emit(F(u32,H,44));
  emit(F(u8,H,48));
  emit(F(u8,H,123));
  emit(F(u8,H,282));
  emit(F(u32,B,740));
  emit(F(u32,B,744));
  emit(D_800CC28C);
  emit(D_800D1580);
 }
 __asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(out),"d"(sizeof(out)):"memory");
 __asm__ volatile("int $0x80"::"a"(1),"b"(0));
}
"""
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "inputs.bin").write_bytes(stream)
            exe = str(Path(tmp) / "clip")
            subprocess.run(["gcc", "-Wa,-I" + tmp, "-O2", "-m32", "-mstackrealign", "-msse2",
                            "-mfpmath=sse", "-ffp-contract=off", "-D_LANGUAGE_C",
                            "-D_FINALROM", "-DF3DEX_GBI_2", "-D_MIPS_SZLONG=32",
                            "-nostdinc", "-Iconker/include", "-Iconker/include/2.0L",
                            "-Iconker/include/2.0L/PR", "-Iconker/include/libc",
                            "-nostdlib", "-fno-builtin", "-fno-pie", "-no-pie",
                            "-fno-strict-aliasing", "-fno-stack-protector", "-x", "c", "-", "-o", exe],
                           input=(prefix + body + suffix).encode(), check=True, cwd=root)
            result = subprocess.check_output([exe])
            self.assertEqual(len(result), 671744)
            self.assertEqual(hashlib.sha256(result).hexdigest(),
                             "47c5c30490dbf2952033c8769e7250959e8589c1dad3d98a0a9b37dda289bccd")
