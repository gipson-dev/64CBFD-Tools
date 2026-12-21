"""Compare 32-bit UBSan steering outputs with retail at two optimization levels."""

from pathlib import Path
import sys, struct, tempfile, subprocess as sp

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root))
from tools.experiments.game_actor_steering_15056b08_guest import vm, gold, base, rom
from tools.tests.test_game_projected_packet_draw import native_command


def native(buf):
    t = bytearray(buf)
    for a in range(0, len(t), 812):
        for size, offsets in [
            (
                4,
                [
                    0,
                    0x14,
                    0x18,
                    0x1C,
                    0x20,
                    0x28,
                    0x3C,
                    0x40,
                    0x44,
                    0xB8,
                    0xF4,
                    0xF8,
                    0x150,
                    0x174,
                    0x178,
                    0x1F4,
                    0x218,
                    0x25C,
                    0x2E4,
                    0x31C,
                ],
            ),
            (2, [0x76, 0x78, 0x7A, 0x84, 0x1A4, 0x1A6, 0x1A8, 0x21C, 0x22C, 0x22E]),
        ]:
            for off in offsets:
                i = a + off
                t[i : i + size] = t[i : i + size][::-1]
    return t


n = 8192
trace = bytearray(struct.pack("<I", n))
for i in range(0x99450, 0x99468, 4):
    trace.extend(rom[i + 0x1A4AC0 : i + 0x1A4AC4][::-1])
trace.extend(rom[0x99A3C + 0x1A4AC0 : 0x99A3E + 0x1A4AC0])


def snapshot(read):
    trace.extend(
        native(read(base, 812 * 6))
        + b"".join(read(0x101000 + i * 2, 2)[::-1] for i in range(32))
        + read(0xCC264, 2)[::-1]
        + read(0x110017, 3)
    )


run, vis = vm(gold, snapshot)
expected = bytearray()
for i in range(n):
    _, _, out = run(i)
    expected += native(out[: 812 * 6]) + out[812 * 26 : 812 * 26 + 1024]
assert len(vis) == 40
owner = Path(sys.argv[1]) if len(sys.argv) > 1 else root / "conker/src/game_83300.c"
text = owner.read_text()
body = text[
    text.index("extern f32 D_80099450,") : text.index("#undef MOTION_PATH")
    + len("#undef MOTION_PATH")
]
header = """#include <ultra64.h>
#include "functions.h"
#include "variables.h"
void func_15056A00(void *, u8, u8);
u8 func_150599C8(struct127 *, u8, u16);
void func_1505A250(f32, f32, f32, f32 *, f32 *);
void func_1505A3A8(f32, void *, f32, f32, u8);
""" + body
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
static void emit(void *p, u32 n) {
    while (n) {
        s32 rc = 4;
        __asm__ volatile("int $0x80" : "+a"(rc) : "b"(1), "c"(p), "d"(n) : "memory");
        if (rc <= 0)
            __builtin_trap();
        n -= rc;
        p = (u8 *)p + rc;
    }
}
struct127 D_800CC2D0[26];
struct127 *D_800D154C;
struct124 *D_800D1C90[187], settings;
s16 D_80099A3C[8], D_800CC264;
u8 D_800BE9A0 = 3, D_800C3638, D_800C3E78;
s32 D_800BE9F0, D_800D1548;
f32 D_80099450, D_80099454, D_80099458, D_8009945C, D_80099460, D_80099464;
f32 D_800CC2E4, D_800CC2E8[1], D_800CC2EC;
static MotionPoint points[8];
static s32 table[1];
static u8 count;
s32 *D_800D2104 = table;
u8 *D_800D2108 = &count;
static u8 attached[1024] __attribute__((aligned(16)));
static u32 seed;
s32 func_1507BB28(s32 a, s32 b) { return 0x80200000 + 256 * a + b; }
s32 func_150229E4(struct127 *a) { return seed % 2; }
void func_1507BC14(struct127 *a) {}
void func_1505841C(struct127 *a, f32 b) {}
s32 func_1505693C(struct127 *a, s32 b) { return seed % 5 != 1; }
f32 func_1505A72C(struct127 *a, struct127 *b) { return 100; }
void func_1505A184(u16 a, f32 b, f32 c, f32 *x, f32 *z, f32 *y) {
    *x = 13.25f;
    *z = -22.5f;
    *y = 4.75f;
}
u16 func_1505A630(f32 a, f32 b, s32 c) { return seed * 437; }
#define VIEW_ARGS f32 a[4][4], f32 b, f32 c, f32 d, f32 e, f32 f, f32 g, f32 h, f32 i, f32 j
void func_15047390(VIEW_ARGS) {}
s32 func_15049440(VIEW_ARGS) { return seed % 2; }
u8 func_15059B54(struct127 *a, u16 b) {
    a->unk76 = seed;
    return seed % 128;
}
u8 func_150599C8(struct127 *a, u8 b, u16 c) { return seed % 128; }
void func_15056A00(void *a, u8 b, u8 c) {}
void func_1504C9E4(struct127 *a, s8 b, u8 c) {}
void func_1505A250(f32 a, f32 b, f32 c, f32 *d, f32 *e) {
    *d = -5.25f;
    *e = 2.5f;
}
void func_1505A3A8(f32 a, void *b, f32 c, f32 d, u8 e) {}
f32 fabsf(f32 a) { return __builtin_fabsf(a); }
f32 sqrtf(f32 a) { return __builtin_sqrtf(a); }
void _start(void) {
    u32 n = next();
    take(&D_80099450, 4);
    take(&D_80099454, 4);
    take(&D_80099458, 4);
    take(&D_8009945C, 4);
    take(&D_80099460, 4);
    take(&D_80099464, 4);
    take(D_80099A3C, 2);
    table[0] = (s32)points;
    for (seed = 0; seed < n; seed++) {
        struct127 *a = &D_800CC2D0[5];
        take(D_800CC2D0, 812 * 6);
        take(points, 64);
        take(&D_800CC264, 2);
        take((u8 *)&settings + 0x17, 3);
        D_800D1C90[a->id] = &settings;
        D_800C3638 = seed % 31 == 0;
        D_800C3E78 = seed % 7 != 1;
        D_800BE9F0 = seed % 3 ? 38 : 0;
        D_800D154C = a;
        D_800D1548 = seed;
        count = seed % 47 ? 7 : 0;
        D_800CC2E4 = D_800CC2D0[0].x_position;
        D_800CC2E8[0] = D_800CC2D0[0].y_position;
        D_800CC2EC = D_800CC2D0[0].z_position;
        for (int i = 0; i < 1024; i++)
            attached[i] = 0;
        for (int i = 0; i < 4; i++)
            D_800CC2D0[i].unk31C = (void *)(attached + 256 * i);
        func_15056B08(a);
        for (int i = 0; i < 4; i++)
            D_800CC2D0[i].unk31C = (void *)(0x80120000u + 256 * i);
        emit(D_800CC2D0, 812 * 6);
        emit(attached, 1024);
    }
    __asm__ volatile("int $0x80" ::"a"(1), "b"(0) : "memory");
    __builtin_unreachable();
}
"""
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
        print(opt, res.returncode, len(res.stdout), len(expected), len(vis))
        if res.stdout != expected:
            from collections import Counter

            dif = Counter(
                hex(j % 5896 - 4060)
                for j, (a, b) in enumerate(zip(expected, res.stdout))
                if a != b
            )
            print(
                dif.most_common(20),
                next(
                    (
                        (j // 5896, hex(j % 5896 - 4060), a, b)
                        for j, (a, b) in enumerate(zip(expected, res.stdout))
                        if a != b
                    ),
                    None,
                ),
            )
        assert res.returncode == 0 and res.stdout == expected
