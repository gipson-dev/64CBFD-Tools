"""Camera command processing from 8192 retail guest cases."""
import hashlib
from pathlib import Path
import platform
import random
import struct
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest


def sample(k):
    pick = random.Random(k).choice
    camera = bytearray(0x980)
    nodes = bytearray(96)
    points = bytearray(144)
    actors = bytearray(6 * 812)
    state = bytearray(0x204)
    for j in range(6):
        for i in range(3):
            struct.pack_into("<h", nodes, j * 16 + i * 2, j * 110 + i * 21 - 30)
            struct.pack_into("<h", points, j * 24 + i * 2, j * 120 + i * 19)
            struct.pack_into("<f", actors, j * 812 + 20 + i * 4, j * 50 + i * 30)
        struct.pack_into("<f", actors, j * 812 + 60, pick([0, 40]))
        nodes[9 + j] = j + 1 if j < 5 else 255
    for j in range(1, 5):
        nodes[9 + j] = pick([j + 1, 255])
    state[0x120] = int(k % 29 == 0)
    state[0x200] = pick([0, 1, 2, 4, 7])
    kind = k % 16
    words = {
        0x2C: pick([0, 0, 64, 8, 2, 32, 128, 0x1000]) if k % 31 else 0x100,
        0x84: pick([0, 1, 255]), 0x134: 87, 0x6FC: kind,
        0x704: pick([0, 1, 2, 3, 5, 9, 17, 30, 64, 0xFFFFFFFF]),
        0x718: pick([0, 1, 2, 4] if kind == 5 else [0, 1, 2, 4, 0xFFFFFFFF, 0x80000001]),
        0x71C: pick([0, 1, 20, 255, 0xFFFFFFFF]), 0x6C8: pick([0, 1]), 0x5F0: pick([0, 2, 4, 128]),
    }
    for offset, value in words.items():
        struct.pack_into("<I", camera, offset, value)
    halves = {
        0x6CC: k % 5 != 0, 0x6CE: pick([0, 1]), 0x700: 1, 0x6D0: pick([0, 1, 14]),
        0x6D2: k % 19 == 0, 0x6D4: k % 23 == 0, 0x70C: 11, 0x70E: 12, 0x710: 13,
        0x73C: k % 79 == 0, 0x272: 2,
    }
    for offset, value in halves.items():
        struct.pack_into("<H", camera, offset, value)
    for offset in (0x2A4, 0x2A8, 0x2AC, 0x2F8, 0x2FC, 0x300, 0x370, 0x374,
                   0x37C, 0x39C, 0x618, 0x61C, 0x620, 0x6E4, 0x6E8, 0x6EC):
        struct.pack_into("<f", camera, offset, pick([-60, 5, 11, 150, 555]))
    for offset in (0x6DC, 0x6E0):
        struct.pack_into("<f", camera, offset, pick([0, 0.2, 0.99, 1]))
    struct.pack_into("<H", camera, 0x920, pick([1, 2, 4, 8, 16, 32, 64, 128]))
    struct.pack_into("<f", camera, 0x7B4, 1.25)
    for offset in (0x23C, 0x23D, 0x92C):
        camera[offset] = pick([0, 1])
    return camera + nodes + points + state + actors


@unittest.skipUnless(sys.platform.startswith("linux") and platform.machine() in ("x86_64", "i686")
                     and shutil.which("gcc"), "requires Linux x86 GCC and 32-bit execution")
class CameraCommands(unittest.TestCase):
    def test_camera_branch_schedules(self):
        from tools.experiments.game_paired_ground_constructor_match import payload

        game = Path(__file__).resolve().parents[2] / "conker"
        target = "build/src/game/generated_15BD90.c.o"
        plan = subprocess.check_output(["make", "--no-print-directory", "-Bn", target],
                                       cwd=game, text=True)
        cmd, = [shlex.split(line) for line in plan.splitlines()
                if "/cc -c " in line and " -o " + target + ".compact " in line]
        with tempfile.TemporaryDirectory(dir=game / "build") as folder:
            obj = Path(folder) / "commands.o"
            subprocess.run([*cmd[:-2], obj.relative_to(game), cmd[-1]], cwd=game, check=True)
            raw, refs = payload(obj, "func_1512E8E0")
        self.assertEqual((len(raw), len(refs)), (5408, 87))
        # ID comparison through the final store before the event reset call.
        # The branch-likely delay slot loads the command kind only on equality.
        offset = 0x2D4B0 + 0x12E8E0
        rom = (game / "conker.us.bin").read_bytes()
        spans = (
            (21, 31),    # Command ID comparison and reset stores.
            (209, 213),  # Neighbor increment, bound, branch and delay slot.
            (463, 470),  # Waypoint dispatch and event arguments up to the JAL.
            (471, 472),  # The JAL delay slot clears the fourth argument.
        )
        for first, end in spans:
            with self.subTest(first=first):
                lo, hi = 4 * first, 4 * end
                self.assertFalse(any(lo <= pc < hi for pc in refs))
                self.assertEqual(raw[lo:hi], rom[offset+lo:offset+hi])
        self.assertEqual(list(refs[470 * 4]), [("R_MIPS_26", "func_15123934")])

    def test_camera_commands(self):
        root = Path(__file__).resolve().parents[2]
        text = (root / "conker/src/game/generated_15BD90.c").read_text()
        body = text[:text.index("#undef CAM_AT")]
        body = body.replace("#include <functions.h>", "#include <functions.h>\n#define sqrtf __builtin_sqrtf")
        cases = b"".join(sample(k) for k in range(8192))
        # The guest oracle records the camera, helper count and selected waypoint.
        # Normalize native addresses before checking its digest.
        suffix = r"""
f32 D_800A3740 = 0x1.6bcc420000000p+46f;
f32 D_800A3744 = 0x1.1df46a0000000p-6f;
f32 D_800A3748 = 0x1.1df46a0000000p-6f;
f32 D_800A374C = 0x1.47ae140000000p-5f;
f32 D_800A3750 = 0x1.47ae140000000p-5f;
f32 D_800A3754 = 0x1.47ae140000000p-8f;
f32 D_800A3758 = 0x1.47ae140000000p-5f;
f32 D_800A375C = 0x1.47ae140000000p-9f;
f32 D_800A3760 = 0x1.47ae140000000p-5f;
f32 D_800A3764 = 0x1.47ae140000000p-7f;
f32 D_800A3768 = 0x1.eb851e0000000p-7f;

struct127 D_800CC2D0[26];
static CameraNode15BD90 nodes[6];
CameraNode15BD90 *D_800D2350=nodes;
static CameraWaypoint15BD90 points[6];
CameraWaypoint15BD90 *D_800DC020=points,*D_800DC024;
static u32 k,n;
#define ONE(f) void f(struct108 *c) {n++;}
#define TWO(f) void f(struct108 *c,s32 x) {n++;}
TWO(func_1512FE00)
TWO(func_151254F4)
ONE(func_15125594)
ONE(func_1512DD50)
s32 func_151239CC(struct108*c,s32 x){n++;return 0;}
s32 func_15123934(struct108*c,s32 a,s32 b,s32 d,s32 e){n++;return !!(k&16);}
void func_15128774(struct108*c,struct127*p){n++;}
void func_151287E0(struct108*c,f32*a,f32*b){n++;}
void func_1512E140(void*c){n++;}
void func_15124C38(struct108*c,f32*p){n++;}
void func_150495B0(f32 *p,f32 t,f32 *q,f32 a,f32 b,f32 c){n++;*p=t;*q=a;}
s32 func_15085DF8(f32 x,f32 y,f32 z,s8 a,s8 b){n++;return 0;}
static void vec(struct17 *p){p->unk0=n+3;p->unk4=n+4;p->unk8=n+5;n++;}
void func_15048F20(struct17*a,struct17*b,struct17*c){vec(c);}
void func_15048F90(struct17*a,struct17*b,struct17*c){vec(c);}
void func_15049148(struct17*a,f32 b,struct17*c){vec(c);}
void func_150491EC(struct17*a,struct17*b,struct17*c){vec(c);}
f32 func_150AD900(f32*a,f32*b){n++;return .25f;}
f32 sinf(f32 a){n++;return .375f;}
f32 cosf(f32 a){n++;return .375f;}
f32 func_150AD780(f32 a){n++;return .375f;}
f32 func_150AD78C(f32 a){n++;return .375f;}
s32 func_15083E0C(u8 a){n++;return 2;}
struct127 *func_1505EEF4(s32 a){n++;return k&32?&D_800CC2D0[2]:0;}
static u32 buf[0x980/4+2];
static u8 st[0x204];
static void transfer(int op,void*address,int len){
 u8*p=address;
 while(len){
  int z;__asm__ volatile("int $0x80":"=a"(z):"0"(op),"b"(op==4),"c"(p),"d"(len):"memory");
  if(z<=0)__builtin_trap();len-=z;p+=z;
 }
}
void _start(void){
 for(k=0;k<8192;k++){
  transfer(3,buf,0x980);transfer(3,nodes,96);transfer(3,points,144);
  transfer(3,st,0x204);transfer(3,D_800CC2D0,6*812);
  buf[0x36c/4]=(u32)(st+0x200);buf[0x3d4/4]=(u32)st;buf[0x3d0/4]=(u32)D_800CC2D0;
  D_800DC024=points;n=0;
  func_1512E8E0((struct108*)buf);
  if(buf[0x614/4]==(u32)(buf+0x618/4))buf[0x614/4]=0x300618;
  buf[0x36c/4]=buf[0x3d4/4]=buf[0x3d0/4]=0;
  buf[0x980/4]=n;buf[0x980/4+1]=D_800DC024-points;
  transfer(4,buf,sizeof(buf));
 }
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
                result = subprocess.check_output([exe], input=cases)
                self.assertEqual(len(result), 8192 * 2440)
                self.assertEqual(hashlib.sha256(result).hexdigest(),
                                 "5491a6134bd8884baaeb0938eaf8c5971c0550a84e63ea42bd81d339b479d7a2")
