"""Two sprite rows from 1024 retail guest cases."""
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
class TwoSpriteRows(unittest.TestCase):
    def test_two_sprite_rows(self):
        root = Path(__file__).resolve().parents[2]
        text = (root / "conker/src/game/generated_1F4650.c").read_text()
        rom_path = root / "conker/conker.us.bin"
        if not rom_path.exists():
            self.skipTest("requires local retail image for effect tables")
        rom = rom_path.read_bytes()
        body = text[text.index("extern s32 D_80082FA0;", text.index("func_151CCE94.s")):text.index("void func_151CD224(")]
        # Compare initialized fields for all allocation masks in both rows.
        prefix=r"""
#include <ultra64.h>
#include <string.h>
void *func_1515548C(u8 *, s32, s32 *, s32, s32, u8, s32);
#define check(x) if(!(x))__builtin_trap()
u32 k,results[1024][400],*cursor,objects[8][50],idx,pending;
u8 actor[600];
s32 D_80082FA0;
#define emit(x) (*cursor++=(u32)(x))
"""
        for addr in (0x800aad8c,0x800aadb4):
         prefix+='f32 D_%08X[2]={'%addr+','.join(x.hex()+'f' for x in struct.unpack_from('>2f',rom,addr-0x80000000+0x1a4ac0))+'};\n'
        suffix=r"""
RowResources151CCF08 D_8008FC28={{0xB5,0xB6,0xB7,0xB8}};
void *func_1515548C(u8 *p,s32 b,s32 *c,s32 d,s32 e,u8 f,s32 g){
    check(!pending && idx<8 && sizeof(RowState151CCF08)==88 && sizeof(RowSprite151CCF08)==88);
    emit(0x1515548c);emit(b);emit(c);emit(d);emit(e);emit(f);emit(g);
    for(int i=0;i<16;i+=4)emit(*(u32*)(p+i));
    emit(p[16]);
    for(int i=18;i<26;i+=2)emit(*(u16*)(p+i));
    for(int i=26;i<36;i++)emit(p[i]);
    for(int i=36;i<64;i+=4)emit(*(u32*)(p+i));
    emit(p[64]);emit(p[65]);emit(p[68]);
    for(int i=72;i<88;i+=4)emit(*(u32*)(p+i));
    pending=(k>>idx)&1;
    u32 *result=objects[idx++];
    return pending?result:NULL;
}
void *memcpy(void *dst,const void *src,size_t n){
    const u8 *p=src;
    check(pending && dst==(u8*)objects[idx-1]+112 && n==88 && *(u8**)src==actor);
    pending=0;
    emit(0x10022ec0);emit(0x300000);
    emit(*(u32*)(p+4));emit(*(u32*)(p+8));emit(p[12]);emit(p[13]);
    emit(*(u32*)(p+24));emit(*(u32*)(p+28));emit(*(u32*)(p+32));emit(p[84]);
    for(int i=0;i<n;i++)((u8*)dst)[i]=p[i];
    return dst;
}
void _start(void){
    s8 kinds[4]={-1,0,127,-128};
    for(k=0;k<1024;k++){
        cursor=results[k];idx=0;pending=0;actor[573]=k;
        D_80082FA0=(k>>2)%3;
        func_151CCF08(actor,(k>>8)&1,kinds[k>>8],k*19);
        check(idx==8 && !pending && cursor<=results[k]+400);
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
            self.assertEqual(len(result), 1638400)
            self.assertEqual(hashlib.sha256(result).hexdigest(),
                             "3e3d598c1a4557243ab39a1c8937d3e06902eceb3b3d4ce230dbecbe1647d015")
