"""Check moving object range, activation and timer transitions in the linked image."""

import struct
import unittest
from pathlib import Path

ENTRY = 0x1511BEBC


class MovingObjectTest(unittest.TestCase):
    def test_activation_and_countdown(self):
        try:
            from unicorn import (
                UC_ARCH_MIPS, UC_HOOK_CODE, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32, Uc,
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
        pos = elf_slot_offset(elf, ENTRY, 1668)
        code = elf[pos : pos + 1668]
        self.assertEqual(code, rom.read_bytes()[0x14936C:0x1499F0])
        u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        for address in (0, 0x10000000, 0x15000000):
            u.mem_map(address, 0x200000)
        u.mem_write(ENTRY, code)
        obj, actor, link, players = 0x110000, 0x120000, 0x130000, 0x140000
        orient, notify, spawn, sound = 0x1511BE5C, 0x15060A30, 0x150DDED0, 0x10010F88

        def helper(cpu, address, size, data):
            calls.append((address, cpu.reg_read(UC_MIPS_REG_A0)))
            cpu.reg_write(UC_MIPS_REG_V0, 0)

        for address in (orient, notify, spawn, sound):
            u.mem_write(address, struct.pack(">II", 0x03E00008, 0))
            u.hook_add(UC_HOOK_CODE, helper, begin=address, end=address)
        u.mem_write(0xBE9F0, struct.pack(">I", 10))
        u.mem_write(0xBE9E4, struct.pack(">I", 2))
        u.mem_write(0xA31E4, rom.read_bytes()[0x247CA4:0x247CAC])
        u.mem_write(0x8FD8C, bytes([1]))
        u.mem_write(0xDBFF0, struct.pack(">I", players))
        u.mem_write(players + 976, struct.pack(">II", actor, link))
        u.mem_write(actor + 796, struct.pack(">I", link))
        u.mem_write(actor + 230, struct.pack(">h", 41))
        for x in (99, 100):
            for active in (0, 1):
                for timer in (0, 1, 2, 3):
                    calls = []
                    u.mem_write(obj, bytes(160))
                    u.mem_write(link, bytes(128))
                    u.mem_write(actor + 20, struct.pack(">fff", x, 230, 0))
                    u.mem_write(obj + 18, struct.pack(">h", 1000))
                    u.mem_write(obj + 52, struct.pack(">f", 1))
                    u.mem_write(obj + 115, bytes([0xA0]))
                    u.mem_write(obj + 124, struct.pack(">HHI", timer, 1000, active))
                    u.reg_write(UC_MIPS_REG_A0, obj)
                    u.reg_write(UC_MIPS_REG_RA, ENTRY + 4096)
                    u.reg_write(UC_MIPS_REG_SP, 0x180000)
                    u.emu_start(ENTRY, ENTRY + 4096, count=2000)
                    self.assertEqual(u.reg_read(UC_MIPS_REG_PC), ENTRY + 4096)
                    self.assertEqual(u.reg_read(UC_MIPS_REG_SP), 0x180000)
                    expected = [(orient, obj)]
                    if x == 100:
                        self.assertEqual(calls, expected)
                        self.assertEqual(u.mem_read(obj + 115, 1), bytes([0xA0]))
                        continue
                    if not active:
                        expected += [(notify, 363), (spawn, obj)]
                    elif timer in (1, 2):
                        expected.append((sound, 420))
                    self.assertEqual(calls, expected)
                    self.assertEqual(u.mem_read(obj + 115, 1), bytes([0xA2]))
                    remaining = max(0, timer - 2) if active else 48
                    self.assertEqual(u.mem_read(obj + 124, 4), struct.pack(">HH", remaining, 1000))
                    self.assertEqual(u.mem_read(link + 110, 2), struct.pack(">h", 271))
                    height = 999 if active and not timer else 1000
                    self.assertEqual(u.mem_read(obj + 18, 2), struct.pack(">h", height))
