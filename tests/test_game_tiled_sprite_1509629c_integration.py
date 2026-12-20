"""Drive the sprite draft from the retail draw callback through the texture loader."""
import hashlib
from pathlib import Path
import struct
import unittest

from tools.tests.test_game_tiled_sprite_1509629c_owner import BOUND_SHA256, DIVISION_SHA256, OUT
from tools.experiments.tiled_sprite_trace import ENTRY, LOAD_TILE

DRAW = 0x15169A48
BASE = 0x15000000
RETURN = 0x151FFFF0
CURSOR = 0x80100000
STATE = 0x80110000
STACK = 0x180000


def sprite_cases(rom, body):
    import unicorn as uc
    from unicorn import mips_const as r

    cpu = uc.Uc(uc.UC_ARCH_MIPS, uc.UC_MODE_BIG_ENDIAN | uc.UC_MODE_MIPS32)
    cpu.mem_map(0, 0x200000)
    cpu.mem_map(BASE, 0x200000)
    cpu.mem_write(0x82B20, rom[0x2275E0:0x2575E0])
    for lo, hi in ((DRAW, 0x15169C70), (LOAD_TILE, 0x1509563C)):
        cpu.mem_write(lo, rom[lo - BASE + 0x2D4B0:hi - BASE + 0x2D4B0])
    cpu.mem_write(ENTRY, body)
    calls = []

    def record(machine, pc, size, data):
        a = tuple(machine.reg_read(r.UC_MIPS_REG_A0 + i) for i in range(4))
        sp = machine.reg_read(r.UC_MIPS_REG_SP)
        if pc == ENTRY:
            calls.append((pc, a, bytes(machine.mem_read(sp + 16, 32))))
            return
        if pc == LOAD_TILE:
            calls.append((pc, a[0], struct.unpack(">IBxHHBB", machine.mem_read(a[1] & 0x1FFFFF, 12)),
                          bytes(machine.mem_read(sp + 16, 20))))
            return
        if pc == 0x1510D0EC:
            calls.append((pc, a))
            result = 0x80140000 + 64 * a[0]
        else:
            # Combiner and render-mode setup are outside the tile path.
            calls.append((pc, a[:2]))
            result = a[0] + 8
        machine.reg_write(r.UC_MIPS_REG_V0, result)
        machine.reg_write(r.UC_MIPS_REG_PC, machine.reg_read(r.UC_MIPS_REG_RA))

    for pc in (ENTRY, LOAD_TILE, 0x1510D0EC, 0x1513F4E4, 0x15142FBC):
        cpu.hook_add(uc.UC_HOOK_CODE, record, begin=pc, end=pc)
    for case in range(517):
        calls.clear()
        flags = case & 63
        fmt, size = ((0, 2), (2, 0), (2, 1), (3, 1), (4, 0), (5, 2), (0, 3), (3, 2))[(case >> 6) % 8]
        sx = (1024, 4096, 6000, 8192)[case % 4]
        sy = (2048, 4096, 5120, 7100)[case // 4 % 4]
        w, h = ((45, 21), (32, 16), (65, 47), (13, 16))[case // 8 % 4]
        if case == 512:
            sx = 0
        if case == 513:
            sy = 0
        if case in (514, 516):
            w = 0
        if case in (515, 516):
            h = 0
        state = bytearray(76)
        struct.pack_into(">II", state, 16, STATE + 128, STATE + 160)
        struct.pack_into(">h", state, 38, (case % 4) << 8)
        struct.pack_into(">ffhhhhHH", state, 44, -8.25 if case & 1 else 55.5,
                         -0.75 if case & 2 else 90.25, case % 13 - 5, case % 7 - 2, sx, sy, w, h)
        state[66:74] = bytes((128, 192, 96, 255, 0, 1, 2, flags))
        cpu.mem_write(0x110000, bytes(state))
        for offset in (128, 160):
            cpu.mem_write(0x110000 + offset, struct.pack(">IBxHHBB", 300, 4, 32, 16, fmt, size))
        cpu.mem_write(0x100000, b"Z" * 4096)
        cpu.mem_write(0xD2C90, bytes(20))
        for reg, value in ((r.UC_MIPS_REG_A0, CURSOR), (r.UC_MIPS_REG_A1, STATE),
                           (r.UC_MIPS_REG_A2, 0), (r.UC_MIPS_REG_SP, STACK), (r.UC_MIPS_REG_RA, RETURN)):
            cpu.reg_write(reg, value)
        cpu.emu_start(DRAW, RETURN, count=40000)
        end = cpu.reg_read(r.UC_MIPS_REG_V0)
        if (cpu.reg_read(r.UC_MIPS_REG_PC) != RETURN or cpu.reg_read(r.UC_MIPS_REG_SP) != STACK
                or not CURSOR <= end <= CURSOR + 4096):
            raise AssertionError((case, hex(cpu.reg_read(r.UC_MIPS_REG_PC)), hex(end)))
        if sx and sy:
            entry = next(i for i, event in enumerate(calls) if event[0] == ENTRY)
            tile_flags = ((flags & 16) >> 4) | ((flags & 12) >> 1)
            arguments = struct.pack(">ff6i", -8.25 if flags & 1 else 55.5,
                                    -0.75 if flags & 2 else 90.25, w, h, tile_flags,
                                    case % 13 - 5, case % 7 - 2, case % 4)
            scales = struct.unpack(">II", struct.pack(">ff", sx, sy))
            if calls[entry][1][1:] != (STATE + 128, *scales) or calls[entry][2] != arguments:
                raise AssertionError(("callback arguments", case))
            border = 2 if flags & 16 else 0
            width, height = 32 - border, 16 - border
            columns, rows = (w + width - 1) // width, (h + height - 1) // height
            tiles = [event[2] for event in calls[entry + 1:] if event[0] == LOAD_TILE]
            expected = []
            for col in range(columns):
                tile_width = min(width, w - col * width) + border
                for row in range(rows):
                    tile_height = 16 if row else h - (rows - 1) * height + border
                    index = 300 + (case % 4) * columns * rows + col * rows + row
                    expected.append((index, 1, tile_width, tile_height, fmt, size))
            if tiles != expected:
                raise AssertionError(("tile sequence", case, tiles, expected))
        if bytes(cpu.mem_read(end - 0x80000000, CURSOR + 4096 - end)) != b"Z" * (CURSOR + 4096 - end):
            raise AssertionError(("write beyond cursor", case))
        yield tuple(calls), end, bytes(cpu.mem_read(0x100000, 4096)), bytes(cpu.mem_read(0xD2C90, 20))


class SpriteIntegration(unittest.TestCase):
    def test_draw_and_load(self):
        try:
            import unicorn
        except ImportError:
            self.skipTest("Requires Unicorn and the private IDO owner build")
        rom = (Path(__file__).resolve().parents[2] / "conker/conker.us.bin").read_bytes()
        retail = rom[0xC374C:0xC3DE4]

        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
        elf = (OUT.parent / "conker.us.elf").read_bytes()
        for lo, hi in ((DRAW, 0x15169C70), (LOAD_TILE, 0x15094FE8), (0x15095060, 0x1509563C)):
            pos = elf_slot_offset(elf, lo, hi - lo)
            self.assertEqual(elf[pos:pos + hi - lo], rom[lo - BASE + 0x2D4B0:hi - BASE + 0x2D4B0])
        jal = 0x0C000000 | ((ENTRY >> 2) & 0x3FFFFFF)
        self.assertEqual([BASE + 4*i for i, (word,) in enumerate(
            struct.iter_unpack(">I", rom[0x2D4B0:0x22D4B0])) if word == jal], [0x15169C48])
        for file, digest in (("bound.bin", BOUND_SHA256), ("division.bin", DIVISION_SHA256)):
            with self.subTest(file=file):
                candidate = (OUT / file).read_bytes()
                self.assertEqual(hashlib.sha256(candidate).hexdigest(), digest)
                self.check_renderer(rom, retail, candidate)

    def check_renderer(self, rom, retail, candidate):
        total = 0
        for case, (expected, actual) in enumerate(zip(sprite_cases(rom, retail),
                                                      sprite_cases(rom, candidate), strict=True)):
            self.assertEqual(expected, actual, case)
            calls = [event[0] for event in actual[0]]
            if case in (512, 513):
                self.assertEqual(calls, [])
                self.assertEqual(actual[1], CURSOR)
                continue
            self.assertEqual(calls.count(ENTRY), 1)
            self.assertEqual(calls.count(LOAD_TILE), calls.count(0x1510D0EC))
            if case >= 514:
                self.assertEqual(calls.count(LOAD_TILE), case & 1)
                self.assertEqual(actual[1], actual[0][-1][1][0])
                continue
            self.assertGreater(calls.count(LOAD_TILE), case & 1)
            total += calls.count(LOAD_TILE)
        self.assertEqual(total, 2688)
        # Removing the full-row restore must be visible at the next loader call.
        broken = bytearray(candidate)
        self.assertEqual(struct.unpack_from(">I", broken, 390 * 4)[0], 0xA7B900E8)
        struct.pack_into(">I", broken, 390 * 4, 0)
        with self.assertRaisesRegex(AssertionError, "tile sequence"):
            next(sprite_cases(rom, bytes(broken)))
