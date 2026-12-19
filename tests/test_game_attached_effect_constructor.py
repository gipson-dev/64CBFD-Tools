"""Attached effect construction from 1024 retail guest cases."""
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
class AttachedEffectConstructor(unittest.TestCase):
    def test_attached_effect_constructor(self):
        root = Path(__file__).resolve().parents[2]
        text = (root / "conker/src/game_981E0.c").read_text()
        start = text.index("extern u8 D_800C3E90;")
        body = text[start:text.index("\n}", text.index("struct127 *func_15073118(", start)) + 2]
        # Preserve the four-byte pointer layout and the retail angle constant.
        prefix = r"""
#include <ultra64.h>
#include "functions.h"
#include "variables.h"
#define BITS(x) (*(u32 *)&(x))
static u32 results[1024][51],*cursor,k,count;
static struct127 actor,*effect;
static Mtx matrices[3];
static f32 *convertedMatrix;
struct127 D_800CC2D0[26];
s32 D_80082FA0;
u8 D_800C3E90;
f32 D_8009A098;
static void check(int condition){if(!condition)__builtin_trap();}
static void emit(u32 v){*cursor++=v;}
u8 *func_1505ED34(void){emit(0x1505ed34);return (u8 *)effect;}
void guMtxL2F(float dst[4][4],Mtx *src){
    check(src==matrices+(k%4-1));emit(0x151efeb8);
    convertedMatrix=&dst[0][0];dst[0][0]=17;
}
void func_150A7960(f32 *m,f32 x,f32 y,f32 z,f32 *px,f32 *py,f32 *pz){
    check(D_800C3E90 ? m==convertedMatrix && *m==17 : m==(f32 *)(matrices+(k%4-1)));
    emit(0x150a7960);emit(BITS(x));emit(BITS(y));emit(BITS(z));
    *px=7;*py=8;*pz=-3;
}
void func_15083568(struct127 *a,s32 type,f32 rate,s32 flags){
    check(a==effect);emit(0x15083568);emit(type);emit(BITS(rate));emit(flags);
}
u8 *func_1515D480(s32 n){
    check(n==1);emit(0x1515d480);count++;
    return count==k/32%5 ? 0 : (u8 *)(0x700000+4*count);
}
u8 *func_1515D440(void){emit(0x1515d440);return (u8 *)0x710000;}
void *func_15158BD0(u8 *a,u8 enabled,s32 extra){
    check(a==(u8 *)effect && enabled==1 && !extra);emit(0x15158bd0);return (void *)0x720000;
}
s32 func_1514EC1C(s32 obj,s32 addr,s16 key){
    check(obj==0x720000 && addr==(s32)effect && key==19);emit(0x1514ec1c);return 0;
}
"""
        suffix = r"""
void _start(void){
    static const s32 types[]={31,66,72};
    static const u16 offsets[]={0,5,20,24,28,32,36,59,60,102,118,122,131,200,220,224,
                                 228,230,236,240,248,293,332,336,632,769,772,776,780,784,788};
    static const u8 widths[]={4,1,4,4,4,4,4,1,4,1,2,2,1,4,4,4,2,2,4,4,4,1,4,4,2,1,4,4,4,4,4};
    unsigned j;
    BITS(D_8009A098)=0x43360b61;
    for(k=0;k<1024;k++){
        cursor=results[k];count=0;
        effect=&D_800CC2D0[k%26];
        for(j=0;j<sizeof(*effect);j++)((u8 *)effect)[j]=0;
        actor.unk1D4=k%7 ? (struct255 *)matrices : 0;
        actor.unk7A=k*131;
        ((u8 *)&actor)[102]=k;
        actor.x_position=-1;actor.y_position=10;actor.z_position=12;
        D_800C3E90=k/4%2;
        D_80082FA0=k%19 ? (s32)(k/8%4) : -1;
        check(func_15073118(&actor,(s32)(k%4)-1,types[k%3],3,-4,9,(k%17)*22.5f,
                            2.25f,-7,0.5f,k)==effect);
        check(cursor<=results[k]+20);
        cursor=results[k]+20;
        for(j=0;j<31;j++){
            u8 *p=(u8 *)effect+offsets[j];
            emit(widths[j]==1 ? *p : widths[j]==2 ? *(u16 *)p : *(u32 *)p);
        }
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
            self.assertEqual(len(result), 208896)
            self.assertEqual(hashlib.sha256(result).hexdigest(),
                             "30b4ec656ebcda6eaa71631b711073fbfb56453d2af8cd7d89cd061fc688cc34")
