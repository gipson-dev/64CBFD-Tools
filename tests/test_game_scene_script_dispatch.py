"""Scene script dispatch from 1080 retail guest cases."""
import hashlib
from pathlib import Path
import platform
import random
import itertools
import shutil
import subprocess
import sys
import tempfile
import unittest


def cases():
    for k, (cmd, count, lock, key) in enumerate(itertools.product(
            [0, 1, 2, 3, 4, 5, 6, 7, 0xffffffff, 0x10001], [0, 3, 5, 6, 8, 9],
            (0, 1, 255), (0x2fff, 0x3000, 0xffff2000, 0x80008000, 0x7fffffff, 0))):
        rng = random.Random(k)
        yield [rng.getrandbits(32) & 0xffff0fff, cmd, count, lock, rng.getrandbits(32), key] + [
            rng.getrandbits(32) for _ in range(5)]


@unittest.skipUnless(sys.platform.startswith("linux") and platform.machine() in ("x86_64", "i686")
                     and shutil.which("gcc"), "requires Linux x86 GCC and 32-bit execution")
class SceneScriptDispatch(unittest.TestCase):
    def test_scene_script_dispatch(self):
        root = Path(__file__).resolve().parents[2]
        text = (root / "conker/src/game/generated_C98F0.c").read_text()
        body = text[:text.index("\n}", text.index("s32 func_1509C440(")) + 2]
        prefix = ""
        suffix = "\nstatic u32 inputs[1080][11] = {\n"
        for case in cases():
            suffix += "{" + ",".join(map(str, case)) + "},\n"
        suffix += r"""
};
s32 D_800BE9F0, D_800D3840;
u8 D_800C35EA, D_800C35C2, D_800C35C3, D_800C3C99, D_800C3C9C;
static u32 results[1080][19], *p;

static void event(u32 address) {
    *p++ = address;
    *p++ = D_800BE9F0;
    D_800BE9F0 = 0xdeadbeef;
}
static void position(u32 address, s16 x, s16 y, s16 z, f32 heading) {
    union { f32 value; u32 bits; } angle;
    angle.value = heading;
    event(address);
    *p++ = x;
    *p++ = y;
    *p++ = z;
    *p++ = angle.bits;
}
void func_15022190(s16 x, s16 y, s16 z, f32 h) { position(0x15022190, x, y, z, h); }
void func_150221E8(s16 x, s16 y, s16 z, f32 h) { position(0x150221e8, x, y, z, h); }
void func_1509C8FC(s32 key, s32 alt) {
    event(0x1509c8fc);
    *p++ = key;
    *p++ = alt;
}
void func_1501D348(s32 scene, s32 seq, s32 slot, s32 hook, s32 param) {
    event(0x1501d348);
    *p++ = scene;
    *p++ = seq;
    *p++ = slot;
    *p++ = hook;
    *p++ = param;
}
void _start(void) {
    for (int k = 0; k < 1080; ++k) {
        u32 *i = inputs[k];
        s32 record[8] = {i[0], i[1], i[5], i[6], i[7], i[8], i[9], i[10]};
        D_800C35C2 = D_800C35C3 = D_800C3C99 = D_800C3C9C = 0xa5;
        D_800D3840 = i[2];
        D_800C35EA = i[3];
        D_800BE9F0 = i[4];
        p = results[k];
        if (i[1] == 1 || i[1] == 3 || i[1] == 4)
            results[k][18] = func_1509C440(i[0], i[1], record);
        else
            func_1509C440(i[0], i[1], record);
        if (p > results[k] + 13) __builtin_trap();
        results[k][13] = D_800BE9F0;
        results[k][14] = D_800C35C2;
        results[k][15] = D_800C35C3;
        results[k][16] = D_800C3C99;
        results[k][17] = D_800C3C9C;
    }
    __asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(results),"d"(sizeof(results)):"memory");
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
                self.assertEqual(len(result), 82080)
                self.assertEqual(hashlib.sha256(result).hexdigest(),
                                 "f6ac930d8a62f120c22df4e83b55f00faf27f8eefef872160e274a7fe89efd89")
