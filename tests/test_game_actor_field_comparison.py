"""Check all 19 actor script fields against the linked selector."""

import struct
import unittest
from pathlib import Path

ENTRY = 0x15078A60


class ActorFieldComparisonTest(unittest.TestCase):
    def test_actor_field_comparison(self):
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
        pos = elf_slot_offset(elf, ENTRY, 1452)
        code = elf[pos : pos + 1452]
        self.assertEqual(code, rom.read_bytes()[0xA5F10:0xA64BC])
        u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        for base in (0, 0x10000000, 0x15000000):
            u.mem_map(base, 0x200000)
        u.mem_write(ENTRY, code)

        image = rom.read_bytes()

        # Use the original switch destinations and axis-angle constants.
        u.mem_write(0x9A14C, image[0x23EC0C:0x23EC5C])
        u.mem_write(0x150484A0, image[0x75950:0x75A90])
        u.mem_write(0x98DE0, image[0x23D8A0:0x23D8BC])
        base = 0xCC2D0
        actor = base + 812
        linked = base + 2 * 812
        u.mem_write(0xD154C, struct.pack(">I", 0x80120000))
        u.mem_write(0x120222, bytes([2]))
        for address in (base, actor):
            u.mem_write(address + 796, struct.pack(">I", 0x80110000))
        u.mem_write(0x110008, bytes([128, 0]))
        u.mem_write(0x110016, bytes([1]))
        u.mem_write(actor + 20, struct.pack(">fff", 1, 4.75, 0))
        u.mem_write(actor + 122, bytes([0, 255]))  # Half a turn from +X
        u.mem_write(actor + 740, struct.pack(">iii", 1, -2, 3))
        for offset, value in ((60, -0.75), (68, 5.5), (40, 10.25)):
            u.mem_write(actor + offset, struct.pack(">f", value))
        fields = {
            7: actor + 316, 8: actor + 260, 11: 0x110078, 12: 0x11007D,
            13: base + 258, 14: 0xBE9EC, 15: linked + 4, 16: actor + 458,
            17: linked + 562, 18: actor + 137,
        }
        for field, address in fields.items():
            u.mem_write(address, bytes([field]))
        values = [0, 1, -2, 3, 4, 5, 128, 7, 8, 2, *range(10, 19)]
        for field, x in enumerate(values):
            for y in (0, x & 255, 255):
                results = (x == y, x != y, x < y, x > y, x <= y, x >= y, False)
                for op, expected in enumerate(results):
                    u.mem_write(0xD1891, bytes([op, field, y]))
                    u.reg_write(UC_MIPS_REG_A0, 1)
                    u.reg_write(UC_MIPS_REG_RA, 0x151FF000)
                    u.reg_write(UC_MIPS_REG_SP, 0x80190000)
                    u.emu_start(ENTRY, 0x151FF000, count=500)
                    self.assertEqual(u.reg_read(UC_MIPS_REG_PC), 0x151FF000)
                    self.assertEqual(u.reg_read(UC_MIPS_REG_SP), 0x80190000)
                    self.assertEqual(u.reg_read(UC_MIPS_REG_V0), expected, (field, op, y))
