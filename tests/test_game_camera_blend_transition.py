"""Camera blend from 1536 retail guest cases."""
import csv
import hashlib
import struct
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import unittest


@unittest.skipUnless(sys.platform.startswith("linux") and platform.machine() in ("x86_64", "i686")
                     and shutil.which("gcc"), "requires Linux x86 GCC and 32-bit execution")
class CameraBlendTransition(unittest.TestCase):
    def test_countdown_schedule(self):
        from tools.experiments.game_paired_ground_constructor_match import payload
        from tools.tests.primary_object import compile_primary

        game = Path(__file__).resolve().parents[2] / "conker"
        name = "func_15128030"
        raw, refs, _ = compile_primary(game, "src/game_14FF90.c", name)
        obj = game / "build/src/game_14FF90.c.o"
        fitted, expected = payload(obj, name)
        self.assertEqual(len(raw), 226 * 4)
        self.assertEqual(len(refs), 19)
        self.assertEqual(refs, expected)
        _, caller = payload(obj, "func_15128540")
        self.assertEqual(caller[40], [("R_MIPS_26", name)])

        with (game / "retail_word_patches.us.csv").open() as stream:
            rows = [r for r in csv.DictReader(stream) if r["function"] == name]
        self.assertEqual([int(r["offset"], 0) for r in rows],
                         [92, 256, 260, 264, 268, 272, 276])
        result = bytearray(raw)
        for row in rows:
            offset = int(row["offset"], 0)
            self.assertEqual(struct.unpack_from(">I", raw, offset)[0], int(row["expected"], 0))
            struct.pack_into(">I", result, offset, int(row["replacement"], 0))
        self.assertEqual(result, fitted)

        # State 2 executes the likely delay slot instead of word 64.
        # Only the forced path needs the 1.0 constant in $at.
        for blob, branch in ((raw, 67), (fitted, 68)):
            words = struct.unpack(">226I", blob)
            self.assertEqual(words[22], 0x5041002A)
            self.assertEqual(words[23], words[64])
            # On the countdown path $at is overwritten before its first use.
            self.assertEqual(words[75:78], (0x96380040, 0x44822000, 0x3C014F80))
            self.assertEqual(words[70], 0x44819000)
            self.assertEqual(words[branch], 0x10600000 | (75 - branch - 1))
            setup = list(words[64:branch]) + list(words[branch + 1:70])
            self.assertCountEqual(setup, [0x86020840, 0x4480A000, 0x02002025,
                                          0x3C013F80, 0x2C450001])
            self.assertTrue({0x86020840, 0x4480A000, 0x02002025, 0x2C450001}
                            <= set(words[64:branch + 2]))
            self.assertLess(setup.index(0x86020840), setup.index(0x2C450001))

    def test_camera_blend_transition(self):
        root = Path(__file__).resolve().parents[2]
        text = (root / "conker/src/game_14FF90.c").read_text()
        body = text[text.index("extern f32 D_800A35A0,"):text.index("/* Dispatch the camera update selected")]
        prefix = """
#include <ultra64.h>
#include <functions.h>
#include <variables.h>
#define sqrtf __builtin_sqrtf
void func_151287E0(struct108 *, f32 *, f32 *);
void func_15123568(struct108 *);
void func_15124C38(struct108 *, f32 *);
"""
        suffix = r"""
f32 D_800A35A0 = 999, D_800A35A4 = 0.01745329238f, D_800A35A8 = 999;
f32 D_800DC000, D_800DC004;
s32 D_800BE9E4;
static struct108 cam;
static struct127 actor;
static u32 out[1536][48], *trace;
static int force;
static f32 height;
#define FIELD(t, offset) (*(t *)((u8 *)&cam + (offset)))
#define BITS(x) (*(u32 *)&(x))

void func_15125594(struct108 *c) {
    *trace++ = 0x15125594;
    c->unk37C = -17;
}
void func_151287E0(struct108 *c, f32 *shift, f32 *tilt) {
    *trace++ = 0x151287e0;
    *shift = -11;
    *tilt = 12;
    c->unk23C = force;
}
void func_15123568(struct108 *c) {
    *trace++ = 0x15123568;
    c->unk374 = 51;
}
/* Isolate the transition from the target-height calculation. */
void func_15124C38(struct108 *address, f32 *target) {
    if (address != &cam || target != &FIELD(f32, 0x808)) __builtin_trap();
    *trace++ = 0x15124c38;
    *target = height;
}
f32 func_15048720(f32 t, f32 x, f32 y) {
    *trace++ = 0x15048720;
    *trace++ = BITS(t);
    *trace++ = BITS(x);
    *trace++ = BITS(y);
    if (x - y > 180) x -= 360;
    else if (x - y <= -180) y -= 360;
    return x + (y - x) * t;
}
void _start(void) {
    static u16 states[] = {0,1,2,3,65535,1,2,2};
    static u16 durations[] = {1,2,7,255,32767,32768,65535,16};
    static u16 timers[] = {0,1,2,9,32767,65535};
    static s32 steps[] = {0,1,3,15};
    static f32 headings[] = {-725,-360,-1,0,90,360,725};
    static int offsets[] = {0x84, 0x2a4, 0x2a8, 0x2ac, 0x2bc, 0x2c0, 0x2c4, 0x37c, 0x390, 0x39c, 0x3a8, 0x5e8, 0x65c, 0x660, 0x804, 0x808, 0x80c, 0x810, 0x814, 0x81c, 0x820, 0x828, 0x82c, 0x830, 0x838, 0x83c};
    actor.x_position = 5;
    actor.y_position = -6;
    actor.z_position = 11;
    for (int k = 0; k < 1536; ++k) {
        for (int j = 0; j < sizeof(cam); ++j) ((u8 *)&cam)[j] = 0;
        trace = out[k];
        cam.unk3D0 = &actor;
        cam.unk7F4 = states[k % 8];
        cam.unk23C = k % 29 == 0;
        cam.unk2C = k % 5 ? 64 : 8;
        cam.unk84 = 32;
        cam.unk2F8 = 8; cam.unk2FC = 20; cam.unk300 = 15;
        cam.unk35C = 7; cam.unk37C = 21; cam.unk374 = 32; cam.unk348 = 12;
        cam.unk7F8 = -3; cam.unk7FC = 4; cam.unk800 = -5;
        FIELD(f32, 0x810) = 6; FIELD(f32, 0x814) = 27;
        FIELD(f32, 0x820) = headings[k % 7];
        FIELD(f32, 0x828) = -30; FIELD(f32, 0x82c) = 35;
        FIELD(f32, 0x83c) = 9;
        FIELD(u16, 0x834) = durations[k / 8 % 8];
        FIELD(u16, 0x840) = timers[k / 64 % 6];
        D_800BE9E4 = steps[k / 384];
        D_800DC000 = D_800DC004 = 0;
        force = k % 7 == 0;
        height = k % 59 - 29.5f;
        s32 result = func_15128030(&cam);
        if (trace > out[k] + 16) __builtin_trap();
        out[k][16] = result == (s32)&actor ? 0x400000 : result;
        for (int j = 0; j < 26; ++j) out[k][17+j] = FIELD(u32, offsets[j]);
        out[k][43] = cam.unk7F4;
        out[k][44] = FIELD(u16, 0x834);
        out[k][45] = FIELD(u16, 0x840);
        out[k][46] = BITS(D_800DC000);
        out[k][47] = BITS(D_800DC004);
    }
    __asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(out),"d"(sizeof(out)):"memory");
    __asm__ volatile("int $0x80"::"a"(1),"b"(0));
}
"""
        for opt in ("-O0", "-O2", "-O3"):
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
                self.assertEqual(len(result), 294912)
                self.assertEqual(hashlib.sha256(result).hexdigest(),
                                 "b0ff8ab39052c57501d559e71221afc1b8d8374dad28dd19585969e2eac22afa")
