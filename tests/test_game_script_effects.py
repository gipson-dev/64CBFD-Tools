"""Exercise script effect handles and position dispatch through the retail caller."""

import struct
import unittest
from pathlib import Path

ENTRY = 0x1509D180


class ScriptEffectsTest(unittest.TestCase):
    def test_dispatch(self):
        try:
            from unicorn import (
                UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32, Uc,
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
        pos = elf_slot_offset(elf, ENTRY, 1536)
        code = elf[pos : pos + 1536]
        self.assertEqual(code, rom.read_bytes()[0xCA630:0xCAC30])
        u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        for base in (0, 0x10000000, 0x15000000):
            u.mem_map(base, 0x200000)
        u.mem_write(ENTRY, code)

        image = rom.read_bytes()
        u.mem_write(0x150AE0F8, image[0xDB5A8:0xDB644])
        u.mem_write(0x88420, image[0x22CEE0:0x22CF1C])
        u.mem_write(0x9F0D0, image[0x243B90:0x244000])
        self.assertEqual(image[0x22CF14:0x22CF18], struct.pack(">I", ENTRY))

        def dispatch(command, *args, helpers=()):
            record = struct.pack(">9I", 0xE000 | command, *args, *([0] * (8 - len(args))))
            u.mem_write(0x100000, record)
            u.reg_write(UC_MIPS_REG_A0, 0x80100000)
            u.reg_write(UC_MIPS_REG_RA, 0x151FF000)
            u.reg_write(UC_MIPS_REG_SP, 0x80190000)
            pc = 0x150AE0F8
            for address, result in helpers:
                u.emu_start(pc, address, count=200)
                self.assertEqual(u.reg_read(UC_MIPS_REG_PC), address)
                if address == 0x150DECC0:
                    point = u.reg_read(UC_MIPS_REG_A0) & 0x1FFFFFFF
                    self.assertEqual(u.mem_read(point, 12), struct.pack(">fff", -3, 5, 7))
                if address == 0x1505EEF4:
                    self.assertEqual(u.reg_read(UC_MIPS_REG_A0), 0x123)
                u.reg_write(UC_MIPS_REG_V0, result)
                pc = u.reg_read(UC_MIPS_REG_RA)
            u.emu_start(pc, 0x151FF000, count=200)
            self.assertEqual(u.reg_read(UC_MIPS_REG_PC), 0x151FF000)
            self.assertEqual(u.reg_read(UC_MIPS_REG_SP), 0x80190000)
            return u.reg_read(UC_MIPS_REG_V0)

        self.assertEqual(dispatch(52), 0)
        self.assertEqual(dispatch(2), 0)
        self.assertEqual(u.mem_read(0xD9920, 1), b"\x01")
        self.assertEqual(dispatch(1, 7, helpers=[(0x150BEF7C, 0)]), 1)
        self.assertEqual(dispatch(7, 999, 0xFFFFFFFD, 5, 7, helpers=[(0x150DECC0, 0)]), 0)
        self.assertEqual(dispatch(5, 1, 2, 3, 0xA123, helpers=[(0x1505EEF4, 0)]), 0)
        for slot in (0, 1, 63, 256):
            expected = (slot << 6) | 0xE004 if slot else 0
            self.assertEqual(dispatch(4, helpers=[(0x150E3208, slot)]), expected)
            self.assertEqual(dispatch(6, helpers=[(0x150E3414, slot)]), expected)
            calls = [(0x1505EEF4, 0x80110000), (0x150E32D0, slot)]
            self.assertEqual(dispatch(5, 1, 2, 3, 0xA123, helpers=calls), expected)
