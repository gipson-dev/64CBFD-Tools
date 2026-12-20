"""Exercise the beam callback with cached aim, suppression and stale actor tags."""

import struct
import unittest
from pathlib import Path

ENTRY = 0x15101378


class BeamAnchorTest(unittest.TestCase):
    def test_contact_distance_tip_visibility_and_suppression(self):
        try:
            from unicorn import (
                UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32, Uc,
            )
            from unicorn.mips_const import (
                UC_MIPS_REG_A0, UC_MIPS_REG_PC, UC_MIPS_REG_RA,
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
        pos = elf_slot_offset(elf, ENTRY, 1612)
        code = elf[pos : pos + 1612]
        self.assertEqual(code, rom.read_bytes()[0x12E828:0x12EE74])
        u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        for address in (0, 0x10000000, 0x15000000):
            u.mem_map(address, 0x200000)
        u.mem_write(ENTRY, code)
        write = u.mem_write

        def word(address, value):
            write(address, struct.pack(">I", value))

        actor, parent, aim = 0x100000, 0x101000, 0x102000
        impact, tip = 0x110000, 0x111000
        state = actor + 0x110
        word(state, 0x80000000 | parent)
        word(state + 40, 0x80000000 | impact)
        word(state + 52, 0x80000000 | tip)
        word(parent, 1)
        word(parent + 468, 0x80108000)
        word(parent + 796, 0x80000000 | aim)
        write(state + 35, bytes([2]))
        write(aim + 184, struct.pack(">fff", 80, 0, 0))
        write(aim + 232, struct.pack(">fff", 0.5, 0, 0))
        write(aim + 244, bytes(range(18)))
        write(0x15143134, struct.pack(">II", 0x03E00008, 0))

        def tick():
            u.reg_write(UC_MIPS_REG_A0, 0x80000000 | actor)
            u.reg_write(UC_MIPS_REG_RA, ENTRY + 4096)
            u.reg_write(UC_MIPS_REG_SP, 0x180000)
            u.emu_start(ENTRY, ENTRY + 4096, count=2000)
            self.assertEqual(u.reg_read(UC_MIPS_REG_PC), ENTRY + 4096)
            self.assertEqual(u.reg_read(UC_MIPS_REG_SP), 0x180000)
            return u.reg_read(UC_MIPS_REG_V0)

        for mode in (1, 2, 3, 0):
            write(aim + 265, bytes([mode]))
            for distance in (40, 80):
                write(aim + 180, struct.pack(">f", distance))
                self.assertEqual(tick(), 1)
                self.assertEqual(u.mem_read(impact + 272, 1)[0], int(mode == 1))
                self.assertEqual(u.mem_read(tip + 172, 1)[0], int(mode in (2, 3)))
                self.assertEqual(u.mem_read(actor + 64, 4), struct.pack(">f", 80 if mode else 1000))
                if mode == 1:
                    expected = 80 if distance == 40 else 60
                    self.assertEqual(u.mem_read(impact + 52, 4), struct.pack(">f", expected))
                    self.assertEqual(u.mem_read(impact + 274, 18), bytes(range(18)))

        write(0xC35EA, bytes([1]))
        write(parent + 116, bytes([15]))
        self.assertEqual(tick(), 1)
        self.assertEqual(u.mem_read(state + 35, 1)[0], 2)
        write(parent + 59, bytes([1]))
        self.assertEqual(tick(), 0)
