"""Camera vertical offset with the retail stack flag initially clear."""
import hashlib
from pathlib import Path
import platform
import random
import shutil
import subprocess
import sys
import tempfile
import unittest


def sample(k):
    pick = random.Random(k).choice
    return [
        int(k % 61 == 0),  # disabled
        pick([0, 0, 0, 1]),  # recordActive
        pick([0, 8]),  # recordFlags
        pick([0, 1, 256, 257, 16777216]),  # mode
        pick([0, 0, 0, 16]),  # control
        pick([0, 0, 0, 16, 64, 128, 1024, 1040]),  # options
        pick([0, 16]),  # recordMask
        pick([-10, 0, 5, 20, 100]),  # focus
        pick([-25, 0, 8, 95, 300]),  # target
        pick([-1, 0, 1, 100, 800]),  # ceiling
        pick([-1, 0, 1, 120]),  # ground
        pick([0, 20, 100]),  # lower
        pick([0, 50, 250]),  # upper
        int(k % 11 == 0),  # blend
        int(k % 13 == 0),  # reset
        pick([0, 600, 601, 900]),  # actorY
        pick([0, 0, 0, 0, 1]),  # water
        pick([0, 0, 0, 0, 1]),  # locked
        pick([0, 0, 0, 0, 1]),  # state9c
        pick([0, 0, 0, 0, 1]),  # state95
        pick([0, 0, 0, 0, 1]),  # actor137
        pick([0, 0, 0, 404]),  # subtype
        pick([0, 1]),  # waterCheck
        pick([-10000, 0, 75, 500]),  # surface
    ]


@unittest.skipUnless(sys.platform.startswith("linux") and platform.machine() in ("x86_64", "i686")
                     and shutil.which("gcc"), "requires Linux x86 GCC and 32-bit execution")
class CameraVerticalOffset(unittest.TestCase):
    def test_camera_vertical_offset(self):
        root = Path(__file__).resolve().parents[2]
        body = (root / "conker/src/game/generated_15B5F0.c").read_text()
        suffix = r"""
u8 D_800C3671;
f32 D_800A3720 = -10000, D_800DC004 = 123;
static struct108 cam;
static struct127 actor,state;
static u32 output[4096][9],*trace;
static u16 record;
#define FIELD(p,t,o) (*(t *)((u8 *)(p)+(o)))
#define F(o) FIELD(c,f32,o)
#define BITS(x) (*(u32 *)&(x))
void func_150495B0(f32 *x, f32 target, f32 *y, f32 speed, f32 limit, f32 scale) {
    if (y != &FIELD(&cam,f32,0x25c)) __builtin_trap();
    trace[0] = BITS(*x);
    trace[1] = BITS(target);
    trace[2] = BITS(*y);
    trace[3] = BITS(speed);
    trace[4] = BITS(limit);
    trace[5] = BITS(scale);
    *x = target;
    *y = speed;
}
static int inputs[][24] = {
"""
        suffix += "".join("{" + ",".join(map(str, sample(k))) + "},\n" for k in range(4096))
        suffix += r"""};
void _start(void) {
    struct108 *c = &cam;
    for (int k = 0; k < 4096; k++) {
        int *q = inputs[k];
        trace = output[k];
        D_800C3671 = q[0];
        FIELD(c,u8,0x92c) = q[1];
        FIELD(c,u16,0x920) = q[2];
        c->unk2C = q[3];
        c->unk84 = q[4];
        c->unk5F0 = q[5];
        FIELD(c,u16 *,0x36c) = &record;
        record = q[6];
        c->unk354 = q[7];
        c->unk348 = q[8];
        c->unk3D0 = &actor;
        c->unk3D4 = (void *)&state;
        FIELD(&actor,f32,0x17c) = q[9];
        actor.unk180 = q[10];
        F(0x6f0) = q[11];
        F(0x6f4) = q[12];
        c->unk7F4 = q[13];
        c->unk23C = q[14];
        actor.y_position = q[15];
        actor.in_water = q[16];
        actor.unk102 = q[17];
        FIELD(&state,s32,0x9c) = q[18];
        FIELD(&state,u8,0x95) = q[19];
        actor.unk137 = q[20];
        actor.unk84.uh = q[21];
        FIELD(c,s16,0x73c) = q[22];
        F(0x360) = q[23];
        c->unk2FC = 63;
        F(0x25c) = -2;
        F(0x344) = 4;
        F(0x3b4) = 2;
        F(0x3b8) = 3;
        c->unk7B4 = 1.5f;
        func_1512E140(c);
        trace[6] = BITS(c->unk2FC);
        trace[7] = BITS(F(0x25c));
        trace[8] = BITS(F(0x344));
    }
    __asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(output),"d"(sizeof(output)):"memory");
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
                               input=(body + suffix).encode(), check=True, cwd=root)
                result = subprocess.check_output([exe])
                self.assertEqual(len(result), 147456)
                self.assertEqual(hashlib.sha256(result).hexdigest(),
                                 "93ba62a2274f2f53cd0065f057ec816518d750b9225db6b15a65ee08c24b8ce5")
