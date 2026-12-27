"""Path steering from 512 retail guest cases."""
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
class PathSteering(unittest.TestCase):
    def test_path_steering(self):
        root = Path(__file__).resolve().parents[2]
        text = (root / "conker/src/game/path_steering.c").read_text()
        start = text.index("extern f32 D_8009968C;")
        body = text[start:text.index("\n}", text.index("void func_150611E8", start)) + 2]
        # A freestanding i386 fixture preserves four-byte guest pointers without libc.
        prefix=r"""
typedef unsigned char u8;
typedef short s16;
typedef unsigned short u16;
typedef int s32;
typedef unsigned int u32;
typedef float f32;
#define NULL ((void *)0)
typedef struct { u8 pad[20]; f32 x_position,y,z_position; u8 gap[764]; void *unk31C; } struct127;
static s32 table[4], *D_800D2104=table;
static u8 counts[4], *D_800D2108=counts;
f32 D_8009968C=0.0025f;
static u32 out[512][7], k;
static struct127 actor;
static u16 func_1505A630(f32 x,f32 z,s32 a){
    out[k][0]=*(u32 *)&x;out[k][1]=*(u32 *)&z;out[k][2]=a;
    return 0x8000+k;
}
static void func_150593C4(struct127 *p,u16 angle,f32 speed,f32 factor){
    if(p!=&actor)__builtin_trap();
    out[k][3]=angle;out[k][4]=*(u32 *)&speed;out[k][5]=*(u32 *)&factor;
}
"""
        suffix=r"""
static PathPoint611E8 points[255];
static u16 attachment[53];
void _start(void){
    int i,n;
    int shifts[]={-125,0,125}, heights[]={0,167,168,230};
    u16 speeds[]={0,1,20,21,399,400,401,65535};
    for(k=0;k<512;k++){
        n=k<496?k%16:255;
        table[k%4]=(s32)points;
        counts[k%4]=n;
        actor.x_position=((int)(k/16%5)-2)*250+shifts[k%3]+0.75f;
        actor.z_position=heights[k/32%4]+0.25f;
        actor.unk31C=k&16?attachment:NULL;
        attachment[52]=0xbeef;
        for(i=0;i<n;i++){
            points[i].x=(i-n/2)*250;
            points[i].z=(i%3-1)*(int)(k%2)*30;
            points[i].speed=speeds[(k+i)%8];
        }
        func_150611E8(&actor,k%4);
        out[k][6]=attachment[52];
    }
    __asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(out),"d"(sizeof(out)):"memory");
    __asm__ volatile("int $0x80"::"a"(1),"b"(0));
}
"""
        with tempfile.TemporaryDirectory() as tmp:
            exe = str(Path(tmp) / "steering")
            for opt in ("-O0", "-O2", "-O3"):
                subprocess.run(["gcc", opt, "-m32", "-nostdlib", "-fno-builtin", "-fno-pie", "-no-pie",
                                "-fno-strict-aliasing", "-fno-stack-protector", "-x", "c", "-", "-o", exe],
                               input=(prefix + body + suffix).encode(), check=True)
                result = subprocess.check_output([exe])
                self.assertEqual(len(result), 14336)
                self.assertEqual(hashlib.sha256(result).hexdigest(),
                                 "ca993fc36f7a5cf08237c9220e8569019e52d5485bbc14ceeedb5a3e566f0b28")
