"""Exercise primary and alternate spawn selection on the linked MIPS image."""

import struct
import unittest
from pathlib import Path

ENTRY = 0x15084D70


class ActorPlacementTest(unittest.TestCase):
    def test_spawn_outputs_and_saved_selection(self):
        try:
            from unicorn import (
                UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32, Uc,
            )
            from unicorn.mips_const import (
                UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2, UC_MIPS_REG_A3, UC_MIPS_REG_PC, UC_MIPS_REG_RA,
                UC_MIPS_REG_SP, UC_MIPS_REG_V0,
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
        pos = elf_slot_offset(elf, ENTRY, 1696)
        code = elf[pos : pos + 1696]
        self.assertEqual(code, rom.read_bytes()[0xB2220:0xB28C0])
        u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        for address in (0, 0x10000000, 0x15000000):
            u.mem_map(address, 0x200000)
        u.mem_write(ENTRY, code)
        write = u.mem_write

        def word(address, value):
            write(address, struct.pack(">I", value))

        word(0xCC2D0 + 796, 0x80110000)
        word(0xD2128, 4)
        for index in range(4):
            point = struct.pack(
                ">hhhBBfffBbbx", index, 12, -3, 9, 7, 0.5, 2, 3, 4, index - 2,
                (0, 2, -1, 7)[index],
            )
            write(0x100000 + 24 * index, point)
        for selection, alternate, expected, special in (
            (0, 1, 0, 9), (1, 0, 1, 9), (1, 1, 2, 0),
            (2, 1, 2, 0), (3, 1, 3, 0), (0x1002, 0, 2, 9),
            (-1, 0, 1, 9), (6, 0, 0, 9), (0, 0, None, 9),
        ):
            word(0xD212C, 0 if expected is None else 0x80100000)
            write(0x11011B, bytes([1]))
            write(0x130000, b"X" * 128)
            word(0x130060, 9)
            for i, offset in enumerate((16, 32, 33, 36, 40, 0, 96)):
                word(0x180010 + 4 * i, 0x80130000 + offset if offset else 0)
            u.reg_write(UC_MIPS_REG_A0, 0)
            u.reg_write(UC_MIPS_REG_A1, selection & 0xFFFFFFFF)
            u.reg_write(UC_MIPS_REG_A2, alternate)
            u.reg_write(UC_MIPS_REG_A3, 0x80130000)
            u.reg_write(UC_MIPS_REG_SP, 0x180000)
            u.reg_write(UC_MIPS_REG_RA, ENTRY + 4096)
            u.emu_start(ENTRY, ENTRY + 4096, count=1000)
            self.assertEqual(u.reg_read(UC_MIPS_REG_PC), ENTRY + 4096)
            self.assertEqual(u.reg_read(UC_MIPS_REG_V0), int(expected is None))
            if expected is None:
                self.assertEqual(u.mem_read(0x130000, 6), b"X" * 6)
                continue
            primary = 1 if selection == -1 else selection & 4095
            self.assertEqual(u.mem_read(0x11011B, 1)[0], primary if primary < 4 else 0)
            self.assertEqual(u.mem_read(0x130000, 6), struct.pack(">hhh", expected, 12, -3))
            self.assertEqual(u.mem_read(0x130010, 12), struct.pack(">fff", 0.5, 2, 3))
            self.assertEqual(u.mem_read(0x130020, 2), bytes([9, 7]))
            self.assertEqual(u.mem_read(0x130024, 8), struct.pack(">ii", 4, expected - 2))
            self.assertEqual(u.mem_read(0x130060, 4), struct.pack(">i", special))
