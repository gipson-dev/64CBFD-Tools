"""Exercise the linked shadow projection with retail math routines."""

import struct
import unittest
from pathlib import Path

ENTRY = 0x15184368


class ShadowProjectionTest(unittest.TestCase):
    def test_shadow_projection(self):
        try:
            from unicorn import (
                UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32, Uc,
            )
            from unicorn.mips_const import (
                UC_MIPS_REG_A0, UC_MIPS_REG_PC, UC_MIPS_REG_RA,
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
        pos = elf_slot_offset(elf, ENTRY, 2696)
        code = elf[pos : pos + 2696]
        self.assertEqual(code, rom.read_bytes()[0x1B1818:0x1B22A0])
        u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        for base in (0, 0x10000000, 0x15000000):
            u.mem_map(base, 0x400000)
        image = rom.read_bytes()
        u.mem_write(0x15000000, image[0x2D4B0:0x26D4B0])
        u.mem_write(0x10001000, image[0x1000:0x2D4B0])
        u.mem_write(ENTRY, code)
        for address, size in ((0x800A7350, 40), (0x8008D3F8, 24)):
            start = elf_slot_offset(elf, address, size)
            u.mem_write(address & 0x1FFFFFFF, elf[start:start + size])

        # Capture the single-precision return register at a private return site.
        stop = 0x15300000
        u.mem_write(stop, struct.pack(">I", 0xE4000000) + bytes(12))
        u.mem_write(0xDE034, struct.pack(">IIf", 0, 2, 1))
        u.mem_write(0xDE028, struct.pack(">f", 300))
        u.mem_write(0xCC2D0 + 477, bytes([200]))
        slot = 2
        # Retail estimates distance as 240 + ((180 * 11) >> 5) for this light.
        for light, prior, expected in ((False, 0, 1), (True, 0, 301),
                                       (True, 301, 0), (False, 1, 0)):
            u.mem_write(0xDCD78, struct.pack(">I", 0x80110000 if light else 0))
            u.mem_write(0x110000, bytes(14) + struct.pack(">hhh", 180, 240, 0))
            u.mem_write(0xDE010, bytes(12))
            u.mem_write(0x180010, struct.pack(">ff", 32, prior))
            for j, value in enumerate((0, slot, 0x42000000, 0x42000000)):
                u.reg_write(UC_MIPS_REG_A0 + j, value)
            u.reg_write(UC_MIPS_REG_SP, 0x180000)
            u.reg_write(UC_MIPS_REG_RA, stop)
            u.emu_start(ENTRY, stop + 16, count=100000)
            self.assertIn(u.reg_read(UC_MIPS_REG_PC), (stop + 12, stop + 16))
            self.assertEqual(u.reg_read(UC_MIPS_REG_SP), 0x180000)
            self.assertEqual(struct.unpack(">f", u.mem_read(0, 4))[0], expected)
            if expected:
                eye = (180, 240, 0) if light else (100, 600, -200)
                self.assertEqual(struct.unpack(">fff", u.mem_read(0xDDFB0 + slot * 12, 12)), eye)
                self.assertEqual(struct.unpack(">f", u.mem_read(0xDE02C, 4))[0], 155)
                far, near = struct.unpack(">ff", u.mem_read(0xD3688, 8))
                self.assertLess(far, near)
                self.assertLess(near, -1)
