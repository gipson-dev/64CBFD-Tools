"""Mode one region descriptor and child payload checks."""

import random
import struct
import unittest
from pathlib import Path

from tools.tests.test_game_region_emission import (
    CLOCK,
    LEAF,
    MEASURE,
    POINT,
    RANDOM,
    REGION,
    RESET,
    SP,
    bits,
    fp,
    words,
)

ENTRY, EMIT, COPY, CHILD = 0x1500C8D0, 0x15130280, 0x10022EC0, 0x130000


def cases(order=">"):
    rng = random.Random(823)
    for i in range(256):
        density = fp([-1, 0, 0.5, 1, 1.0001, 2, 2.5, 4][i % 8])
        left = fp(fp(500000 * density) * fp(2e-6))
        rows = []
        while left > 1:
            draws = [rng.getrandbits(32) for _ in range(23)]
            x, z, top, bottom = [fp(rng.uniform(-200, 200)) for _ in range(4)]
            if i % 13 == 0:
                top = bottom
            products = [
                (draws[k] * draws[k + 1]) & 0xFFFFFFFF
                for k in (0, 3, 5, 7, 9, 11, 15, 17, 19, 21)
            ]
            u = [fp((v & 65535) * fp(1 / 65535)) for v in products]
            size = fp(fp(u[0] * 350) + 50)
            palette = 88 if draws[2] & 1 else 64
            if palette == 64:
                size = fp(size * fp(0.7))
            width, height = [fp(fp(fp(v * 0.25) + fp(0.2)) * size) for v in u[4:6]]
            flags = 0x3C000 | ((draws[13] & 1) << 6) | ((draws[14] & 1) << 7)
            span = fp(top - bottom)
            y = fp(fp(u[6] * fp(span * 0.5)) + fp(bottom + fp(span * 0.25)))
            dist = min(abs(fp(y - bottom)), abs(fp(y - top)))
            radius = fp(fp(fp(u[7] * 0.75) + 0.25) * dist)
            angle = fp(fp(u[8] * 2) * fp(3.1415927))
            rate = fp(fp(u[9] * fp(0.013)) + fp(0.00500000035))
            payload = struct.pack(
                order + "f4B4f",
                size,
                0,
                0,
                products[2] % 4 + 2,
                products[3] % 4 + 2,
                width,
                height,
                1,
                1,
            )
            desc = struct.pack(
                order + "IIHHII10B3H13fII6B",
                0x200005,
                0,
                0x4403,
                300,
                0,
                0,
                0,
                0,
                0,
                255,
                0,
                0,
                0,
                50 + products[1] % 101,
                255,
                palette,
                1,
                255,
                1,
                1,
                size,
                size,
                x,
                y,
                z,
                0,
                0,
                0,
                angle,
                y,
                rate,
                radius,
                flags,
                0x123400,
                6,
                8,
                23,
                255,
                255,
                0,
            )
            rows.append(
                (draws, [x, z, top, bottom], payload, desc, (i // 8 + len(rows)) % 2)
            )
            left = fp(left - 1)
        yield density, rows


class RegionOneTest(unittest.TestCase):
    def test_mode_one(self):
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
        if (
            not (root / "build/conker.us.elf").exists()
            or not (root / "conker.us.bin").exists()
        ):
            self.skipTest("Requires local build and retail image")
        elf = (root / "build/conker.us.elf").read_bytes()

        def linked(addr, n):
            p = elf_slot_offset(elf, addr, n)
            return elf[p : p + n]

        code = linked(ENTRY, 1404)
        self.assertEqual(code, (root / "conker.us.bin").read_bytes()[0x39D80:0x3A2FC])
        self.assertEqual(linked(0x80082F2C, 4), words(ENTRY))
        cpu = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        cpu.mem_map(0, 0x220000)
        cpu.mem_map(0x15000000, 0x200000)
        cpu.mem_map(0x10022000, 0x3000)
        cpu.mem_write(ENTRY, code)
        cpu.mem_write(0x9613C, linked(0x8009613C, 28))

        def observe(c, pc, size, data):
            a, b, d, e = [c.reg_read(UC_MIPS_REG_A0 + j) for j in range(4)]
            sp = c.reg_read(UC_MIPS_REG_SP)
            self.assertEqual(sp, SP - 288)
            addr, value = next(expected)
            self.assertEqual(pc, addr)
            if pc == MEASURE:
                self.assertEqual(a, REGION)
            elif pc in (CLOCK, RANDOM):
                c.reg_write(UC_MIPS_REG_V0, value)
            elif pc == POINT:
                self.assertEqual(a, REGION)
                for p, x in zip(
                    [b, d, e, int.from_bytes(c.mem_read(sp + 16, 4), "big")], value
                ):
                    c.mem_write(p, words(bits(x)))
            elif pc == RESET:
                self.assertEqual(a, 0)
            elif pc == LEAF:
                self.assertEqual([a, b], [int(v) & 0xFFFFFFFF for v in value[:2]])
                c.reg_write(UC_MIPS_REG_V0, 0x123400)
            elif pc == EMIT:
                desc, success = value
                self.assertEqual((b, d, e), (2, 0, 28))
                self.assertEqual(c.mem_read(sp + 16, 8), words(255, 1))
                self.assertEqual(c.mem_read(a, len(desc)), desc)
                c.reg_write(UC_MIPS_REG_V0, CHILD if success else 0)
            else:
                self.assertEqual((a, d), (CHILD + 168, 28))
                self.assertEqual(c.mem_read(b, 24), value)
                c.mem_write(a, bytes(c.mem_read(b, d)))

        for addr in (MEASURE, POINT, CLOCK, RANDOM, RESET, LEAF, EMIT, COPY):
            cpu.mem_write(addr, words(0x03E00008, 0))
            cpu.hook_add(UC_HOOK_CODE, observe, None, addr, addr)
        cpu.mem_write(MEASURE, words(0x3C080012, 0x03E00008, 0xC5000000))
        cpu.mem_write(0x120000, words(bits(500000)))
        for density, rows in cases():
            seq = [(MEASURE, None)]
            for draws, point, payload, desc, success in rows:
                seq.extend(
                    zip(
                        [CLOCK, RANDOM, RANDOM] + [CLOCK, RANDOM] * 5 + [RANDOM] * 2,
                        draws[:15],
                    )
                )
                seq.append((POINT, point))
                seq.extend(zip([CLOCK, RANDOM] * 4, draws[15:]))
                seq.extend([(RESET, None), (LEAF, point), (EMIT, (desc, success))])
                if success:
                    seq.append((COPY, payload))
            expected = iter(seq)
            for reg, val in [
                (UC_MIPS_REG_A0, REGION),
                (UC_MIPS_REG_A0 + 1, bits(density)),
                (UC_MIPS_REG_RA, ENTRY + 2048),
                (UC_MIPS_REG_SP, SP),
            ]:
                cpu.reg_write(reg, val)
            cpu.emu_start(ENTRY, ENTRY + 2048, count=3000)
            self.assertEqual(cpu.reg_read(UC_MIPS_REG_PC), ENTRY + 2048)
            self.assertEqual(cpu.reg_read(UC_MIPS_REG_SP), SP)
            self.assertIsNone(next(expected, None))
