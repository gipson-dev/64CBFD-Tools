"""Camera height from 4096 retail guest cases."""
import hashlib
from pathlib import Path
import platform
import random
import shutil
import subprocess
import sys
import tempfile
import unittest


def inputs(k):
 pick=random.Random(k).choice
 return [k&1,int(k%17==0),pick([0,0,0,1]),pick([0,0,0,1,17]),pick([0,0,0,0x100,0x100,128,384]),pick([0,0,128,256,512,2048,768]),pick([0,0,0,0x200000,0x20000000]),pick([0,0,0,1,2,9,12,56,57,55,59,18,21,38,58]),pick([0,1]),pick([-16,-15,0]),pick([-16,0,25,169,170,299,300,360]),pick([0,99,100,300,301]),pick([-10000,0]),pick([0,1,2,3,4,5,6,7,8,9,10,11]),pick([-50,50]),pick([-32768,0,123,32767]),pick([-3,10,57]),pick([0,0,0,1]),int(k%41==0),int(k%23==0 and k%41!=0)]


@unittest.skipUnless(sys.platform.startswith("linux") and platform.machine() in ("x86_64", "i686")
                     and shutil.which("gcc"), "requires Linux x86 GCC and 32-bit execution")
class CameraHeightTarget(unittest.TestCase):
    def test_camera_height_target(self):
        root = Path(__file__).resolve().parents[2]
        text = (root / "conker/src/game_14FF90.c").read_text()
        body = text[text.index("extern f32 D_800A3504,"):text.index("#undef HEIGHT_FIELD")] + "\n"
        prefix = """
#include <ultra64.h>
#include <functions.h>
#include <variables.h>
struct127 *func_15125490(struct108 *);
void func_150495B0(f32 *, f32, f32 *, f32, f32, f32);
"""
        suffix = "static int cases[][20] = {\n" + "".join(
            "{" + ",".join(map(str, inputs(k))) + "},\n" for k in range(4096)) + "};\n"
        suffix += r"""
f32 D_800A3504=.65f, D_800A3508=.55f, D_800A350C=.9f, D_800A3510=.85f;
f32 D_800A3514=-10000, D_800A3518=0.003333333333f;
u8 D_800C3671;
static struct108 cam;
static struct127 actor, state;
static int setting;
static u32 out[4096][11], *trace;
#define AT(obj,o,t) (*(t *)((u8 *)&obj + (o)))
#define BITS(x) (*(u32 *)&(x))

void func_1507C3E0(struct127 *a, u16 *h, u16 *b, u16 *r) {
    if (a != &actor) __builtin_trap();
    *trace++ = 0x1507c3e0;
    *h = 65516; *b = 11; *r = 12;
    /* Leave the state absent to exercise the native fallback. */
}
void func_1507E1D0(struct127 *a, f32 *x, f32 *y, f32 *z) {
    if (a != &actor) __builtin_trap();
    *trace++ = 0x1507e1d0;
    *x = 21; *y = 22; *z = 23;
}
struct127 *func_15125490(struct108 *c) {
    if (c != &cam) __builtin_trap();
    *trace++ = 0x15125490;
    return setting == 5 ? &actor : 0;
}
void func_150495B0(f32 *x, f32 t, f32 *y, f32 speed, f32 limit, f32 scale) {
    if (x != &cam.unk2C0 || y != &AT(cam,0x2a0,f32)) __builtin_trap();
    *trace++ = 0x150495b0;
    *trace++ = BITS(t); *trace++ = BITS(speed);
    *trace++ = BITS(limit); *trace++ = BITS(scale);
    *x = t; *y = speed;
}
void _start(void) {
    for (int k = 0; k < 4096; ++k) {
        int *p = cases[k];
        f32 sample = 9;
        trace = out[k];
        cam.unk3D0 = &actor;
        cam.unk3D4 = p[18] ? 0 : (void *)&state;
        cam.unk7F4 = p[1]; cam.unk23C = p[2];
        cam.unk2C = p[4]; cam.unk5F0 = p[5]; cam.unk84 = p[6];
        cam.unk23E = p[7]; AT(cam,0x600,u8) = p[8];
        AT(cam,0x77c,f32) = p[9]; AT(cam,0x370,f32) = p[11];
        AT(cam,0x360,f32) = p[12]; cam.unk2FC = p[14];
        AT(cam,0x2cc,f32) = 112; cam.unk7B4 = 1.5f;
        cam.unk2C0 = 55; AT(cam,0x2a0,f32) = 3;
        AT(state,0x4e,u8) = p[3]; AT(state,0x114,s16) = p[15];
        AT(state,0x120,u8) = p[19];
        actor.y_position = 32; actor.unk180 = -44; actor.unk28 = p[10];
        AT(actor,0xcc,s16) = p[16]; actor.unk102 = p[17];
        setting = p[13];
        actor.unk137 = setting == 1; actor.unk84.uh = setting == 2 ? 404 : 0;
        actor.in_water = setting == 3; D_800C3671 = setting == 4;
        func_15124C38(&cam, p[0] ? &sample : 0);
        out[k][8] = BITS(sample); out[k][9] = BITS(cam.unk2C0);
        out[k][10] = AT(cam,0x2a0,u32);
    }
    __asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(out),"d"(sizeof(out)):"memory");
    __asm__ volatile("int $0x80"::"a"(1),"b"(0));
}
"""
        for opt in ("-O0", "-O2"):
            with tempfile.TemporaryDirectory() as tmp:
                exe = str(Path(tmp) / "effect")
                subprocess.run(["gcc", opt, "-fno-math-errno", "-m32", "-mstackrealign", "-msse2",
                                "-mfpmath=sse", "-ffp-contract=off", "-D_LANGUAGE_C",
                                "-D_FINALROM", "-DF3DEX_GBI_2", "-D_MIPS_SZLONG=32",
                                "-nostdinc", "-Iconker/include", "-Iconker/include/2.0L",
                                "-Iconker/include/2.0L/PR", "-Iconker/include/libc",
                                "-nostdlib", "-fno-builtin", "-fno-pie", "-no-pie",
                                "-fno-strict-aliasing", "-fno-stack-protector", "-x", "c", "-", "-o", exe],
                               input=(prefix + body + suffix).encode(), check=True, cwd=root)
                result = subprocess.check_output([exe])
                self.assertEqual(len(result), 180224)
                self.assertEqual(hashlib.sha256(result).hexdigest(),
                                 "68b141e0150d7b2f0f45dfa5b4450269f9373c1611f739b807ce07d4c1c6f1bf")
