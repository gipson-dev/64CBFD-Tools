"""Actor movement and slope projection from 1024 retail guest cases."""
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
class ActorMotionPlane(unittest.TestCase):
    def test_actor_motion_plane(self):
        root = Path(__file__).resolve().parents[2]
        text = (root / "conker/src/game_83300.c").read_text()
        start = text.index("typedef struct { f32 a[3], b[3], c[3]; } PlanePoints;")
        body = text[start:text.index("\n}", text.index("void func_15059C84", start)) + 2]
        # A freestanding i386 fixture preserves four-byte guest pointers without libc.
        prefix=r"""
#include <ultra64.h>
#include "functions.h"
#include "variables.h"
s32 D_800D1548;
f32 D_800D1550[1],D_800CC210,D_800CC214,D_800CC218;
static u32 out[1024][21], k;
static struct127 actor;
static struct126 attachment;
#define BITS(x) (*(u32 *)&(x))
#define FIELD(t,p,n) (*(t *)((u8 *)(p)+(n)))
static float root32(float x) {
    float y;
    __asm__("sqrtss %1,%0":"=x"(y):"x"(x));
    return y;
}
#define sqrtf root32
void func_1505A184(u16 yaw,f32 speed,f32 pitch,f32 *x,f32 *z,f32 *y){
    out[k][0]=1;out[k][1]=yaw;out[k][2]=BITS(speed);out[k][3]=BITS(pitch);
    *x=k%4?3:0; *z=k%4?-4:0; *y=k%4?2:0;
}
"""
        suffix=r"""
void func_15049350(PlanePoints p){
    int i;
    out[k][4]=1;
    for(i=0;i<9;i++)out[k][5+i]=((u32 *)&p)[i];
    D_800CC210=2; D_800CC214=(int)(k%5)-2; D_800CC218=-1;
}
void _start(void){
    int i;
    float times[]={0,0.5f,1,2}, speeds[]={-1,0,0.75f,1,4,9}, pitches[]={-100,45,120};
    int water[]={0,0,0,1,10};
    for(k=0;k<1024;k++){
        D_800D1548=k%61==0;
        D_800D1550[0]=times[k/7%4];
        actor.interaction_state=k%2;
        actor.unk76=65000; actor.unk7A=4096; actor.unk7E=249+k%3;
        actor.in_water=water[k/3%5]; actor.unk127=k%3?255:4;
        actor.unk1FC=k%37==0?8:k/5%2; actor.unk22C=k%13==0?8:0;
        actor.unk31C=&attachment;
        actor.x_position=3.25f; actor.y_position=-5; actor.z_position=7;
        actor.unk28=k%11==0; actor.xz_velocity=speeds[k/2%6];
        actor.unkB8=pitches[k/7%3];actor.xz_scale=1.25f;
        FIELD(f32,&actor,0x1F4)=3.5f;
        for(i=0;i<4;i++)
            FIELD(f32,&actor,0x164+4*i)=k>=900?(k%4==i):(k%4?i-1.5f:0);
        if(k>=980 && !(k%2)){
            actor.unk31C=0;actor.unk127=255;actor.in_water=1;
        }
        for(i=0;i<9;i++)FIELD(s16,&actor,0x18C+2*i)=i*43-(int)k;
        FIELD(s16,&attachment,0x46)=k%4!=0;
        FIELD(u16,&attachment,0x10)=800;
        FIELD(u8,&attachment,0x21)=k%2;
        FIELD(u8,&attachment,0x4F)=k%17==0;
        FIELD(u8,&attachment,0x4E)=k%3;
        func_15059C84(&actor);
        out[k][14]=BITS(actor.x_position);
        out[k][15]=BITS(actor.y_position);
        out[k][16]=BITS(actor.z_position);
        out[k][17]=actor.unk7A;out[k][18]=actor.unk7E;
        out[k][19]=actor.unk1F4;out[k][20]=actor.unk1FC;
    }
    __asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(out),"d"(sizeof(out)):"memory");
    __asm__ volatile("int $0x80"::"a"(1),"b"(0));
}
"""
        with tempfile.TemporaryDirectory() as tmp:
            exe = str(Path(tmp) / "motion")
            subprocess.run(["gcc", "-O2", "-m32", "-mstackrealign", "-msse2",
                            "-mfpmath=sse", "-ffp-contract=off", "-D_LANGUAGE_C",
                            "-D_FINALROM", "-DF3DEX_GBI_2", "-D_MIPS_SZLONG=32",
                            "-nostdinc", "-Iconker/include", "-Iconker/include/2.0L",
                            "-Iconker/include/2.0L/PR", "-Iconker/include/libc",
                            "-nostdlib", "-fno-builtin", "-fno-pie", "-no-pie",
                            "-fno-strict-aliasing", "-fno-stack-protector", "-x", "c", "-", "-o", exe],
                           input=(prefix + body + suffix).encode(), check=True, cwd=root)
            result = subprocess.check_output([exe])
            self.assertEqual(len(result), 86016)
            self.assertEqual(hashlib.sha256(result).hexdigest(),
                             "119efa561a6f95fae0fa7239c3a6e983d4c01eab6de44eba6baec8cd261023ee")
