"""Animation loading and crossfade from 1024 retail guest cases."""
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
class AnimationClipLoad(unittest.TestCase):
    def test_animation_clip_load(self):
        root = Path(__file__).resolve().parents[2]
        text = (root / "conker/src/game_83300.c").read_text()
        start = text.index("typedef struct AnimEntry {")
        body = text[start:text.index("\n}", text.index("void func_1505E0C4", start)) + 2]
        # A freestanding i386 fixture preserves four-byte guest pointers without libc.
        prefix=r"""
#include <ultra64.h>
#include "functions.h"
#include "variables.h"
struct127 D_800CC2D0[26];
s8 D_8008FD8C=2;
u8 D_800C35EA;
u32 D_8008630C[3]={0,0,0x2345};
u16 D_800993F8[6]={0,0,0,0,0,91};
f32 D_8009953C=37;
static u32 result[1024][279], k, *e, descriptor[3];
static u8 stateBuf[1024] __attribute__((aligned(16)));
static struct126 player;
static struct127 *owner;
static void copyBytes(u8 *to,const u8 *from,int n){while(n-->0)*to++=*from++;}
void bcopy(const void *from,void *to,int n){
    if(from!=stateBuf+64 || to!=stateBuf+528 || n!=464)__builtin_trap();
    e[0]=1;
    copyBytes(to,from,n);
}
u32 *func_1502AF04(u32 base,void *buffer,u32 component,u32 count){
    if(!buffer || count!=2)__builtin_trap();
    e[1]=1;e[2]=base;e[3]=component;
    return descriptor;
}
u32 *func_1502B110(u32 base,u32 count,void *buffer,u32 depth,...){
    __builtin_va_list ap;
    if(base||count!=2||!buffer||depth!=3)__builtin_trap();
    __builtin_va_start(ap,depth);
    e[1]=2;e[2]=__builtin_va_arg(ap,int);e[3]=__builtin_va_arg(ap,int);e[4]=__builtin_va_arg(ap,int);
    __builtin_va_end(ap);
    return descriptor;
}
static void transfer(u32 tag,s32 address,u8 *dst,u32 size){
    u32 j;
    if(dst!=stateBuf+64 || size>464)__builtin_trap();
    e[5]=tag;e[6]=address;e[7]=size;
    for(j=0;j<size;j++)dst[j]=j+k;
    dst[3]=k%3?255:50;dst[5]=k%2;dst[7]=k%5?32:0;dst[11]=9;
}
void func_1000480C(s32 address,void *dst,u32 size){transfer(0x1000480c,address,dst,size);}
s32 func_10004514(s32 address,void *dst,u32 size,s32 mode){
    if(mode!=1)__builtin_trap();
    transfer(0x10004514,address,dst,size);
    return 0;
}
void func_1505DFDC(u8 *p){if(p!=(u8 *)owner)__builtin_trap();e[8]=0x1505dfdc;}
void func_150627D4(struct127 *p){if(p!=owner)__builtin_trap();e[8]=0x150627d4;}
"""
        suffix=r"""
#define AT(t,o) (*(t *)(stateBuf+(o)))
#define BITS(x) (*(u32 *)&(x))
void _start(void){
    u32 i;
    AnimEntry entry={11,2,0x11223344};
    u32 sizes[]={0,1,191,192,193,199,200,209}, ids[]={146,183,184,185,55};
    f32 blends[]={0,0.5f,1,3,17};
    s16 prior[]={0,1,599,600,761};
    for(k=0;k<1024;k++){
        struct127 *a;
        e=result[k];
        D_800C35EA=k/3%2;
        descriptor[0]=0x123400;descriptor[1]=sizes[k/3%8];descriptor[2]=0x4455;
        for(i=0;i<1024;i++)stateBuf[i]=i*13+k;
        AT(u32,0)=0x10203040;AT(u16,4)=0x8000+(k%7?2:5);
        AT(u16,6)=k%3?5:8;
        for(i=8;i<40;i+=4)AT(f32,i)=i+0.5f;
        AT(u32,40)=k%6;AT(u32,44)=__builtin_bswap32(AT(u32,44));
        AT(s16,58)=__builtin_bswap16(AT(u16,58));AT(s16,60)=prior[k/7%5];
        for(i=88;i<92;i++)((u8 *)&player)[i]=0xab;
        owner=k%4?&D_800CC2D0[k%3]:0;
        a=owner?owner:D_800CC2D0;
        for(i=0;i<sizeof(*a);i++)((u8 *)a)[i]=0;
        a->id=ids[k/5%5];a->unk6=9;a->unk84.uh=k%11?5:1;
        a->unk103=k%17==0;a->stunned=k%2;a->pad58=k%3?0x2000:0;
        a->unk31C=&player;a->unk1FC=5;a->unkF4=k%2?0x32b:0x303;
        a->unk24E=6;a->unk138=42;a->animationFrame=3;
        func_1505E0C4(owner,owner?&entry:0,stateBuf,0,k%13==0,5,7,
                      1.25f,blends[k/4%5],7,45,k/2%2);
        e[12]=a->unk84.uh;e[13]=BITS(a->animation_speed);e[14]=a->unk138;
        e[15]=a->unk103;e[16]=BITS(a->animationFrame);e[17]=a->pad1C4;
        e[18]=a->unk24E;e[19]=a->unk1FC;e[20]=a->unkF4;e[21]=a->unk1FD;
        copyBytes((u8 *)&e[22],(u8 *)&player+88,4);
        copyBytes((u8 *)&e[23],stateBuf,1024);
    }
    __asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(result),"d"(sizeof(result)):"memory");
    __asm__ volatile("int $0x80"::"a"(1),"b"(0));
}
"""

        with tempfile.TemporaryDirectory() as tmp:
            exe = str(Path(tmp) / "clip")
            subprocess.run(["gcc", "-O2", "-m32", "-mstackrealign", "-msse2",
                            "-mfpmath=sse", "-ffp-contract=off", "-D_LANGUAGE_C",
                            "-D_FINALROM", "-DF3DEX_GBI_2", "-D_MIPS_SZLONG=32",
                            "-nostdinc", "-Iconker/include", "-Iconker/include/2.0L",
                            "-Iconker/include/2.0L/PR", "-Iconker/include/libc",
                            "-nostdlib", "-fno-builtin", "-fno-pie", "-no-pie",
                            "-fno-strict-aliasing", "-fno-stack-protector", "-x", "c", "-", "-o", exe],
                           input=(prefix + body + suffix).encode(), check=True, cwd=root)
            result = subprocess.check_output([exe])
            self.assertEqual(len(result), 1142784)
            self.assertEqual(hashlib.sha256(result).hexdigest(),
                             "ddf72d64c5fa584e8eedcf256ceafe293315387e3f0c0346eda04aae8d093a18")
