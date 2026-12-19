"""Verify the two cached model display-list paths with instrumented matrix helpers."""

import itertools
import struct
import unittest
from pathlib import Path

ENTRY = 0x150900F0
OUT, LIST, NODE = 0x110000, 0x111000, 0x112000
P = struct.pack


def bits(x):
    return struct.unpack(">I", P(">f", x))[0]


def cases():
    return itertools.product(
        range(2), range(2), (0, 1, 6), (0, 1, 3), range(2), (-1, 43)
    )


def commands(alt, buf, count, linked, opacity):
    words = [
        (0xD9F1FDFE, 0),
        (0xD7000002, 0xFFFFFFFF),
        (0xD9FFFFFF, 1024),
        (0xE7000000, 0),
        (0xFA000000, 255),
    ]
    if alt:
        words.extend(
            [
                (0xDB0E0000, 123),
                (0xDA380007, 0x800D23D0),
                (0xEF08AC0F, 0x5041CC),
                (0xFC12D225, 0xFFA7FFFF),
                (0xFB000000, 0xFFFFFF00 | (opacity & 255)),
            ]
        )
    else:
        words.extend(
            [(0xEF08AC0F, 0x55204C), (0xFC127E24, 0xFFFFF9FC), (0xFB000000, 0)]
        )
    matrices = [0x800D2590 + i * 128 + 64 * buf for i in range(count)]
    if not alt:
        matrices.extend(NODE + 256 * i + 64 * buf for i in range(linked))
    for m in matrices:
        words.extend([(0xDA380003, m), (0xDE000000, LIST)])
    return b"".join(P(">II", *w) for w in words), matrices


class ModelDisplayTest(unittest.TestCase):
    def test_display(self):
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
        off = elf_slot_offset(elf, ENTRY, 1344)
        code = elf[off : off + 1344]
        self.assertEqual(code, (root / "conker.us.bin").read_bytes()[0xBD5A0:0xBDAE0])
        c = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        c.mem_map(0, 0x200000)
        c.mem_map(0x15000000, 0x200000)
        c.mem_write(ENTRY, code)
        from unicorn.mips_const import UC_MIPS_REG_V0

        def put(addr, fmt, *args):
            c.mem_write(addr, P(">" + fmt, *args))

        def hook(cpu, pc, size, user):
            a, b, d, e = [cpu.reg_read(UC_MIPS_REG_A0 + i) for i in range(4)]
            stack = struct.unpack(
                ">3I", cpu.mem_read(cpu.reg_read(UC_MIPS_REG_SP) + 16, 12)
            )
            calls.append(pc)
            if pc == 0x1518C900:
                self.assertEqual(a, 184)
                cpu.reg_write(UC_MIPS_REG_V0, LIST)
            elif pc == 0x150A8050:
                base.append(a)
                self.assertEqual(
                    (b, d, e),
                    tuple(map(bits, (50, -20, -20) if alt else (53, -20, -25))),
                )
            elif pc == 0x15043EC8:
                self.assertEqual(a, base[0])
                self.assertEqual(
                    (b, d, e, *stack),
                    tuple(
                        map(bits, (1, 1, 1, 6, 8, 10) if alt else (1, 1, 1, 4, 5, 6))
                    ),
                )
            elif pc == 0x150A7CB0:
                model.append(a)
                self.assertEqual((b, d, e), (bits(1 if alt else 0.5 + len(model)),) * 3)
            elif pc == 0x150A7A48:
                self.assertEqual((a, b, d), (model[-1], base[0], model[-1]))
                i = len(model) - 1
                self.assertEqual(cpu.mem_read(a + 48, 12), P(">3f", -i, 2 * i, 3 + i))
            elif pc == 0x150A7790:
                self.assertEqual(a, model[-1])
                outputs.append(b)
            else:
                j = len(outputs) - count
                self.assertEqual(
                    (b, d, e, *stack), tuple(map(bits, (7 + j, 8, 9, 10, 11, 12)))
                )
                outputs.append(a)
            cpu.reg_write(UC_MIPS_REG_PC, cpu.reg_read(UC_MIPS_REG_RA))

        for pc in (
            0x1518C900,
            0x150A8050,
            0x15043EC8,
            0x150A7CB0,
            0x150A7A48,
            0x150A7790,
            0x15043E68,
        ):
            c.hook_add(UC_HOOK_CODE, hook, begin=pc, end=pc)
        put(0xD2454, "H", 123)
        put(0x9DCB4 + 6, "3h", 60, 60, 22)
        put(0x9DD1C, "f", 12)
        put(0xD2428, "3f", 4, 5, 6)
        put(0xD2438, "3f", 3, 4, -5)
        for i in range(6):
            put(0x9DC90 + 6 * i, "3h", -i, 2 * i, 3 + i)
            put(0xD2410 + 4 * i, "f", 1.5 + i)
        for alt, buf, count, linked, cached, opacity in cases():
            put(0xD2588, "I", LIST if cached else 0)
            put(0xBE9C0, "B", buf)
            put(0x8FDCC, "h", opacity)
            put(0xD2456, "B", 0 if alt else count)
            put(0xCC49A, "B", count if alt else 0)
            put(0xD245C, "I", NODE if linked else 0)
            for j in range(linked):
                ptr = NODE + 256 * j
                put(ptr + 128, "I3f", ptr + 256 if j + 1 < linked else 0, 10, 11, 12)
                put(ptr + 156, "3f", 7 + j, 8, 9)
            initial = [
                0xEF123456,
                1,
                0xFC987654,
                2,
                0x01000000,
                3,
                0xDF000000,
                4,
                0xFC000001,
                5,
            ]
            put(LIST, "10I", *initial)
            if alt:
                initial[1] = 0x5041C8
                initial[2] = 0
            data, matrices = commands(alt, buf, count, linked, opacity)
            for repeat in range(2):
                base = []
                model = []
                outputs = []
                calls = []
                c.mem_write(OUT, bytes(len(data) + 8))
                for reg, x in [
                    (UC_MIPS_REG_A0, OUT),
                    (UC_MIPS_REG_A0 + 1, alt),
                    (UC_MIPS_REG_RA, 0x15000000),
                    (UC_MIPS_REG_SP, 0x190000),
                ]:
                    c.reg_write(reg, x)
                c.emu_start(ENTRY, 0x15000000, count=3000)
                self.assertEqual(c.reg_read(UC_MIPS_REG_PC), 0x15000000)
                self.assertEqual(c.reg_read(UC_MIPS_REG_SP), 0x190000)
                self.assertEqual(c.reg_read(UC_MIPS_REG_V0), OUT + len(data))
                self.assertEqual(c.mem_read(OUT, len(data) + 8), data + bytes(8))
                self.assertEqual(c.mem_read(LIST, 40), P(">10I", *initial))
                self.assertEqual(c.mem_read(0xD2588, 4), P(">I", LIST))
                self.assertEqual(outputs, matrices)
                expected = (
                    ([0x1518C900] if not cached and not repeat else [])
                    + [0x150A8050, 0x15043EC8]
                    + [0x150A7CB0, 0x150A7A48, 0x150A7790] * count
                    + [0x15043E68] * (0 if alt else linked)
                )
                self.assertEqual(calls, expected)
