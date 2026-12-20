"""Mode two region descriptor and child payload checks."""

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

ENTRY, EMIT, COPY, CHILD = 0x1500CE4C, 0x1513D2F0, 0x10022EC0, 0x130000


def cases(order=">"):
    rng = random.Random(824)
    for i in range(256):
        density = fp([-1, 0, 0.5, 1, 1.0001, 2, 2.5, 4][i % 8])
        left = fp(fp(5000000 * density) * fp(2e-7))
        rows = []
        while left > 1:
            draws = [rng.getrandbits(32) for _ in range(22)]
            x, z, top, bottom = [fp(rng.uniform(-200, 200)) for _ in range(4)]
            if i % 13 == 0:
                top = bottom
            products = [(draws[k] * draws[k + 1]) & 0xFFFFFFFF for k in range(0, 22, 2)]
            u = [fp((v & 65535) * fp(1 / 65535)) for v in products]
            size = fp(fp(u[0] * 12) + 10)
            span = fp(top - bottom)
            y = fp(fp(u[1] * fp(span * 0.5)) + fp(bottom + fp(span * 0.25)))
            dist = min(abs(fp(y - bottom)), abs(fp(y - top)))
            radius = fp(fp(fp(u[2] * 0.75) + 0.25) * dist)
            angle = fp(fp(u[3] * 2) * fp(3.1415927))
            rate = fp(fp(u[4] * fp(0.013)) + fp(0.00500000035))
            payload = struct.pack(order + "7f", y, radius, angle, rate, u[5], 0, u[6])
            desc = struct.pack(
                order + "BBhh2xII4B11fI4BI",
                87,
                0,
                0x3B03,
                300,
                0,
                0,
                255,
                255,
                255,
                255,
                size,
                size,
                x,
                y,
                z,
                *(fp(q * 360) for q in u[7:10]),
                0,
                0,
                0,
                0x37C0000,
                100 + products[10] % 156,
                255,
                0,
                6,
                0x123400,
            )
            rows.append(
                (draws, [x, z, top, bottom], payload, desc, (i // 8 + len(rows)) % 2)
            )
            left = fp(left - 1)
        yield density, rows


class RegionTwoTest(unittest.TestCase):
    def test_mode_two(self):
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

        code = linked(ENTRY, 1376)
        self.assertEqual(code, (root / "conker.us.bin").read_bytes()[0x3A2FC:0x3A85C])
        self.assertEqual(linked(0x80082F30, 4), words(ENTRY))
        cpu = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        cpu.mem_map(0, 0x220000)
        cpu.mem_map(0x15000000, 0x200000)
        cpu.mem_map(0x10022000, 0x3000)
        cpu.mem_write(ENTRY, code)
        cpu.mem_write(0x96158, linked(0x80096158, 20))

        def observe(c, pc, size, data):
            a, b, d, e = [c.reg_read(UC_MIPS_REG_A0 + j) for j in range(4)]
            sp = c.reg_read(UC_MIPS_REG_SP)
            self.assertEqual(sp, SP - 280)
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
                self.assertEqual((b, d, e), (0x800A4AA0, 35, 0))
                self.assertEqual(
                    c.mem_read(sp + 16, 32), words(0, 30, 0, 3, 255, 28, 255, 1)
                )
                self.assertEqual(c.mem_read(a, 6), desc[:6])
                self.assertEqual(c.mem_read(a + 8, 68), desc[8:])
                c.reg_write(UC_MIPS_REG_V0, CHILD if success else 0)
            else:
                self.assertEqual((a, d), (CHILD + 272, 28))
                self.assertEqual(c.mem_read(b, 28), value)
                c.mem_write(a, bytes(c.mem_read(b, d)))

        for addr in (MEASURE, POINT, CLOCK, RANDOM, RESET, LEAF, EMIT, COPY):
            cpu.mem_write(addr, words(0x03E00008, 0))
            cpu.hook_add(UC_HOOK_CODE, observe, None, addr, addr)
        cpu.mem_write(MEASURE, words(0x3C080012, 0x03E00008, 0xC5000000))
        cpu.mem_write(0x120000, words(bits(5000000)))
        for density, rows in cases():
            seq = [(MEASURE, None)]
            for draws, point, payload, desc, success in rows:
                seq.extend(
                    zip(
                        [CLOCK, RANDOM],
                        draws[:2],
                    )
                )
                seq.append((POINT, point))
                seq.extend(zip([CLOCK, RANDOM] * 10, draws[2:]))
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
