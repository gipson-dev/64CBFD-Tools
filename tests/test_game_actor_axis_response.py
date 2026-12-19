"""Actor axis response from 4096 retail guest cases."""
import hashlib
from pathlib import Path
import platform
import random
import shutil
import subprocess
import sys
import struct
import tempfile
import unittest


@unittest.skipUnless(sys.platform.startswith("linux") and platform.machine() in ("x86_64", "i686")
                     and shutil.which("gcc"), "requires Linux x86 GCC and 32-bit execution")
class ActorAxisResponse(unittest.TestCase):
    def test_actor_axis_response(self):
        root = Path(__file__).resolve().parents[2]
        text = (root / "conker/src/game_77AD0.c").read_text()
        rom_path = root / "conker/conker.us.bin"
        if not rom_path.exists():
            self.skipTest("requires local retail image for movement constants")
        rom = rom_path.read_bytes()
        const = rom[0x23dd98:0x23ddc4]
        body = text[text.index("extern f32 D_800992D8"):text.index("\n}", text.index("void func_150511E8(struct127 *actor) {")) + 2]
        def bits(x):
            return struct.unpack(">I", struct.pack(">f", x))[0]

        prefix = """#include <ultra64.h>
#include <functions.h>
#include <variables.h>
#define fabsf __builtin_fabsf
#define sqrtf __builtin_sqrtf
f32 func_1505210C(struct127 *,f32,f32,f32 *,f32);
void func_1510F820(void*,void*,f32*,f32*,f32*,f32*,f32*);
"""
        for j, v in enumerate(struct.unpack(">11f", const)):
            prefix += f"f32 D_{0x800992d8+j*4:X}={v.hex()}f;\n"
        threshold = struct.unpack_from(">f", const, 24)[0]
        pool = [-0., 0, threshold, -threshold, 1, -1, .5, -.4, 2, -3, float("inf"), float("nan")]
        prefix += "static u32 inputs[4096][12]={\n"
        for k in range(4096):
            pick = random.Random(k).choice
            values = [bits(pick([-1, 0, -0., 0, 0, 1, float("nan")])), (k % 4) << 19,
                      bits(pick([14, 15, 16, 20])), bits(-3), bits(1.5),
                      pick([40, 119, 119, 0, 255]), pick([0, 0, 1, 255]), pick([0, 7, 8, 255])]
            values.extend(bits(pick(pool)) for _ in range(4))
            prefix += "{" + ",".join(map(str, values)) + "},\n"
        prefix += "};\n"
        # Hash the helper trace, velocity, run timer and both blended components.
        suffix=r"""
static u32 out[4096][13],*p,*axis;
static struct127 obj;
#define U(x) (*(u32*)&(x))
void func_1510F820(void *h,void *d,f32*a,f32*b,f32*c,f32*x,f32*z){
 if((u32)h!=0x400000||d!=&obj.unk18C)__builtin_trap();
 *p++=0x1510f820;*a=3;*b=4;U(*x)=*axis++;U(*z)=*axis++;
}
f32 func_1505210C(struct127 *o,f32 x,f32 z,f32*s,f32 limit){
 if(o!=&obj||limit!=50)__builtin_trap();
 *p++=0x1505210c;*p++=U(x);*p++=U(z);*s=-.25f;return .75f;
}
void func_1505A250(f32 x,f32 z,f32 c,f32*d,f32*e){
 if(d!=&obj.unk164||e!=&obj.unk168)__builtin_trap();
 *p++=0x1505a250;*p++=U(x);*p++=U(z);*p++=U(c);
}
void _start(void){
 for(int k=0;k<4096;k++){
 u32*i=inputs[k];axis=i+8;p=out[k];
 U(obj.unk28)=i[0];obj.unkF8=i[1];U(obj.xz_velocity)=i[2];U(obj.unkB8)=i[3];U(obj.unkC4)=i[4];
 ((u8*)&obj)[4]=i[5];obj.unk226=i[6];obj.disable_run=i[7];obj.pad188=0x400000;
 func_150511E8(&obj);
 out[k][9]=U(obj.xz_velocity);out[k][10]=obj.disable_run;out[k][11]=U(obj.unkB8);out[k][12]=U(obj.unkC4);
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
                self.assertEqual(len(result), 212992)
                self.assertEqual(hashlib.sha256(result).hexdigest(),
                                 "5d1a735d15745969cb13c4dedcc3ba80722476b401b8bdc24b57b02e3a63f610")
