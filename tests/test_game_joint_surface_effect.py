"""Check all three linked joint effect callers with deterministic engine helpers."""

import struct
import unittest
from pathlib import Path

ENTRY = 0x150CBF80


class JointSurfaceEffectTest(unittest.TestCase):
    def test_joint_surface_effect(self):
        for raw in (False, True):
            with self.subTest(raw=raw):
                self.replay(raw)

    def replay(self, raw):
        try:
            from unicorn import (
                UC_ARCH_MIPS, UC_HOOK_CODE, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32, Uc,
            )
            from unicorn.mips_const import (
                UC_MIPS_REG_A0, UC_MIPS_REG_PC, UC_MIPS_REG_V0, UC_MIPS_REG_RA,
                UC_MIPS_REG_SP,
            )
        except ImportError:
            self.skipTest("Requires Unicorn")
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

        root = Path(__file__).resolve().parents[2] / "conker"
        path = root / "build/conker.us.elf"
        rom = root / "conker.us.bin"
        if not path.exists() or not rom.exists():
            self.skipTest("Requires local build and retail image")
        elf = path.read_bytes()
        pos = elf_slot_offset(elf, ENTRY, 1720)
        code = elf[pos : pos + 1720]
        self.assertEqual(code, rom.read_bytes()[0xF9430:0xF9AE8])
        if raw:
            from tools.tests.game_surface_effect_compiler import raw_surface_effect
            code = raw_surface_effect(self, root, elf, "F9430", "func_150CBF80",
                                      code, 25, [], pool=("D_800A06C4", [0x524, 0x528]))
            self.assertEqual(code, elf[pos:pos + 1720])
        u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        for base in (0, 0x10000000, 0x15000000):
            u.mem_map(base, 0x200000)
        u.mem_write(ENTRY, code)

        constants = elf_slot_offset(elf, 0x800A0640, 140)
        span_bytes = elf[constants+132:constants+136]
        self.assertEqual(span_bytes, bytes.fromhex("415e6667"))
        self.assertEqual(span_bytes, rom.read_bytes()[0x245184:0x245188])
        u.mem_write(0xA0640, elf[constants:constants + 140])
        stack = 0x180000

        def word(value):
            return struct.pack(">I", value)

        def hook(cpu, addr, size, data):
            sp = cpu.reg_read(UC_MIPS_REG_SP)
            self.assertEqual(sp, stack - 24 - 384)
            a0, a1, a2, a3 = [cpu.reg_read(UC_MIPS_REG_A0 + j) for j in range(4)]
            calls.append(addr)
            result = 0
            if addr == 0x1504715C:
                self.assertEqual(a1, 0x80110000)
                cpu.mem_write(a0, bytes(36))
            elif addr == 0x15143134:
                self.assertEqual(a0, 0x800A0644 + 44 * index)
                self.assertEqual(a2, 0x80120000 + 27 * 64)
                cpu.mem_write(a1, struct.pack(">fff", 10, -20, 30))
            elif addr == 0x15046C80:
                self.assertEqual(cpu.mem_read(a0, 12), struct.pack(">fff", 10, 180, 30))
                self.assertEqual(word(a2), struct.pack(">f", -2020))
                cpu.mem_write(a3, struct.pack(">f", 32))
                result = int(hit)
            elif addr == 0x150CCD90:
                for ptr, channel in zip((a1, a2, a3), (11, 42, 213)):
                    cpu.mem_write(ptr, struct.pack(">f", channel + 0.5))
            elif addr == 0x1513D668:
                self.assertEqual(cpu.mem_read(a0, 1)[0], (78, 78, 77)[index])
                self.assertEqual(cpu.mem_read(a0 + 32, 4), struct.pack(">f", 42))
                self.assertEqual(cpu.mem_read(a1, 40), struct.pack(">5h", 11, 42, 213, 255, 0) * 4)
                self.assertEqual(cpu.mem_read(sp + 24, 4), word((64, 64, 178)[index]))
                self.assertEqual(cpu.mem_read(sp + 52, 8), word(255) + word(1))
                result = 0x150000 if allocated else 0
            elif addr == 0x10022EC0:
                self.assertEqual((a0, a2), (0x150128, 8))
                self.assertEqual(cpu.mem_read(a1, 2), struct.pack(">h", (120, 115, 117)[index]))
                cpu.mem_write(a0, bytes(cpu.mem_read(a1, a2)))
            elif addr == 0x150C88D0:
                self.assertEqual(cpu.mem_read(a0, 12), struct.pack(">fff", 10, 32, 30))
                self.assertEqual(cpu.mem_read(a0 + 20, 8), struct.pack(">Ihh", 12, 40, 30))
                self.assertEqual(cpu.mem_read(a0 + 28, 4), struct.pack(">f", span / 10))
                self.assertEqual(cpu.mem_read(a0 + 36, 4), struct.pack(">f", span / 25))
            elif addr == 0x1514C678:
                duration, kind = struct.unpack(">II", cpu.mem_read(sp + 24, 8))
                if kind == 17 and mutate:
                    cpu.mem_write(0xA06C4, struct.pack(">f", span))
                tint = int.from_bytes(cpu.mem_read(sp + 40, 4), "big")
                particles.append((duration, kind, bytes(cpu.mem_read(tint, 3)) if tint else None))
            cpu.reg_write(UC_MIPS_REG_V0, result)

        # Use zero for each random draw, including f0 for the floating-point helper.
        for addr in (0x1504715C, 0x15143134, 0x15046C80, 0x150CCD90, 0x150ADA20,
                     0x150ADA68, 0x1513D668, 0x10022EC0, 0x1514C678, 0x150C88D0, 0x151D5404):
            u.mem_write(addr, word(0x03E00008) + word(0x44800000 if addr == 0x150ADA68 else 0))
            u.hook_add(UC_HOOK_CODE, hook, begin=addr, end=addr)

        for index, caller in enumerate((0x1506FF78, 0x1506FFAC, 0x1506FFE0)):
            start = elf_slot_offset(elf, caller, 52)
            u.mem_write(caller, elf[start:start + 52])
            for stage, mutate in [(n, False) for n in range(5)] + [(3, True), (4, True)]:
                u.mem_write(0xA06C4, span_bytes)
                span = (index + stage) * 50.0 if mutate else struct.unpack(">f", span_bytes)[0]
                hit, allocated = stage >= 3, stage == 4
                calls, particles = [], []
                u.mem_write(0xD154C, word(0x80110000 if stage else 0))
                u.mem_write(0x1101D4, word(0x80120000 if stage > 1 else 0))
                u.mem_write(0x11007A, bytes([178, 0]))
                u.reg_write(UC_MIPS_REG_RA, ENTRY + 2048)
                u.reg_write(UC_MIPS_REG_SP, stack)
                u.emu_start(caller, ENTRY + 2048, count=1000)
                self.assertEqual(u.reg_read(UC_MIPS_REG_PC), ENTRY + 2048)
                self.assertEqual(u.reg_read(UC_MIPS_REG_SP), stack)
                self.assertEqual(calls.count(0x1504715C), int(stage > 1))
                self.assertEqual(calls.count(0x1513D668), int(hit))
                self.assertEqual(calls.count(0x10022EC0), int(allocated))
                self.assertEqual(calls.count(0x150C88D0), int(hit))
                self.assertEqual(calls.count(0x150ADA20), 5 * int(hit))
                self.assertEqual(calls.count(0x151D5404), int(hit))
                self.assertEqual(particles, [(41, 17, None), (15, 18, bytes([11, 42, 213]))] if hit else [])

    def test_native_ring(self):
        import subprocess
        import tempfile
        from tools.tests.test_game_projected_packet_draw import native_command
        from tools.tests.test_game_row_destination_fill import START

        root = Path(__file__).resolve().parents[2]
        src = (root / "conker/src/game/generated_F9430.c").read_text()
        src = src[:src.index("\n}", src.index("void func_150CBF80(")) + 2]
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "ring.c"
            exe = target.with_suffix(".elf")
            for opt in ("-O0", "-O2", "-O3"):
                for mutant in (False, True):
                    body = src.replace("ring.duration = 25;", "ring.duration = 20;") if mutant else src
                    target.write_text(body + DRIVER + START)
                    subprocess.run([*native_command(opt), "-mstackrealign", "-Wno-unused-variable",
                                    target, "-o", exe], cwd=root, check=True)
                    self.assertEqual(subprocess.run([exe], timeout=5).returncode, 2 if mutant else 0)


DRIVER = r'''
FlashPreset D_800A0640[3];
f32 D_800A06C4, D_800A06C8;
static int bad, rings, particles, hit, span;
static u8 joints[64];
static struct { u8 prefix[0x1D4]; u8 *matrix; } actor;

void func_1504715C(HeightResult71820 *surface, void *a) { surface->height = 32; }
void func_15143134(f32 *offset, f32 *out, u8 *joint) {
    FlashPoint *p = (FlashPoint *)out;
    p->x = 10; p->y = -20; p->z = 30;
}
s32 func_15046C80(f32 *p, u16 mode, f32 limit, HeightResult71820 *surface) {
    if (p[1] != 180 || limit != -2020) bad = 1;
    return hit;
}
void func_150CCD90(f32 z, f32 *r, f32 *g, f32 *b) { *r = 11; *g = 42; *b = 213; }
s32 func_150ADA20(void) { return 0; }
f32 func_150ADA68(void) { return 0.0f; }
void *memcpy(void *dst, const void *src, unsigned int size) {
    while (size--) ((u8 *)dst)[size] = ((const u8 *)src)[size];
    return dst;
}
u8 *func_1513D668(void *a, s32 b, u8 c, u8 d, u8 e, u8 f, s16 g, f32 h, f32 i,
                  s32 j, void *k, u8 l, s32 m, u8 n, s32 o) { return NULL; }
void func_1514C678(f32 x, f32 y, f32 z, f32 scale, s16 a, s16 b, s16 duration,
                   u8 kind, s32 c, f32 d, void *tint, u8 alpha) {
    u8 *rgb = tint;
    if (particles++ == 0) {
        if (kind != 17 || tint || duration != 41) bad = 1;
        D_800A06C4 = span * 50.0f;
    } else if (kind != 18 || !rgb || rgb[0] != 11 || rgb[1] != 42 || rgb[2] != 213) bad = 1;
}
void *func_150C88D0(FlashRing *r, s32 a, u8 b, s32 c) {
    rings++;
    if (particles != 1 || r->origin.x != 10 || r->origin.y != 32 || r->origin.z != 30 ||
        r->radius != 77 || r->fadeStep != span * 5 || r->step != span * 2) bad = 1;
    return NULL;
}
void func_151D5404(f32 *p, f32 a, f32 b, f32 c, s32 d, s32 e, s32 f, s32 g) {}
int run(void) {
    actor.matrix = joints;
    D_800A06C8 = 77;
    for (hit = 0; hit < 2; hit++) {
        for (span = 1; span <= 12; span++) {
            rings = particles = 0;
            D_800A06C4 = -1;
            func_150CBF80((u8 *)&actor, span % 3, 1, 255);
            if (bad || rings != hit || particles != 2 * hit) return 2;
        }
    }
    return 0;
}
'''
