"""Check the actor query C body using 32-bit UBSan and retail replay fixtures."""

from pathlib import Path
import struct, sys, tempfile, subprocess as sp

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root))
from tools.experiments.game_actor_query_15099c14_guest import (
    vm,
    cases,
    gold,
    actor,
    args,
    obj,
)
from tools.tests.test_game_projected_packet_draw import native_command

trace = bytearray()


def snapshot(read, case):
    trace.extend(struct.pack("<3I", *case))

    def reverse(addr, size, fields):
        b = bytearray(read(addr, size))
        for offset, n in fields:
            b[offset : offset + n] = b[offset : offset + n][::-1]
        trace.extend(b)

    reverse(args, 40, [(i, 4) for i in range(0, 40, 4)])
    for k in range(4):
        reverse(
            0xCC2D0 + 812 * k,
            812,
            [
                (i, 4)
                for i in [
                    0,
                    20,
                    24,
                    28,
                    32,
                    40,
                    60,
                    64,
                    72,
                    0xF4,
                    0x118,
                    0x150,
                    0x180,
                    0x1CC,
                    0x25C,
                    0x2E4,
                    0x2E8,
                    0x2EC,
                    0x2F0,
                    0x31C,
                ]
            ]
            + [(i, 2) for i in [0x7A, 0x84, 0x216, 0x21C, 0x22C]],
        )
    reverse(obj, 512, [(8, 2), (56, 4)])
    reverse(0x160000, 128, [(i, 2) for i in range(0, 128, 2)])
    trace.extend(read(0x150000, 256))


def capture(read, v):
    trace.extend(
        struct.pack(
            "<7I",
            v,
            read(actor + 0x213, 1)[0],
            read(actor + 0x275, 1)[0],
            int.from_bytes(read(actor + 0x22C, 2), "big"),
            read(0xE0BB9, 1)[0],
            read(0x87298, 1)[0],
            read(0x8729C, 1)[0],
        )
    )


a, vis = vm(gold, snapshot, capture)
for case in cases:
    a(case)
assert len(vis) == 39
header = (root / "conker/src/game/generated_C4DC0.c").read_text()
header = header[: header.index("/* Actor script handlers")] + """#include "structs.h"
struct127 *func_1505EEF4(s32);
s32 func_15083E0C(u8);
extern s32 D_800D3840;
""" + header[header.index("typedef struct {\n    s16 x, y, z, flags;") :]
fixture = r"""#include "candidate.h"
extern const u8 cases[];
__asm__(".pushsection .rodata\n.balign 4\ncases: .incbin \"cases.bin\"\n.popsection");
static const u8 *cursor = cases;
static void take(void *p, u32 n) {
    for (u32 j = 0; j < n; j++)
        ((u8 *)p)[j] = *cursor++;
}
static u32 next(void) {
    u32 v;
    take(&v, 4);
    return v;
}
s32 D_800D3840;
ScriptQueryActor D_800CC2D0[4] __attribute__((aligned(16)));
u8 D_800E0BB8[8], D_80087298, D_8008729C, D_800D18A9, D_800D18A8;
s8 D_8008FD8C, D_800E0AC0[256];
u16 D_800BE710[8];
f32 D_8009E43C = -10000;
static u8 attachment[512] __attribute__((aligned(16)));
u8 *D_800D3098 = attachment;
static ScriptQueryPoint route[16], *routes[3] = {route, route, route};
ScriptQueryPoint **D_800D2104 = routes;
static u8 counts[3], nodes[16][16];
u8 *D_800D2108 = counts, (*D_800D2350)[16] = nodes;
static s32 seed, op, absent, calls;
struct127 *func_1505EEF4(s32 i) {
    if (!calls++)
        return absent ? 0 : (struct127 *)&D_800CC2D0[1];
    return (!seed && (op == 0x9a || op == 0xcb)) ? 0 : (struct127 *)&D_800CC2D0[2];
}
s32 func_15083E0C(u8 x) { return seed + 1; }
s32 func_150859AC(s16 a, s16 b) { return seed + 1; }
s32 func_15084000(s32 a) { return seed + 1; }
u8 func_15085420(void *a) { return seed + 1; }
s32 func_150A2AEC(s32 a, s32 b, s32 *c) { return seed % 2 ? -1 : 4; }
s32 func_15086CBC(s32 a, f32 *x, f32 *y, f32 *z) {
    *x = a * 222.5f;
    *y = 3.5f;
    *z = -105;
    return (seed + a) % 4 != 0;
}
s32 func_15085DA8(f32 y) { return seed + 1; }
s32 func_15086098(f32 a, f32 b, f32 c, s8 n, s8 v, u8 *p, u8 *q) { return seed % 3 ? 2 : 255; }
s32 func_15086364(s32 a, s8 b, s8 c, u8 *d, u8 *e) {
    if (seed % 2)
        D_80087298 = 4;
    return seed + 1;
}
s32 func_15086D48(s32 a) { return a % 3 ? (a & 7) : 255; }
f32 func_15086D94(f32 a, f32 b, f32 c, f32 d, f32 e) { return seed % 4 == 1; }
s32 func_150AC9C0(f32 a, f32 b, f32 c, f32 d, f32 e, f32 f, s32 g, void *h, f32 *i, f32 *j, f32 *k, f32 *l,
                  s32 m, s32 n, f32 o) {
    *l = (seed % 2 ? 1000 : 1) + 3;
    return seed % 3;
}
s32 func_151E564C(void) { return seed + 1; }
s32 func_151E565C(void) { return seed + 1; }
s32 func_1503195C(u8 *a, s32 b, u32 c) { return seed % 2 ? (s32)attachment : 0; }
u16 func_1505A630(f32 a, f32 b, s32 c) { return seed * 5437; }
f32 func_15144BC8(f32 x) {
    while (x >= 360)
        x -= 360;
    while (x < 0)
        x += 360;
    return x;
}
void func_1505A184(u16 a, f32 b, f32 c, f32 *x, f32 *z, f32 *y) {
    *x = 12.5f;
    *z = -19.25f;
    *y = 23.5f;
}
u8 *func_150A3194(s32 a, s32 b, s32 c, s32 d, s32 e) { return seed % 2 ? attachment + 104 : 0; }
f32 sqrtf(f32 x) { return __builtin_sqrtf(x); }
static void exit32(int code) {
    __asm__ volatile("int $0x80" ::"a"(1), "b"(code) : "memory");
    __builtin_unreachable();
}
void _start(void) {
    u32 n = next();
    for (u32 j = 0; j < n; j++) {
        s32 args[10];
        op = next();
        seed = next();
        absent = next();
        calls = 0;
        take(args, 40);
        take(D_800CC2D0, sizeof(D_800CC2D0));
        take(attachment, 512);
        take(route, 128);
        take(nodes, 256);
        u8 *a = D_800CC2D0[1].data;
        *(u8 **)(a + 0x31c) = (*(u32 *)(a + 0x31c)) ? attachment : 0;
        D_8008FD8C = seed % 4;
        D_800E0BB8[1] = 0x85;
        D_80087298 = D_8008729C = 0;
        D_800D3840 = 3 + seed % 3;
        counts[0] = counts[1] = counts[2] = seed % 11;
        u32 result = func_15099C14(1, op, args);
        u32 observed[] = {result,        a[0x213],   a[0x275],  *(u16 *)(a + 0x22c),
                          D_800E0BB8[1], D_80087298, D_8008729C};
        for (int k = 0; k < 7; k++)
            if (observed[k] != next()) {
                u32 info[] = {j, op, seed, k, observed[k]};
                __asm__ volatile("int $0x80" ::"a"(4), "b"(1), "c"(info), "d"(20) : "memory");
                exit32(1);
            }
    }
    exit32(0);
}"""
with tempfile.TemporaryDirectory(dir="/tmp") as folder:
    p = Path(folder)
    (p / "candidate.h").write_text(header)
    (p / "fixture.c").write_text(fixture)
    (p / "cases.bin").write_bytes(struct.pack("<I", len(cases)) + trace)
    for opt in ["-O0", "-O2"]:
        cmd = [
            str(root / v) if v.startswith("conker/") else v for v in native_command(opt)
        ]
        cmd += [
            "-I.",
            "-fno-strict-aliasing",
            "-Wno-error=maybe-uninitialized",
            "-Wno-unused-variable",
            "-Wno-unused-function",
            "-fno-builtin",
            "-fno-math-errno",
            "fixture.c",
            "-o",
            "native",
        ]
        sp.run(cmd, cwd=p, check=True)
        res = sp.run([p / "native"], cwd=p, capture_output=True)
        if res.stdout:
            j, op, seed, k, v = struct.unpack("<5I", res.stdout)
            print(
                j,
                hex(op),
                seed,
                k,
                hex(v),
                hex(
                    struct.unpack_from(
                        "<I",
                        trace,
                        (j + 1) * (12 + 40 + 3248 + 512 + 128 + 256 + 28) - 28 + k * 4,
                    )[0]
                ),
            )
        res.check_returncode()
        print(opt, len(cases), len(trace))
