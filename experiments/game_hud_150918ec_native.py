"""Compare a C HUD owner with MIPS output. Pass the owner source and case count."""

from pathlib import Path
import struct, random, sys, json, hashlib
from unicorn import *
from unicorn.mips_const import *

root = Path(__file__).resolve().parents[2]
rom = (root / "conker/conker.us.bin").read_bytes()
pc = 0x150918EC
stack = 0x80600000
out = 0x80400000
gold = rom[0xBED9C:0xC0CC8]


def sites(c):
    return {
        i: 0x10000000 + ((v & 0x3FFFFFF) << 2)
        for i, (v,) in enumerate(struct.iter_unpack(">I", c))
        if v >> 26 == 3
    }


def vm(tag):
    c = Path(tag).read_bytes() if tag else gold
    u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
    u.mem_map(0, 0x800000)
    u.mem_map(0x15000000, 0x200000)
    r = u.reg_read
    w = u.reg_write
    w(UC_MIPS_REG_CP0_STATUS, r(UC_MIPS_REG_CP0_STATUS) | 0x20000000)

    def put(a, fmt, *v):
        u.mem_write(a & 0xFFFFFF, struct.pack(">" + fmt, *v))

    def read(a, n):
        return bytes(u.mem_read(a & 0xFFFFFF, n))

    u.mem_write(pc, c)
    u.mem_write(0x80000, rom[0x224AC0:0x254AC0])
    if tag:
        u.mem_write(0x9DD4C, Path(sys.argv[3]).read_bytes())
    assert list(sites(c).values()) == list(sites(gold).values())
    ix = dict(zip(sites(c), sites(gold)))
    seen = set()
    events = []

    def hook(u, p, size, data):
        j = ix[(r(UC_MIPS_REG_RA) - pc - 8) // 4]
        seen.add(j)
        a, b, c, e = [r(UC_MIPS_REG_A0 + i) for i in range(4)]
        args = [a, b, c, e]
        v = 0
        if p == 0x1510D0EC:
            v = 0x80000000 if k % 13 == 1 else 0x80100000 + a
        elif p == 0x150859AC:
            args = [a, b]
            v = (k + a) % 5 if b == 4 else (k + a) % 8
        elif p == 0x15042D94:
            args += list(
                struct.unpack(
                    ">II" if j == 1489 else ">I",
                    read(r(UC_MIPS_REG_SP) + 16, 8 if j == 1489 else 4),
                )
            )
        elif p == 0x15091534:
            args = [a, b, read(c, 1)[0]]
            put(c, "B", int(k % 7 != 2))
            v = a + 8
        elif p == 0x15093B58:
            args = [a, b, read(c, 66).hex(), e, read(r(UC_MIPS_REG_SP) + 16, 4).hex()]
            v = a + 16
        else:
            assert p in [0x1504332C, 0x150916B4]
        events.append((j, args))
        for i in [*range(3, 16), 24, 25]:
            w(UC_MIPS_REG_0 + i, 0x51000000 + i)
        for i in range(20):
            w(UC_MIPS_REG_F0 + i, 0x42400000 + i)
        w(UC_MIPS_REG_V0, v)

    for addr in set(sites(c).values()):
        u.mem_write(addr, struct.pack(">II", 0x03E00008, 0))
        u.hook_add(UC_HOOK_CODE, hook, begin=addr, end=addr)
    k = 0

    def run(seed):
        nonlocal k
        k = seed
        events.clear()
        rng = random.Random(k)
        n = (k // 12) % 4 + 1
        flags = (
            rng.randrange(8192)
            if k % 3
            else [0, 2, 4, 16, 32, 128, 1024, 2048, 4096, 0x14, 0xC02, 0x1CB6][k % 12]
        )
        u.mem_write(out & 0xFFFFFF, b"\xaa" * 0x10000)
        u.mem_write(0x5FF000, bytes([k & 255]) * 4096)
        put(0x873B0, "I", rng.getrandbits(32))
        put(0x82FA0, "i", n - 1)
        put(0x8FD8C, "B", n)
        put(0x8FD90, "B", n)
        put(0x8FDBC, "H", k & 64)
        put(0x8FDC0, "H", flags)
        put(0x8FE1C, "f", [1.0, 0.5, 0.75, 1.25, 1.5, 0.875, 1.125][(k // 7) % 7])
        put(0xBE9F0, "I", [26, 63, 22][(k // 5) % 3])
        put(0xBEAC1, "B", int(k % 19 == 0))
        put(0xBE628, "I", 0x80120000)
        put(0x872A0, "I", 0x80130000 if k % 23 else 0)
        put(0x8FDD4, "I", 0x80140000)
        put(0xE0BD8, "I", 0x80150000)
        put(0xE0BE7, "B", 4)
        for i in range(25):
            actor = 0xCC2D0 + 812 * i
            att = 0x180000 + i * 1024
            put(actor, "I", rng.choice([1, 30, 31]))
            put(actor + 20, "fff", rng.randint(-500, 500), 0, rng.randint(-500, 500))
            put(actor + 0x31C, "I", att | 0x80000000)
            put(actor + 0x328, "B", rng.randrange(2))
            put(actor + 0x13C, "B", rng.randrange(2))
            put(actor + 0x1CA, "B", rng.randrange(3))
            put(att + 0x75, "B", rng.randrange(256))
            put(att + 0x128, "B", rng.randrange(256))
            put(att + 0x12C, "H", rng.randrange(65536))
            put(att + 0x19A, "B", rng.randrange(4))
            put(att + 0x1AE, "B", rng.randrange(6))
            if i >= 4:
                continue
            put(0x87270 + i, "B", 10 if rng.randrange(9) == 0 else i)
            top = rng.randrange(-100, 200)
            left = rng.randrange(-120, 250)
            put(0x120024 + i * 384, "ffff", top, top + 80, left, left + 128)
            put(0x13001C + i * 132, "IIBBBB", 123 + i, 201 + i, 0, 0, 0, i)
            put(0xE0AC0 + i, "B", i)
            put(0x150020 + 4 * i, "I", 990 + i)
            put(0x140046 + i * 2, "H", 130 + i)
        capture(read)
        w(UC_MIPS_REG_F20, 0x40400000)
        for i in range(8):
            w(UC_MIPS_REG_S0 + i, 0x15200000 + i)
        w(UC_MIPS_REG_FP, 0x15200008)
        w(UC_MIPS_REG_SP, stack)
        w(UC_MIPS_REG_RA, 0x151FFFF0)
        w(UC_MIPS_REG_A0, out)
        try:
            u.emu_start(pc, 0x151FFFF0, count=50000)
        except Exception:
            print(k, tag, hex(r(UC_MIPS_REG_PC)), events[-2:])
            raise
        assert (
            r(UC_MIPS_REG_PC) == 0x151FFFF0
            and r(UC_MIPS_REG_SP) == stack
            and r(UC_MIPS_REG_F20) == 0x40400000
            and r(UC_MIPS_REG_FP) == 0x15200008
            and all(r(UC_MIPS_REG_S0 + i) == 0x15200000 + i for i in range(8))
        )
        return events[:], r(UC_MIPS_REG_V0) - out, read(out, 65536)

    return run, seen


import tempfile, subprocess as sp

sys.path.insert(0, str(root))
from tools.tests.test_game_projected_packet_draw import native_command

tag = sys.argv[1]
n = int(sys.argv[2])
trace = bytearray()
expected = bytearray()


def capture(r):
    def add(a, fmt):
        trace.extend(
            struct.pack(
                "<" + fmt, *struct.unpack(">" + fmt, r(a, struct.calcsize(">" + fmt)))
            )
        )

    for a, fmt in [
        (0x82FA0, "i"),
        (0x8FD8C, "B"),
        (0x8FD90, "B"),
        (0x8FDBC, "H"),
        (0x8FDC0, "H"),
        (0x8FE1C, "f"),
        (0xBE9F0, "I"),
        (0xBEAC1, "B"),
        (0x873B0, "4B"),
        (0x87270, "4B"),
        (0x873B4, "24B"),
    ]:
        add(a, fmt)
    for i in range(25):
        actor = 0xCC2D0 + 812 * i
        att = 0x180000 + i * 1024
        for off, fmt in [
            (0, "I"),
            (4, "B"),
            (20, "fff"),
            (0x328, "B"),
            (0x13C, "B"),
            (0x1CA, "B"),
        ]:
            add(actor + off, fmt)
        for off, fmt in [
            (0x75, "B"),
            (0x128, "B"),
            (0x12C, "H"),
            (0x19A, "B"),
            (0x1AE, "B"),
        ]:
            add(att + off, fmt)
        if i < 4:
            add(0x120024 + i * 384, "4f")
            add(0x13001C + i * 132, "IIBBBB")
            add(0x150020 + 4 * i, "I")
            add(0x140046 + i * 2, "H")


a, seen = vm(None)
for k in range(n):
    events, size, raw = a(k)
    assert size >= 8 and size < 65536
    expected += struct.pack("<I", size)
    expected += b"".join(raw[j : j + 4][::-1] for j in range(0, size + 16, 4))
header = (
    """#include <ultra64.h>
#include "structs.h"
extern u8 D_800CC2D0[];
extern s32 D_800BE9F0;
Gfx *func_15091534(Gfx *,s32,u8 *);
Gfx *func_15093B58(Gfx *,s32,s16 *,u32,u8);
void func_150916B4(s32,s32,s32,u8);
"""
    + "#define HUD_EMIT"
    + Path(tag)
    .read_text()
    .split("#define HUD_EMIT", 1)[1]
    .split("#undef HUD_EMIT", 1)[0]
    + "#undef HUD_EMIT\n"
)
fixture = (
    '#include "candidate.h"\nextern const u8 cases[];\n__asm__(".pushsection .rodata\\n.balign 4\\ncases: .incbin \\"cases.bin\\"\\n.popsection");\nstatic const u8 *cursor = cases;\nstatic void take(void *p, u32 n) {\n  for (u32 j = 0; j < n; j++)\n    ((u8 *)p)[j] = *cursor++;\n}\nstatic u32 next(void) {\n  u32 v;\n  take(&v, 4);\n  return v;\n}\nstatic void emit(void *p, u32 n) {\n  while (n) {\n    s32 rc = 4;\n    __asm__ volatile("int $0x80"\n                     : "+a"(rc)\n                     : "b"(1), "c"(p), "d"(n)\n                     : "memory");\n    if (rc <= 0)\n      __builtin_trap();\n    n -= rc;\n    p = (u8 *)p + rc;\n  }\n}\n'
    + """
u8 D_800CC2D0[812*25] __attribute__((aligned(8)));
s32 D_800BE9F0;
s8 D_80087270[4],D_800E0AC0[4];
u8 D_800873B4[8],D_800873BC[8],D_800873C4[4],D_800873C8[4];
u8 D_8009DCE8[4],D_8009DCEC[4],D_8009DCF4[4],D_8009DCF8[4];
s32 D_80082FA0,D_800873B0;
s8 D_8008FD8C,D_8008FD90,D_800E0BE7=4;
u16 D_8008FDBC,D_8008FDC0;
u8 D_800BEAC1;
f32 D_8008FE1C;
static OverlayView views[4];
static ScoreRow rows[4];
static s32 scores[12];
static s16 counts[39];
static u8 att[25][1024] __attribute__((aligned(8)));
u8 *D_800BE628=(u8*)views;
ScoreRow *D_800872A0;
s32 *D_800E0BD8=scores;
s16 *D_8008FDD4=counts;
static Gfx buf[8192];
static int k;
void func_15042D94(s32 a,s32 b,u8 c,u8*d,...){}
void func_1504332C(u8 a,u8 b,u8 c,u8 d){}
void func_150916B4(s32 a,s32 b,s32 c,u8 d){}
s32 func_150859AC(s16 a,s16 b){return (k+a)%(b==4?5:8);}
u32 func_1510D0EC(s32 a,s32*b,s32 c,s32 d){return k%13==1?0x80000000:0x80100000u+a;}
Gfx *func_15091534(Gfx *p,s32 a,u8 *b){*b=k%7!=2;return p+1;}
Gfx *func_15093B58(Gfx *p,s32 a,s16*b,u32 c,u8 d){return p+2;}
_Static_assert(sizeof(struct127)==812 && sizeof(OverlayView)==384 && sizeof(ScoreRow)==132,"stride");
#define READ(v) take(&(v),sizeof(v))
void _start(void){
 for(k=0;k<CASES;k++){
  D_80082FA0=next();READ(D_8008FD8C);READ(D_8008FD90);READ(D_8008FDBC);READ(D_8008FDC0);READ(D_8008FE1C);READ(D_800BE9F0);READ(D_800BEAC1);
  READ(D_800873B0);READ(D_80087270);READ(D_800873B4);READ(D_800873BC);READ(D_800873C4);READ(D_800873C8);
  D_800872A0=k%23?rows:0;
  for(int i=0;i<25;i++){
   u8 *actor=D_800CC2D0+i*812,*a=att[i];
   take(actor,4);take(actor+4,1);take(actor+20,12);take(actor+0x328,1);take(actor+0x13c,1);take(actor+0x1ca,1);
   ((struct127*)actor)->unk31C=(struct126*)a;
   take(a+0x75,1);take(a+0x128,1);take(a+0x12c,2);take(a+0x19a,1);take(a+0x1ae,1);
   if(i<4){take(&views[i].top,16);take(&rows[i].value,12);READ(scores[i+8]);READ(counts[i+35]);D_800E0AC0[i]=i;}
  }
  for(int i=0;i<8192;i++)buf[i].words.w0=buf[i].words.w1=0xaaaaaaaa;
  u32 size=(func_150918EC(buf)-buf)*8;
  emit(&size,4);emit(buf,size+16);
 }
 __asm__ volatile("int $0x80"::"a"(1),"b"(0):"memory");
 __builtin_unreachable();
}
"""
)
with tempfile.TemporaryDirectory(dir="/tmp") as tmp:
    p = Path(tmp)
    (p / "candidate.h").write_text(header)
    (p / "fixture.c").write_text(fixture)
    (p / "cases.bin").write_bytes(trace)
    for opt in ["-O0", "-O2"]:
        cmd = [
            str(root / v) if v.startswith("conker/") else v for v in native_command(opt)
        ]
        cmd += [
            "-I.",
            "-fno-strict-aliasing",
            "-fno-builtin",
            "-DCASES=" + str(n),
            "-Wno-error=maybe-uninitialized",
            "fixture.c",
            "-o",
            "native",
        ]
        cmd += [
            "-Wl,--defsym,D_" + v + "=0x" + v
            for v in ["80087390", "D13", "D14", "CF1", "CF2"]
        ]
        sp.run(cmd, cwd=p, check=True)
        res = sp.run([p / "native"], cwd=p, capture_output=True)
        print(opt, res.returncode, len(res.stdout), len(expected), len(seen))
        if res.stdout != expected:
            j = next(
                (j for j, (x, y) in enumerate(zip(expected, res.stdout)) if x != y),
                len(res.stdout),
            )
            pos = i = 0
            while pos + 20 + struct.unpack_from("<I", expected, pos)[0] <= j:
                pos += 20 + struct.unpack_from("<I", expected, pos)[0]
                i += 1
            print(i, j - pos, expected[j : j + 16].hex(), res.stdout[j : j + 16].hex())
        assert res.returncode == 0 and res.stdout == expected
