"""Verify modes 0, 3 and 4 region emission with deterministic clock and random draws."""

import random
import struct
import unittest
from pathlib import Path

REGION, SP = 0x121000, 0x210000
MEASURE, POINT, CLOCK, RANDOM = 0x1514462C, 0x15008340, 0x10024770, 0x150ADA20
RESET, LEAF, EMIT = 0x1510F800, 0x1510FD20, 0x15132A4C


def fp(x):
    return struct.unpack(">f", struct.pack(">f", x))[0]


def bits(x):
    return struct.unpack(">I", struct.pack(">f", x))[0]


def words(*values):
    return struct.pack(">" + "I" * len(values), *values)


MODELS_ZERO = (72, 73, 74, 75, 76, 78, 79, 80, 81)
MODELS = (118, 119, 120, 121, 83, 62, 61, 57, 2, 3, 78, 79, 80, 81)


def cases(mode=3):
    rng = random.Random(800)
    for i in range(256):
        density = [-1, 0, 0.5, 1, 1.0001, 2, 2.5, 4][i % 8]
        density = fp(density)
        remaining = fp(
            fp((5000000 if mode == 3 else 500000) * density)
            * fp(2e-7 if mode == 3 else 2e-6)
        )
        rows = []
        while remaining > 1:
            x, z, top, bottom = [fp(rng.uniform(-200, 200)) for _ in range(4)]
            if i % 13 == 0:
                top = bottom
            draws = [
                (rng.getrandbits(32), rng.getrandbits(32))
                for _ in range(10 if mode == 3 else 11)
            ]
            unit = [fp(((a * b) & 65535) * fp(1 / 65535)) for a, b in draws]
            span = fp(top - bottom)
            y = fp(fp(unit[0] * fp(span * 0.5)) + fp(bottom + fp(span * 0.25)))
            distance = min(abs(fp(y - top)), abs(fp(y - bottom)))
            radius = fp(fp(fp(unit[1] * 0.75) + 0.25) * distance)
            model = 83
            if mode == 4:
                model = MODELS[((draws[9][0] * draws[9][1]) & 0xFFFFFFFF) % 14]
            if mode == 0:
                model = MODELS_ZERO[((draws[9][0] * draws[9][1]) & 0xFFFFFFFF) % 9]
            small = mode == 4 or (mode == 0 and model in (72, 75, 78, 79, 80, 81))
            scale = fp(fp(unit[-1] * 0.25) + (0.5 if small else 1))
            if model == 57:
                scale = fp(scale * fp(0.35))
            values = [
                1,
                1,
                scale,
                scale,
                *[fp(t * 360) for t in unit[4:7]],
                1,
                1,
                1,
                x,
                y,
                z,
                fp(fp(unit[2] * 2) * fp(3.1415927)),
                y,
                fp(fp(unit[3] * fp(0.013)) + fp(0.00500000035)),
                fp(unit[7] * fp(1.6)),
                0,
                fp(unit[8] * fp(1.6)),
                radius,
            ]
            rows.append(([x, z, top, bottom], draws, values, model))
            remaining = fp(remaining - 1)
        yield density, rows


class RegionEmissionTests(unittest.TestCase):
    def test_mode_zero(self):
        self.check_mode(0)

    def test_mode_three(self):
        self.check_mode(3)

    def test_mode_four(self):
        self.check_mode(4)

    def check_mode(self, mode):
        entry, start, end = {
            0: (0x1500C2F0, 0x397A0, 0x39D80),
            3: (0x1500D3AC, 0x3A85C, 0x3AD78),
            4: (0x1500D8C8, 0x3AD78, 0x3B338),
        }[mode]
        draws_per_row = 10 if mode == 3 else 11
        seen = set()
        try:
            from unicorn import (
                UC_ARCH_MIPS,
                UC_HOOK_CODE,
                UC_MODE_BIG_ENDIAN,
                UC_MODE_MIPS32,
                Uc,
            )
            from unicorn.mips_const import (
                UC_MIPS_REG_A0,
                UC_MIPS_REG_PC,
                UC_MIPS_REG_RA,
                UC_MIPS_REG_SP,
                UC_MIPS_REG_V0,
            )
        except ImportError:
            self.skipTest("Requires Unicorn")
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

        root = Path(__file__).resolve().parents[2] / "conker"
        image, binary = root / "build/conker.us.elf", root / "conker.us.bin"
        if not image.exists() or not binary.exists():
            self.skipTest("Requires local build and retail image")
        elf, rom = image.read_bytes(), binary.read_bytes()

        def linked(addr, n):
            p = elf_slot_offset(elf, addr, n)
            return elf[p : p + n]

        code = linked(entry, end - start)
        self.assertEqual(code, rom[start:end])
        self.assertEqual(linked(0x80082F28 + mode * 4, 4), words(entry))
        cpu = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        cpu.mem_map(0, 0x220000)
        cpu.mem_map(0x15000000, 0x200000)
        cpu.mem_map(0x10024000, 4096)
        cpu.mem_write(entry, code)
        cpu.mem_write(0x9616C, linked(0x8009616C, 28))

        if mode == 4:
            cpu.mem_write(0x96188, linked(0x80096188, 32))
            table = linked(0x80096104, 28)
            self.assertEqual(table, struct.pack(">14H", *MODELS))
            cpu.mem_write(0x96104, table)

        if mode == 0:
            cpu.mem_write(0x96120, linked(0x80096120, 28))
            table = linked(0x800960F0, 18)
            self.assertEqual(table, struct.pack(">9H", *MODELS_ZERO))
            cpu.mem_write(0x960F0, table)

        def observe(u, pc, size, data):
            args = [u.reg_read(UC_MIPS_REG_A0 + j) for j in range(4)]
            sp = u.reg_read(UC_MIPS_REG_SP)
            self.assertEqual(sp, SP - (280 if mode != 4 else 312))
            events.append(pc)
            if pc == MEASURE:
                self.assertEqual(args[0], REGION)
                return
            point, draws, values, model = rows[events.count(POINT) - 1]
            if pc == POINT:
                self.assertEqual(args[0], REGION)
                last = struct.unpack(">I", u.mem_read(sp + 16, 4))[0]
                for addr, value in zip(args[1:] + [last], point):
                    u.mem_write(addr, words(bits(value)))
            elif pc in (CLOCK, RANDOM):
                index = (events.count(pc) - 1) % draws_per_row
                u.reg_write(UC_MIPS_REG_V0, draws[index][pc == RANDOM])
            elif pc == RESET:
                self.assertEqual(args[0], 0)
            elif pc == LEAF:
                self.assertEqual(args[:2], [int(v) & 0xFFFFFFFF for v in point[:2]])
                u.reg_write(UC_MIPS_REG_V0, 0x123400)
            elif pc == EMIT:
                self.assertEqual(args, [sp + (148 if mode != 4 else 180), 3, 255, 0])
                self.assertEqual(u.mem_read(sp + 16, 8), words(255, 1))
                block = u.mem_read(args[0], 120)
                self.assertEqual(block[:80], words(*map(bits, values)))
                self.assertEqual(
                    block[80:89],
                    struct.pack(">IHHB", 23872 if mode == 0 else 19776, 300, model, 0),
                )
                seen.add(model)
                self.assertEqual(
                    block[92:105],
                    words(0x123400) + bytes([255, 14]) + bytes(6) + bytes([2]),
                )
                self.assertEqual(block[106], 0)
                self.assertEqual(block[108:113], bytes(5))
                self.assertEqual(block[114:118], struct.pack(">HH", 1, 255))

        for addr in [MEASURE, POINT, CLOCK, RANDOM, RESET, LEAF, EMIT]:
            cpu.mem_write(addr, words(0x03E00008, 0))
            cpu.hook_add(UC_HOOK_CODE, observe, None, addr, addr)
        cpu.mem_write(MEASURE, words(0x3C080012, 0x03E00008, 0xC5000000))
        cpu.mem_write(0x120000, words(bits(5000000 if mode == 3 else 500000)))
        for density, rows in cases(mode):
            events = []
            cpu.reg_write(UC_MIPS_REG_A0, REGION)
            cpu.reg_write(UC_MIPS_REG_A0 + 1, bits(density))
            cpu.reg_write(UC_MIPS_REG_SP, SP)
            cpu.reg_write(UC_MIPS_REG_RA, entry + 2048)
            cpu.emu_start(entry, entry + 2048, count=3000)
            self.assertEqual(cpu.reg_read(UC_MIPS_REG_PC), entry + 2048)
            self.assertEqual(cpu.reg_read(UC_MIPS_REG_SP), SP)
            self.assertEqual(
                events,
                [MEASURE]
                + ([POINT] + [CLOCK, RANDOM] * draws_per_row + [RESET, LEAF, EMIT])
                * len(rows),
            )

        if mode == 4:
            self.assertEqual(seen, set(MODELS))
        if mode == 0:
            self.assertEqual(seen, set(MODELS_ZERO))
