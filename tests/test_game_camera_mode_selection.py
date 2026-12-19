"""Camera mode selection from 2048 retail guest cases."""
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
class CameraModeSelection(unittest.TestCase):
    def test_camera_mode_selection(self):
        root = Path(__file__).resolve().parents[2]
        text = (root / "conker/src/game/generated_15BD90.c").read_text()
        body = text[text.rindex("void func_1512FE00("):]
        prefix = """
#include <ultra64.h>
#include <functions.h>
"""
        suffix = r"""
static struct108 camera;
static struct127 actor;
static u32 out[2048][7], *trace;

s32 func_15123934(struct108 *c, s32 flags, s32 mode, s32 setting, s32 duration) {
    if (c != &camera || trace[0]) __builtin_trap();
    trace[0] = 0x15123934;
    trace[1] = flags;
    trace[2] = mode;
    trace[3] = setting;
    trace[4] = duration;
    /* The caller must read flags after this helper returns. */
    c->unk84 ^= 0x80800808u;
    return 1;
}
void func_15128774(struct108 *c, struct127 *a) {
    if (c != &camera || a != &actor || trace[0]) __builtin_trap();
    trace[0] = 0x15128774;
    trace[1] = 1;
}
void _start(void) {
    static s32 outside[] = {32, 33, 255, 65535, (-2147483647 - 1), 2147483647, -1, -2};
    for (int k = 0; k < 2048; ++k) {
        s32 mode = k % 64;
        trace = out[k];
        camera.unk2C = 0x100 + k;
        camera.unk134 = 0x304 + k;
        camera.unk84 = k * 0x91827345u;
        camera.unk190 = 42.0f;
        camera.unk3D0 = &actor;
        func_1512FE00(&camera, mode > 31 ? outside[mode % 8] : mode);
        trace[5] = camera.unk84;
        trace[6] = *(u32 *)&camera.unk190;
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
                self.assertEqual(len(result), 57344)
                self.assertEqual(hashlib.sha256(result).hexdigest(),
                                 "c49bbfbc9e928b2362116e28f65a9fd721c67d4b487e231212acc19b7b8d5456")
