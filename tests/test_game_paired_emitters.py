"""Check the linked paired_emitter command and optional child allocation with deterministic engine helpers."""

import struct
import unittest
from pathlib import Path

ENTRY = 0x150BD070


class PairedEmitterTest(unittest.TestCase):
    def test_paired_emitter_command(self):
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
        pos = elf_slot_offset(elf, ENTRY, 1744)
        code = elf[pos : pos + 1744]
        self.assertEqual(code, rom.read_bytes()[0xEA520:0xEABF0])
        u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        for base in (0, 0x10000000, 0x15000000):
            u.mem_map(base, 0x200000)
        u.mem_write(ENTRY, code)

        caller = 0x1509D180
        for addr, length in ((caller, 0x600), (0x8009F0D4, 208), (0x8009FEFC, 64),
                             (0x8009FE90, 2), (0x800A5480, 12)):
            offset = elf_slot_offset(elf, addr, length)
            u.mem_write(addr & 0x1FFFFFFF, elf[offset:offset + length])

        def word(n):
            return struct.pack(">I", n)

        u.mem_write(0xD3098, word(0x80120000))
        first = 0x120000 + 76 * 52

        def hook(cpu, addr, size, data):
            args = [cpu.reg_read(UC_MIPS_REG_A0 + j) for j in range(4)]
            sp = cpu.reg_read(UC_MIPS_REG_SP)
            calls.append(addr)
            result = 0
            if addr == 0x1514470C:
                self.assertEqual(args[0], first + 0x80000000)
            elif addr == 0x1513264C:
                self.assertEqual(args[1:], [3, 255, 0])
                self.assertEqual(cpu.mem_read(sp + 16, 12), struct.pack(">3I", 0, 255, 1))
            elif addr == 0x15130280:
                self.assertEqual(args[1:], [1, 0, 4])
                self.assertEqual(cpu.mem_read(sp + 16, 8), struct.pack(">2I", 255, 1))
                result = 0x80150000 if allocated else 0
            elif addr == 0x10022EC0:
                self.assertEqual((args[0], args[2]), (0x801500A8, 4))
                cpu.mem_write(0x1500A8, bytes(cpu.mem_read(args[1], 4)))
            elif addr in (0x151D5334, 0x151D5404):
                positions.append(struct.unpack(">3f", cpu.mem_read(args[0], 12)))
                cpu.mem_write(first, struct.pack(">3h", 4, 5, 6))
            cpu.reg_write(UC_MIPS_REG_V0, result)

        for addr in (0x150ADA68, 0x150ADA20, 0x1513264C, 0x1514470C, 0x15143794,
                     0x15130280, 0x151D5334, 0x151D5404, 0x10022EC0):
            u.mem_write(addr, word(0x03E00008) + word(0x44800000 if addr == 0x150ADA68 else 0))
            u.hook_add(UC_HOOK_CODE, hook, begin=addr, end=addr)

        for allocated in (False, True):
            calls, positions = [], []
            u.mem_write(first, struct.pack(">3h", 1, -2, 3))
            u.mem_write(0x150000, b"Q" * 180)
            u.reg_write(UC_MIPS_REG_A0, 51)
            u.reg_write(UC_MIPS_REG_A0 + 1, 0x80110000)
            u.reg_write(UC_MIPS_REG_SP, 0x180000)
            u.reg_write(UC_MIPS_REG_RA, ENTRY + 2048)
            u.emu_start(caller, ENTRY + 2048, count=15000)
            self.assertEqual(u.reg_read(UC_MIPS_REG_PC), ENTRY + 2048)
            self.assertEqual(u.reg_read(UC_MIPS_REG_SP), 0x180000)
            self.assertEqual(calls.count(0x1513264C), 13)
            self.assertEqual(calls.count(0x15130280), 17)
            self.assertEqual(calls.count(0x10022EC0), 17 if allocated else 0)
            self.assertEqual(positions, [(1, -2, 3), (4, 5, 6)])
            expected = b"Q" * 168 + (word(0x3F6AC17F) if allocated else b"Q" * 4) + b"Q" * 8
            self.assertEqual(u.mem_read(0x150000, 180), expected)
