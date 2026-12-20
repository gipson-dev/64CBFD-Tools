"""Exercise actor point effects with linked retail descriptors and simulated factories."""

import struct
import unittest
from pathlib import Path

from tools.tests.test_game_region_emission import words

ENTRY = 0x15138424
AXES, INTEGER, FLOAT, VELOCITY, PRIMARY, LOOKUP, EXTRA = (
    0x1503F404,
    0x150ADA20,
    0x150ADA68,
    0x15143794,
    0x1513264C,
    0x1503195C,
    0x15132A4C,
)


class PointEffectsTest(unittest.TestCase):
    def test_dispatch(self):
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
                UC_MIPS_REG_RA,
                UC_MIPS_REG_SP,
                UC_MIPS_REG_V0,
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

        def linked(addr, n):
            p = elf_slot_offset(elf, addr, n)
            return elf[p : p + n]

        code = linked(ENTRY, 1412)
        self.assertEqual(code, rom.read_bytes()[0x1658D4:0x165E58])
        cpu = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        cpu.mem_map(0, 0x200000)
        cpu.mem_map(0x15000000, 0x200000)

        cpu.mem_write(ENTRY, code)
        for addr, size in [(0x800A3FD8, 0x188), (0x800A4844, 40)]:
            cpu.mem_write(addr & 0xFFFFFF, linked(addr, size))
        actor, pos, surface, sp = 0x100000, 0x101000, 0x102000, 0x180000

        def read(addr):
            return int.from_bytes(cpu.mem_read(addr, 4), "big")

        def floats(*xs):
            return struct.pack(">" + str(len(xs)) + "f", *xs)

        cpu.mem_write(actor + 468, words(0x110000))
        cpu.mem_write(actor + 332, floats(3, 7))
        cpu.mem_write(actor + 59, bytes([77]))
        cpu.mem_write(pos, floats(8, 9, 10))

        def helper(cpu, fn, size, data):
            a, b, c, d = [cpu.reg_read(UC_MIPS_REG_A0 + i) for i in range(4)]
            stack = cpu.reg_read(UC_MIPS_REG_SP)
            tail = [read(stack + 16 + 4 * i) for i in range(6)]
            trace.append(fn)
            if fn == AXES:
                self.assertEqual(a, 0x110300)
                for i, p in enumerate([b, c, d, *tail]):
                    cpu.mem_write(p, floats(i))
            elif fn == INTEGER:
                cpu.reg_write(UC_MIPS_REG_V0, next(draws))
            elif fn == VELOCITY:
                self.assertEqual((a, b, c), (17, (-78) & 0xFFFFFFFF, 0x41300000))
                cpu.mem_write(d, floats(11, 12, 13))
            elif fn == LOOKUP:
                self.assertEqual((a, c), (actor, 0))
                keys.append(b)
                cpu.reg_write(UC_MIPS_REG_V0, int(b == hit))
            elif fn in (PRIMARY, EXTRA):
                self.assertEqual((b, c), (3, 255))
                self.assertEqual(
                    [d, *tail[:3]] if fn == PRIMARY else [d, *tail[:2]],
                    [surface, 0, 231, 555] if fn == PRIMARY else [0, 231, 555],
                )
                packets.append(bytes(cpu.mem_read(a, 120)))
                cpu.reg_write(UC_MIPS_REG_V0, 0x130000)

        for fn in (AXES, INTEGER, FLOAT, VELOCITY, PRIMARY, LOOKUP, EXTRA):
            cpu.mem_write(
                fn,
                words(
                    *([0x3C013E80, 0x44810000] if fn == FLOAT else []), 0x03E00008, 0
                ),
            )
            cpu.hook_add(UC_HOOK_CODE, helper, begin=fn, end=fn)
        for kind in (0, 4, 5, 6, 15):
            desc = linked(0x800A3FD8 + kind * 16, 16)
            for mask in range(0, 64, 2):
                hit = 118 + mask // 2 % 4
                keys, trace, packets = [], [], []
                draws = iter([53, 273, 26])
                cpu.mem_write(actor + 148, words(mask))
                cpu.mem_write(sp + 16, words(231, 555))
                for i, v in enumerate([actor, pos, kind, surface]):
                    cpu.reg_write(UC_MIPS_REG_A0 + i, v)
                cpu.reg_write(UC_MIPS_REG_SP, sp)
                cpu.reg_write(UC_MIPS_REG_RA, ENTRY + 2048)
                cpu.emu_start(ENTRY, ENTRY + 2048, count=2000)
                self.assertEqual(cpu.reg_read(UC_MIPS_REG_SP), sp)
                ids = [int.from_bytes(desc[12:14], "big")]
                if kind == 4 and hit <= 120:
                    ids.append(250 - hit)
                if kind in (5, 6):
                    ids.extend(
                        v
                        for bit, v in zip(
                            (2, 8, 16, 32),
                            (135, 136, 137, 138) if kind == 5 else (141, 139),
                        )
                        if not mask & bit
                    )
                self.assertEqual(
                    keys, list(range(118, min(hit + 1, 121))) if kind == 4 else []
                )
                self.assertEqual(
                    trace,
                    [
                        AXES,
                        INTEGER,
                        FLOAT,
                        INTEGER,
                        INTEGER,
                        FLOAT,
                        VELOCITY,
                        FLOAT,
                        FLOAT,
                        PRIMARY,
                    ]
                    + [LOOKUP] * len(keys)
                    + [EXTRA] * (len(ids) - 1),
                )
                self.assertEqual(
                    [int.from_bytes(p[86:88], "big") for p in packets], ids
                )
                for p in packets:
                    width = 3 if kind == 15 else 5
                    self.assertEqual(
                        p[8:64],
                        floats(
                            width,
                            width,
                            3,
                            4,
                            5,
                            1,
                            desc[14] if desc[14] in (1, 2) else 0,
                            1,
                            8,
                            9,
                            10,
                            11,
                            12,
                            13,
                        ),
                    )
                    self.assertEqual(p[80:86], struct.pack(">IH", 14825, 252))
                    self.assertEqual(p[96:105], bytes([255, 13, 0, 8, 0, 0, 0, 0, 2]))
                    self.assertEqual(p[108:113], words(actor) + bytes([77]))
                    self.assertEqual(p[114:118], struct.pack(">hh", 12, 21))
