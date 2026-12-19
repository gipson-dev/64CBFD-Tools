"""Linked actor effects from 1024 retail guest cases."""
import hashlib
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import struct
import tempfile
import unittest


@unittest.skipUnless(sys.platform.startswith("linux") and platform.machine() in ("x86_64", "i686")
                     and shutil.which("gcc"), "requires Linux x86 GCC and 32-bit execution")
class LinkedActorEffects(unittest.TestCase):
    def test_linked_actor_effects(self):
        root = Path(__file__).resolve().parents[2]
        text = (root / "conker/src/game_3E890.c").read_text()
        rom_path = root / "conker/conker.us.bin"
        if not rom_path.exists():
            self.skipTest("requires local retail image for effect tables")
        rom = rom_path.read_bytes()
        body = text[text.index("extern f32 D_80096508"):text.index("void func_15011A78")]
        # Compare initialized fields and normalize pointers to guest addresses.
        prefix=r"""
#include <ultra64.h>
#include "functions.h"
#include "variables.h"
#include <string.h>
#define BITS(x) (*(u32 *)&(x))
#define check(x) if(!(x))__builtin_trap()
u32 k,results[1024][112],*cursor;
struct127 actor;
u32 parent[32],child[100],other[4];
struct17 origin;
#define D_800A5480 origin.unk0
s32 D_800A4AA0;
#define emit(x) (*cursor++=(u32)(x))
"""
        for i,v in enumerate(struct.unpack_from('>8f',rom,0x23afc8)):
         prefix+=f'f32 D_{0x80096508+4*i:X} = {v.hex()}f;\n'
        prefix+='struct17 origin={'+','.join(v.hex()+'f' for v in struct.unpack_from('>3f',rom,0x249f40))+'};\n'
        suffix=r"""
struct260 *func_15149130(s16 a,s8 b,s8 c,s8 d,u8 e,u8 f,struct37 *g,u8 h,s32 i){
    emit(0x15149130);emit(a);emit(b);emit(c);emit(d);emit(e);emit(f);emit(g);emit(h);emit(i);
    return k%16?(struct260*)parent:NULL;
}
s32 func_150ADA20(void){emit(0x150ada20);return k*2654435761u;}
void *memcpy(void *dst,const void *src,size_t n){
    emit(0x10022ec0);
    if(n==16){
        const Links3E890 *p=src;
        check(dst==parent+10 && p->actor==&actor);
        emit(0x410028);emit(n);emit(0x300000);emit(p->id);emit(p->effect);emit(p->other);
    }else{
        const Data3E890 *p=src;
        check(n==92 && dst==child+68 && p->parent==(struct260*)parent && p->actor==&actor);
        emit(0x510110);emit(n);emit(0x300000);emit(p->id);
        for(int i=0;i<18;i++)emit(BITS(p->values[i]));
        emit(0x410000);emit(BITS(p->scale));emit(p->state);
    }
    for(int i=0;i<n;i++)((u8*)dst)[i]=((const u8*)src)[i];
    return dst;
}
void *func_1513D2F0(void *a,s32 b,u8 c,u8 d,u8 e,u8 f,u8 g,s32 h,s32 i,s32 j,u8 l,s32 m){
    check(b==(s32)&D_800A4AA0);
    emit(0x1513d2f0);emit(0x800a4aa0);emit(c);emit(d);emit(e);emit(f);emit(g);emit(h);emit(i);emit(j);emit(l);emit(m);
    Setup3E890 *p=a;
    emit(p->type);emit(p->mode);emit(p->flags);emit(p->duration);emit(p->a);emit(p->b);
    for(int n=0;n<4;n++)emit(p->color[n]);
    for(int n=5;n<17;n++)emit(((u32*)a)[n]);
    for(int n=0;n<4;n++)emit(p->params[n]);
    emit(p->next);
    return k&2?child:NULL;
}
struct225 *func_151602C0(Header *a,Header2 *b,s32 c,s32 d,s32 e,s32 f,u8 g,u8 h,s32 i,u8 j,s32 l){
    emit(0x151602c0);emit(c);emit(d);emit(e);emit(f);emit(g);emit(h);emit(i);emit(j);emit(l);
    emit((u8)a->unk0);emit((u8)a->unk1);emit(a->unk2);emit(a->unk4);
    for(int n=0;n<3;n++)emit(((u32*)b)[n]);
    return k&4?(struct225*)other:NULL;
}
void _start(void){
    for(k=0;k<1024;k++){
        cursor=results[k];actor.unique_id=k*19;
        actor.xz_scale=((int)(k%31)-12)*0.25f;actor.y_scale=k%17;
        func_1501175C(&actor,k&255,k+1);
        if(k%16){
            Links3E890 *p=(Links3E890*)(parent+10);
            check(!p->effect || p->effect==(u8*)child);
            check(!p->other || p->other==(struct225*)other);
            emit(p->effect?0x510000:0);emit(p->other?0x610000:0);
        }
        check(cursor<=results[k]+112);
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
            self.assertEqual(len(result), 458752)
            self.assertEqual(hashlib.sha256(result).hexdigest(),
                             "6e4ac0404b25cdbd947b397871c68b107da431648437f1d3a044cb3012c1c623")
