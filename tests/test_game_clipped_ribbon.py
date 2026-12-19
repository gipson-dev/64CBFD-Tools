"""Check clipped, camera-facing ribbon vertices and texture coordinate wrapping."""

import itertools
import struct
import unittest
from pathlib import Path

ENTRY = 0x151019C4
A, B, S, E = 0x110000, 0x111000, 0x112000, 0x113000
P = struct.pack


def bits(x):
    return struct.unpack(">I", P(">f", x))[0]


def cases():
    return itertools.product(
        range(6),
        range(2),
        range(2),
        (0, 48, 3508, 7016),
        (-41000, -32768, 0, 8192, 32760, 41000),
        range(2),
    )


def model(case):
    mode, fresh, bank, length, offset, parallel = case
    if mode < 3:
        return 0, [], []
    calls = [0x151D5D60]
    if mode == 3:
        return 0, calls, []
    if fresh:
        calls.extend([0x10022EC0] * 2)
    calls.extend([0x15144B34, 0x15145548, 0x15047D60])
    end = offset + min(length, 3508) * 2
    if end > 32767 or offset < -32768:
        span = end - offset
        offset = (offset - 1) % 8192 + 1 if offset > 0 else offset % 8192
        offset -= 32768
        end = offset + span
    width = 0 if parallel else 3
    tip = 18 if length > 3508 else 26
    return (
        B + 64 * bank,
        calls,
        [
            (tip, 4, -5 + width, end, 0),
            (tip, 4, -5 - width, end, 1984),
            (10, 4, -5 - width, offset, 1984),
            (10, 4, -5 + width, offset, 0),
        ],
    )


class RibbonTest(unittest.TestCase):
    def test_vertices(self):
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
        off = elf_slot_offset(elf, ENTRY, 1420)
        code = elf[off : off + 1420]
        self.assertEqual(code, (root / "conker.us.bin").read_bytes()[0x12EE74:0x12F400])
        c = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        c.mem_map(0, 0x200000)
        c.mem_map(0x15000000, 0x200000)
        c.mem_map(0x10022000, 4096)
        c.mem_write(ENTRY, code)
        from unicorn.mips_const import UC_MIPS_REG_F0, UC_MIPS_REG_F12, UC_MIPS_REG_V0

        def put(addr, fmt, *args):
            c.mem_write(addr, P(">" + fmt, *args))

        def hook(cpu, pc, size, user):
            a, b, d, e = [cpu.reg_read(UC_MIPS_REG_A0 + i) for i in range(4)]
            calls.append(pc)
            if pc == 0x151D5D60:
                self.assertEqual((a, b, d), (A + 256, view, 64))
                ptr = int.from_bytes(
                    cpu.mem_read(cpu.reg_read(UC_MIPS_REG_SP) + 16, 4), "big"
                )
                put(e, "I", 0 if mode == 3 else B + bank * 64)
                put(ptr, "B", fresh)
            elif pc == 0x10022EC0:
                self.assertEqual((a, b, d), (B + 64 * (len(calls) - 2), A + 192, 64))
                cpu.mem_write(a, bytes(cpu.mem_read(b, d)))
            elif pc == 0x15144B34:
                self.assertEqual(a, view)
                cpu.reg_write(UC_MIPS_REG_V0, E)
            elif pc == 0x15145548:
                self.assertEqual(cpu.mem_read(a, 12), P(">3f", 10, 4, -5))
                self.assertEqual(
                    cpu.mem_read(b, 12), P(">3f", 8 if length > 3508 else 16, 0, 0)
                )
                self.assertEqual(d, E)
                self.assertEqual(
                    cpu.mem_read(cpu.reg_read(UC_MIPS_REG_SP) + 16, 4), bytes(4)
                )
                put(e, "3f", 10, 4, -5)
            else:
                self.assertEqual(cpu.reg_read(UC_MIPS_REG_F12) & 0xFFFFFFFF, bits(0.75))
                cpu.reg_write(UC_MIPS_REG_F0, bits(0.5))
            cpu.reg_write(UC_MIPS_REG_PC, cpu.reg_read(UC_MIPS_REG_RA))

        for pc in (0x151D5D60, 0x10022EC0, 0x15144B34, 0x15145548, 0x15047D60):
            c.hook_add(UC_HOOK_CODE, hook, begin=pc, end=pc)
        put(0xA2288, "f", 3508)
        put(A + 52, "6f", 10, 4, -5, 26, 4, -5)
        put(S + 796, "I", S + 1024)
        template = bytes(range(64))
        c.mem_write(A + 192, template)
        for case in cases():
            mode, fresh, bank, length, offset, parallel = case
            view = bank + 1
            result, expected, vertices = model(case)
            put(A + 256 + 4 * view, "I", B)
            put(A + 272, "I", 0 if mode in (0, 5) else S)
            put(S + 1024 + 407, "B", mode == 1)
            put(A + 306, "BB", 0 if mode == 5 else view, mode != 2)
            put(A + 328, "f", 3)
            put(A + 340, "6f", length, 1, 2, 0.75, 0, offset)
            put(E, "3f", 10, 4 if parallel else 0, -5)
            initial = bytes([173]) * 128
            c.mem_write(B, initial)
            calls = []
            for reg, x in [
                (UC_MIPS_REG_A0, A),
                (UC_MIPS_REG_A0 + 1, view),
                (UC_MIPS_REG_RA, 0x15000000),
                (UC_MIPS_REG_SP, 0x190000),
            ]:
                c.reg_write(reg, x)
            c.emu_start(ENTRY, 0x15000000, count=2000)
            self.assertEqual(c.reg_read(UC_MIPS_REG_PC), 0x15000000)
            self.assertEqual(c.reg_read(UC_MIPS_REG_SP), 0x190000)
            self.assertEqual(c.reg_read(UC_MIPS_REG_V0), result, case)
            self.assertEqual(calls, expected, case)
            out = bytearray(template * 2 if result and fresh else initial)
            for i, (x, y, z, u, v) in enumerate(vertices):
                struct.pack_into(">6h", out, bank * 64 + 16 * i, x, y, z, 0, u, v)
            self.assertEqual(c.mem_read(B, 128), out, case)
