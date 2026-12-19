"""Verify six-position effect creation and optional owner links."""

import itertools
import struct
import unittest
from pathlib import Path

P = struct.pack
U = struct.unpack
ENTRY = 0x15010A60
POINTS = [
    (3432, 593, -255),
    (3627, 593, 291),
    (3065, 593, 290),
    (2984, 593, -274),
    (2489, 593, 298),
    (2519, 593, -261),
]


def f(x):
    return U(">f", P(">f", x))[0]


def payload(seed, i):
    values = []
    for j in range(6):
        k = seed + 6 * i + j
        x = f((((k * 12347 + 5) * (k * 97 + 3)) & 65535) * f(1 / 65535))
        if j < 2:
            v = f((x + x) * f(3.1415927))
        elif j < 4:
            v = f(f(x * f(3.8000002)) + 2)
        else:
            v = f(f(x * f(0.110000007)) + f(0.05))
        values.append(v)
    return P(">6f", *values[:2], *values[4:], *values[2:4])


def cases():
    return itertools.product((0, 1, 37, 63, 42), range(8), range(8))


class SpawnTest(unittest.TestCase):
    def test_spawn(self):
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
        off = elf_slot_offset(elf, ENTRY, 1360)
        code = elf[off : off + 1360]
        self.assertEqual(code, (root / "conker.us.bin").read_bytes()[0x3DF10:0x3E460])
        c = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        c.mem_map(0, 0x200000)
        c.mem_map(0x15000000, 0x200000)
        c.mem_map(0x10022000, 0x3000)
        c.mem_write(ENTRY, code)
        off = elf_slot_offset(elf, 0x80096450, 100)
        c.mem_write(0x96450, elf[off : off + 100])
        self.assertEqual(c.mem_read(0x96498, 6), bytes([1, 0, 1, 0, 0, 1]))

        def read(addr, n):
            return bytes(c.mem_read(addr, n))

        def hook(cpu, pc, size, user):
            nonlocal i, k
            a, b, d, e = [cpu.reg_read(UC_MIPS_REG_A0 + j) for j in range(4)]
            stack = U(">7I", read(cpu.reg_read(UC_MIPS_REG_SP) + 16, 28))
            calls.append(pc)
            result = 0
            if pc == init:
                self.assertEqual(len(calls), 1)
            elif pc == context:
                i += 1
                self.assertEqual(a, 0)
            elif pc == leaf:
                self.assertEqual((a, b), (POINTS[i][0], POINTS[i][2] & 0xFFFFFFFF))
                result = 0x120000 + i
            elif pc == clock:
                result = k * 12347 + 5
            elif pc == random:
                result = k * 97 + 3
                k += 1
            elif pc == primary:
                self.assertEqual((b, d, e, *stack[:2]), (3, 255, 24, 255, 1))
                self.assertEqual(
                    read(a, 80),
                    P(">20f", *[1] * 4, *[0] * 3, *[1] * 3, *POINTS[i], *[0] * 7),
                )
                self.assertEqual(read(a + 80, 9), P(">IHHB", 3328, 300, 86, 0))
                self.assertEqual(
                    read(a + 92, 13),
                    P(">I", 0x120000 + i) + bytes([255, 16, 0, 0, 0, 0, 0, 0, 2]),
                )
                self.assertEqual(read(a + 106, 1), bytes([2]))
                self.assertEqual(read(a + 108, 5), bytes(5))
                self.assertEqual(read(a + 114, 4), P(">HH", 1, 255))
                if policy & 1:
                    result = 0x110000
            elif pc == companion:
                self.assertEqual((b, d, e, stack[0]), (0, 44, 255, 1))
                self.assertEqual(read(a, 3), bytes([0, 3, 6]))
                self.assertEqual(read(a + 4, 2), P(">H", 300))
                self.assertEqual(read(a + 48, 9), P(">IIB", 9, 431, 0))
                if policy & 2:
                    result = 0x130000
            elif pc == link:
                self.assertEqual((d, e, *stack), (12, 255, 255, 255, 255, 0, 4, 255, 1))
                self.assertEqual(read(a, 5), P(">BBHB", 2, 22, 300, 0))
                self.assertEqual(read(b, 12), P(">3i", *POINTS[i]))
                if policy & 4:
                    result = 0x140000
            else:
                raw = payload(seed, i)
                exp = {
                    0x110170: raw,
                    0x130118: raw + P(">5f", *POINTS[i], 0, 0),
                    0x140018: P(">I", 0x110000 if policy & 1 else 0),
                }[a]
                self.assertEqual((d, read(b, d)), (len(exp), exp))
                copies.append((i, a))
                cpu.mem_write(a, exp)
                result = a
            cpu.reg_write(UC_MIPS_REG_V0, result)
            cpu.reg_write(UC_MIPS_REG_PC, cpu.reg_read(UC_MIPS_REG_RA))

        init, context, leaf, clock, random, primary, companion, link, copy = helpers = (
            0x150E8854,
            0x1510F800,
            0x1510FD20,
            0x10024770,
            0x150ADA20,
            0x15132A4C,
            0x1513B5E0,
            0x151602C0,
            0x10022EC0,
        )
        for pc in helpers:
            c.hook_add(UC_HOOK_CODE, hook, begin=pc, end=pc)
        for mask, policy, seed in cases():
            calls = []
            copies = []
            k = seed
            i = -1
            c.mem_write(0x96498, bytes((mask >> j) & 1 for j in range(6)))
            c.mem_write(0x130050, P(">I", 32))
            c.reg_write(UC_MIPS_REG_RA, 0x15000000)
            c.reg_write(UC_MIPS_REG_SP, 0x190000)
            c.emu_start(ENTRY, 0x15000000, count=5000)
            self.assertEqual(
                (c.reg_read(UC_MIPS_REG_PC), c.reg_read(UC_MIPS_REG_SP)),
                (0x15000000, 0x190000),
            )
            expected = [init]
            writes = []
            for j in range(6):
                expected.extend([context, leaf] + [clock, random] * 6 + [primary])
                if policy & 1:
                    expected.append(copy)
                    writes.append((j, 0x110170))
                if mask >> j & 1:
                    expected.append(companion)
                    if policy & 2:
                        expected.append(copy)
                        writes.append((j, 0x130118))
                    expected.append(link)
                    if policy & 4:
                        expected.append(copy)
                        writes.append((j, 0x140018))
            self.assertEqual((calls, copies), (expected, writes))
