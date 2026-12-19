"""Exercise moving trail contact, expiry and child emission on the linked MIPS slot."""

import itertools
import struct
import unittest
from pathlib import Path

ENTRY = 0x150F78B4
A, B = 0x110000, 0x111000
P = struct.pack


def bits(x):
    return struct.unpack(">I", P(">f", x))[0]


def cases():
    return itertools.product(
        range(8), (1, 2), (0.5, 1, 3), (0, 35, 70, 175), range(2), range(2)
    )


class MovingTrailTest(unittest.TestCase):
    def test_motion(self):
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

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
            )
        except ImportError:
            self.skipTest("Requires Unicorn")
        root = Path(__file__).resolve().parents[2] / "conker"
        if (
            not (root / "build/conker.us.elf").exists()
            or not (root / "conker.us.bin").exists()
        ):
            self.skipTest("Requires local build and retail image")
        elf = (root / "build/conker.us.elf").read_bytes()
        off = elf_slot_offset(elf, ENTRY, 1388)
        code = elf[off : off + 1388]
        self.assertEqual(code, (root / "conker.us.bin").read_bytes()[0x124D64:0x1252D0])
        c = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        c.mem_map(0, 0x200000)
        c.mem_map(0x15000000, 0x200000)
        c.mem_map(0x10022000, 4096)
        c.mem_write(ENTRY, code)
        from unicorn.mips_const import UC_MIPS_REG_V0

        c.mem_map(0x1000F000, 4096)

        def put(addr, fmt, *args):
            c.mem_write(addr, P(">" + fmt, *args))

        def hook(cpu, pc, size, user):
            a, b, d, e = [cpu.reg_read(UC_MIPS_REG_A0 + i) for i in range(4)]
            sp = cpu.reg_read(UC_MIPS_REG_SP)
            stack = struct.unpack(">11I", cpu.mem_read(sp + 16, 44))
            calls.append(pc)
            if pc == 0x1000F9D4:
                self.assertEqual((a, b, d, e), (9, 10, 4, 0xFFFFFFFB))
            elif pc == 0x15081690:
                self.assertEqual((a, b, d, e), (B, bits(10), bits(4), bits(-5)))
                self.assertEqual(stack[:3], tuple(map(bits, (1, 2, 3))))
                self.assertEqual(
                    stack[4:],
                    (bits(70 * dt), 1, 0, int(not flags & 4), 0xFFFFFFFD, 0, 0),
                )
                put(stack[3], "I", B + 16)
                put(stack[3] + 89, "B", kind)
            elif pc == 0x151D4DAC:
                self.assertEqual((a, b, d, e), (B + 16, B, stack[0] + 8, stack[0] + 32))
                self.assertEqual(stack[1:5], (26, A + 424, 7, 2))
            elif pc == 0x150F7F8C:
                self.assertEqual((a == A + 56, b, d), (not collision, 7, 2))
            elif pc == 0x1513D2F0:
                self.assertEqual((b, d, e), (0x800A4AA0, 36, 0))
                self.assertEqual(stack[:8], (0, 33, 0, 0, 0, 44, 7, 2))
                n = calls.count(pc) - 1
                self.assertEqual(
                    cpu.mem_read(a + 28, 12), P(">3f", 1 + n, 2 + 2 * n, 3 + 3 * n)
                )
                self.assertEqual(
                    cpu.mem_read(a + 68, 1),
                    bytes([int((27 - age - dt + n) * 6.481481552)]),
                )
                cpu.reg_write(UC_MIPS_REG_V0, B if success else 0)
            else:
                self.assertEqual((a, d), (B + 272, 44))
                n = calls.count(pc) - 1
                self.assertEqual(
                    cpu.mem_read(b, 44),
                    P(
                        ">11f",
                        1,
                        2,
                        3,
                        4,
                        5,
                        6,
                        27 - age - dt + n,
                        4.712388992,
                        0.4670000076,
                        8.318000793,
                        8.318000793,
                    ),
                )
                cpu.mem_write(a, bytes(cpu.mem_read(b, d)))
            cpu.reg_write(UC_MIPS_REG_PC, cpu.reg_read(UC_MIPS_REG_RA))

        for pc in (
            0x1000F9D4,
            0x15081690,
            0x151D4DAC,
            0x150F7F8C,
            0x1513D2F0,
            0x10022EC0,
        ):
            c.hook_add(UC_HOOK_CODE, hook, begin=pc, end=pc)
        put(0xBE9A4, "f", 1)
        off = elf_slot_offset(elf, 0x800A1BC4, 20)
        c.mem_write(0xA1BC4, elf[off : off + 20])
        for case in cases():
            flags, kind, time, dist, success, sound = case
            age = 5
            dt = min(time, 1)
            collision = bool(flags & 2 and kind >= 2)
            active = not collision and time > 1
            total = dist + 70 * dt
            count = int((total - 1) // 70)
            put(A + 1, "B", 2)
            put(A + 12, "B", 7)
            put(A + 56, "6f", 10, 4, -5, 2, 4, 6)
            put(A + 124, "I", B)
            put(A + 136, "I", 0x10009 if sound else 0)
            put(A + 424, "3f", 1, 2, 3)
            put(A + 472, "ffB", time, 70, flags)
            put(A + 484, "15fb", 1, 2, 3, 4, 5, 6, dist, age, 1, 1, 2, 3, 1, 2, 3, -3)
            expected = (
                [0x1000F9D4] * sound
                + [0x15081690] * bool(flags & 2)
                + [0x151D4DAC] * collision
                + [0x150F7F8C] * bool(not active and flags & 1)
                + ([0x1513D2F0] + [0x10022EC0] * success) * count
            )
            calls = []
            for reg, x in [
                (UC_MIPS_REG_A0, A),
                (UC_MIPS_REG_RA, 0x15000000),
                (UC_MIPS_REG_SP, 0x190000),
            ]:
                c.reg_write(reg, x)
            c.emu_start(ENTRY, 0x15000000, count=2000)
            self.assertEqual(c.reg_read(UC_MIPS_REG_PC), 0x15000000)
            self.assertEqual(c.reg_read(UC_MIPS_REG_SP), 0x190000)
            self.assertEqual(c.reg_read(UC_MIPS_REG_V0), active, case)
            self.assertEqual(calls, expected, case)
            self.assertEqual(
                c.mem_read(A + 56, 12), P(">3f", 10 + 2 * dt, 4 + 4 * dt, -5 + 6 * dt)
            )
            self.assertEqual(
                c.mem_read(A + 472, 4), P(">f", time if collision else time - 1)
            )
            self.assertEqual(
                c.mem_read(A + 508, 24),
                P(
                    ">6f",
                    total - 70 * count,
                    age + dt - count,
                    1,
                    1 + count,
                    2 + 2 * count,
                    3 + 3 * count,
                ),
            )
