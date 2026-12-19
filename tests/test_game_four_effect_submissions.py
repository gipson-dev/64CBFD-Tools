"""Four effect submissions from 256 retail guest cases."""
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
class FourEffectSubmissions(unittest.TestCase):
    def test_four_effect_submissions(self):
        root = Path(__file__).resolve().parents[2]
        text = (root / "conker/src/game_3E890.c").read_text()
        rom_path = root / "conker/conker.us.bin"
        if not rom_path.exists():
            self.skipTest("requires local retail image for effect tables")
        rom = rom_path.read_bytes()
        body = text[text.index("extern f32 D_800964C0"):text.index("extern f32 D_80096508")]
        # Compare initialized fields for all allocation masks and check native tail bounds.
        prefix=r"""
#include <ultra64.h>
#include "functions.h"
#include "variables.h"
#include <string.h>
#define check(x) if(!(x))__builtin_trap()
u32 k,results[256][240],*cursor,objects[4][104],index3E890,pending;
#define emit(x) (*cursor++=(u32)(x))
"""
        for i,v in enumerate(struct.unpack_from('>18f',rom,0x23af80)):
         prefix+=f'f32 D_{0x800964c0+4*i:X} = {v.hex()}f;\n'
        suffix=r"""
u8 *func_151407D0(void *source,s32 size,u8 *descriptor,u8 kind,u8 mode,
                 u8 first,u8 variant,s8 selector,u8 channel,s32 context){
    u8 *bytes=source;
    check(!pending && index3E890<4 && size==124 && descriptor+88==bytes);
    check(__builtin_offsetof(EffectGroup3E890,spAC)==116 && sizeof(EffectGroup3E890)==240);
    emit(0x151407d0);emit(size);emit(kind);emit(mode);emit(first);emit(variant);
    emit(selector);emit(channel);emit(context);
    for(int i=0;i<9;i++)emit(((u32*)source)[i]);
    emit(((u32*)source)[18]);
    for(int i=84;i<89;i++)emit(bytes[i]);
    emit(descriptor[0]);emit(*(u16*)(descriptor+2));emit(*(u16*)(descriptor+4));
    emit(*(u32*)(descriptor+8));emit(*(u32*)(descriptor+12));
    for(int i=16;i<20;i++)emit(descriptor[i]);
    for(int i=20;i<68;i+=4)emit(*(u32*)(descriptor+i));
    for(int i=68;i<72;i++)emit(descriptor[i]);
    descriptor[1]=3;
    *(u32*)(descriptor+64)|=0x40400000;
    pending=(k>>index3E890)&1;
    u8 *result=(u8*)objects[index3E890++];
    if(!pending)return NULL;
    for(int i=0;i<size;i++){
        if(i>=92)check(bytes[i]==0);
        result[0x110+i]=bytes[i];
    }
    return result;
}
void *memcpy(void *dst,const void *src,size_t n){
    check(pending && dst==(u8*)objects[index3E890-1]+0x170 && n==28);
    pending=0;
    emit(0x10022ec0);
    for(int i=0;i<7;i++)emit(((const u32*)src)[i]);
    for(int i=0;i<n;i++)((u8*)dst)[i]=((const u8*)src)[i];
    return dst;
}
void _start(void){
    for(k=0;k<256;k++){
        cursor=results[k];index3E890=0;pending=0;
        func_150113E0();
        check(index3E890==4 && !pending && cursor<=results[k]+240);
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
            self.assertEqual(len(result), 245760)
            self.assertEqual(hashlib.sha256(result).hexdigest(),
                             "f3b7e14870dcac7c135eab29145c094410482c20f573c3d81a04b3b2c2ebd76d")
