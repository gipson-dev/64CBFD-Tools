"""Animation effect dispatch from 1024 retail guest cases."""
import hashlib
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import unittest


@unittest.skipUnless(sys.platform.startswith("linux") and platform.machine() in ("x86_64", "i686")
                     and shutil.which("gcc"), "requires Linux x86 GCC and 32-bit execution")
class AnimationEffectDispatch(unittest.TestCase):
    def test_animation_effect_dispatch(self):
        root = Path(__file__).resolve().parents[2]
        text = (root / "conker/src/game_981E0.c").read_text()
        start = text.index("extern f32 D_8009A09C")
        body = text[start:text.index("\n}", text.index("void func_1507342C(", start)) + 2]
        # Use the retail floating-point constants and four-byte actor pointer layout.
        prefix = r"""
#include <ultra64.h>
#include "functions.h"
#include "variables.h"
#define BITS(x) (*(u32 *)&(x))
static u32 results[1024][35],*cursor,k,calls;
static struct127 child;
static struct108 view;
struct127 D_800CC2D0[26],*D_800D154C;
s32 D_800D1580;
f32 D_8009A09C = 0x1.5666660000000p+5f;
f32 D_8009A0A0 = 0x1.8f33340000000p+5f;
f32 D_8009A0A4 = 0x1.7333340000000p+1f;
f32 D_8009A0A8 = 0x1.ca5dc00000000p+5f;
f32 D_8009A0AC = 0x1.6c16c20000000p+7f;
f32 D_8009A0B0 = 0x1.47ae140000000p-7f;
f32 D_8009A0B4 = 0x1.d333340000000p+5f;
f32 D_8009A0B8 = 0x1.5666660000000p+5f;
f32 D_8009A0BC = 0x1.7333340000000p+1f;
f32 D_8009A0C0 = 0x1.b4cccc0000000p+4f;
f32 D_8009A0C4 = 0x1.7666660000000p+4f;
f32 D_8009A0C8 = 0x1.69999a0000000p+5f;
f32 D_8009A0CC = 0x1.d333340000000p+5f;
f32 D_8009A0D0 = 0x1.5666660000000p+5f;
f32 D_8009A0D4 = 0x1.7333340000000p+1f;
static void emit(u32 v){*cursor++=v;}
static f32 root(f32 x){f32 y;__asm__("sqrtss %1,%0":"=x"(y):"x"(x));return y;}
#define sqrtf root
s32 func_15037698(s32 slot,s32 source,s32 basis,f32 x,f32 y,f32 z,f32 *output,f32 limit,s32 bypass,s32 mode){
    int j;
    emit(0x15037698);emit(slot);emit(source);emit(basis);emit(BITS(x));emit(BITS(y));emit(BITS(z));
    emit(BITS(limit));emit(bypass);emit(mode);
    for(j=0;j<8;j++)output[j]=1+j;
    return k%3!=0;
}
s32 func_150ADA20(void){
    static const u32 draws[]={199,200,0,999,0xffffffff,1000,1001};
    emit(0x150ada20);
    return draws[k/5%7]+17*calls++;
}
struct127 *func_15073118(struct127 *a,s32 bone,s32 type,f32 x,f32 y,f32 z,
                         f32 angle,f32 speed,f32 rise,f32 gravity,s32 timer){
    if(a!=D_800D154C)__builtin_trap();
    emit(0x15073118);emit(bone);emit(type);emit(BITS(x));emit(BITS(y));emit(BITS(z));
    emit(BITS(angle));emit(BITS(speed));emit(BITS(rise));emit(BITS(gravity));emit(timer);
    return &child;
}
f32 func_150484A0(f32 dx,f32 dz){
    static const f32 headings[]={0,1,4,6};
    emit(0x150484a0);emit(BITS(dx));emit(BITS(dz));return headings[k/5%4];
}
"""
        suffix = r"""
void _start(void){
    for(k=0;k<1024;k++){
        calls=0;cursor=results[k];
        D_800D154C=&D_800CC2D0[k%26];D_800D1580=k%5;
        D_800D154C->camera=&view;D_800D154C->unk2E4=k%41;
        view.unk2F8=13;view.unk2FC=(s32)(k%64)-32;view.unk300=14;
        child.x_position=10;child.y_position=2;child.z_position=10;child.xz_velocity=15;
        child.unkF8=0x100e;child.unk2E4=33;child.unkB8=0;child.gravity=1;
        child.y_velocity=0;child.unk76=child.unk7A=0;
        func_1507342C();
        if(cursor>results[k]+28)__builtin_trap();
        cursor=results[k]+28;
        emit(child.unkF8);emit(child.unk2E4);emit(BITS(child.unkB8));emit(BITS(child.gravity));
        emit(BITS(child.y_velocity));emit(child.unk76);emit(child.unk7A);
    }
    __asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(results),"d"(sizeof(results)):"memory");
    __asm__ volatile("int $0x80"::"a"(1),"b"(0));
}
"""
        with tempfile.TemporaryDirectory() as tmp:
            exe = str(Path(tmp) / "effect")
            subprocess.run(["gcc", "-O2", "-m32", "-mstackrealign", "-msse2",
                            "-mfpmath=sse", "-ffp-contract=off", "-D_LANGUAGE_C",
                            "-D_FINALROM", "-DF3DEX_GBI_2", "-D_MIPS_SZLONG=32",
                            "-nostdinc", "-Iconker/include", "-Iconker/include/2.0L",
                            "-Iconker/include/2.0L/PR", "-Iconker/include/libc",
                            "-nostdlib", "-fno-builtin", "-fno-pie", "-no-pie",
                            "-fno-strict-aliasing", "-fno-stack-protector", "-x", "c", "-", "-o", exe],
                           input=(prefix + body + suffix).encode(), check=True, cwd=root)
            result = subprocess.check_output([exe])
            self.assertEqual(len(result), 143360)
            self.assertEqual(hashlib.sha256(result).hexdigest(),
                             "68a690916235896c139d50c1d1df3b25d2706704e4624ffcb7037cbb910d8636")
