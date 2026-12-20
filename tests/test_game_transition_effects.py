"""Check the linked transition presets, effect IDs and positional sounds with deterministic engine helpers."""

import struct
import unittest
from pathlib import Path

ENTRY = 0x150B2740


class TransitionEffectsTest(unittest.TestCase):
    def test_transition_effects(self):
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
        pos = elf_slot_offset(elf, ENTRY, 1908)
        code = elf[pos : pos + 1908]
        self.assertEqual(code, rom.read_bytes()[0xDFBF0:0xE0364])
        u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        for base in (0, 0x10000000, 0x15000000):
            u.mem_map(base, 0x200000)
        u.mem_write(ENTRY, code)

        table = elf_slot_offset(elf, 0x8009F920, 0x26C)
        u.mem_write(0x9F920, elf[table:table + 0x26C])

        def word(n):
            return struct.pack(">I", n)

        u.mem_write(0xDBFF0, word(0x80120000))
        u.mem_write(0xBE9E8, word(2))
        self.assertEqual(u.mem_read(0x9FB5C, 4), struct.pack(">f", 0.009615385))

        def hook(cpu, addr, size, data):
            a0, a1, a2 = [cpu.reg_read(UC_MIPS_REG_A0 + j) for j in range(3)]
            calls.append(addr)
            sp = cpu.reg_read(UC_MIPS_REG_SP)
            if addr == 0x1512D748:
                self.assertEqual((a0, a1, a2), (0x80120000 + 2 * 2464, 7, 1))
            elif addr == 0x151A6F00:
                self.assertEqual(cpu.mem_read(a0, 2), struct.pack(">h", 3 + draw))
                self.assertEqual(a2, slot)
            elif addr == 0x1514C858:
                self.assertEqual(cpu.mem_read(sp + 40, 4), cpu.mem_read(0x9FB5C, 4))
                self.assertEqual(cpu.mem_read(sp + 48, 4), word(slot))
            elif addr == 0x15152F70:
                sprays.append((cpu.mem_read(a0 + 57, 1)[0], a1))
            elif addr == 0x151494E0:
                self.assertEqual(a1, 23)
                ids.append(cpu.mem_read(a0, 1)[0])
            elif addr == 0x150B3F5C:
                self.assertEqual(a2, 20)
                self.assertEqual(cpu.mem_read(a1, 12), cpu.mem_read(0x9F920 + index * 16, 12))
            elif addr == 0x10010F88:
                sounds.append(a0)
                xyz = struct.unpack(">iii", cpu.mem_read(sp + 20, 12))
                self.assertEqual(xyz, position)
            cpu.reg_write(UC_MIPS_REG_V0, draw if addr == 0x150ADA20 else 0)

        for addr in (0x1512D748, 0x150ADA20, 0x151A6F00, 0x150ADA68, 0x1514C858,
                     0x151539B4, 0x15152F70, 0x151423D8, 0x151494E0, 0x150B3F5C, 0x10010F88):
            delay = 0x44800000 if addr in (0x150ADA68, 0x151423D8) else 0
            u.mem_write(addr, word(0x03E00008) + word(delay))
            u.hook_add(UC_HOOK_CODE, hook, begin=addr, end=addr)

        for index, position in enumerate(((975, 351, 1723), (1005, 351, -1706), (-1980, 351, -17))):
            for draw, slot in ((0, 0), (1, 255)):
                calls, ids, sprays, sounds = [], [], [], []
                u.reg_write(UC_MIPS_REG_A0, index)
                u.reg_write(UC_MIPS_REG_A0 + 1, slot)
                u.reg_write(UC_MIPS_REG_SP, 0x180000)
                u.reg_write(UC_MIPS_REG_RA, ENTRY + 2048)
                u.emu_start(ENTRY, ENTRY + 2048, count=1200)
                self.assertEqual(u.reg_read(UC_MIPS_REG_PC), ENTRY + 2048)
                self.assertEqual(u.reg_read(UC_MIPS_REG_SP), 0x180000)
                self.assertEqual(calls.count(0x1514C858), draw + 1)
                self.assertEqual(calls.count(0x150B3F5C), 1)
                self.assertEqual(ids, [index * 2, index * 2 + 1])
                self.assertEqual(sprays, [(8, slot), (9, slot)])
                self.assertEqual(sounds, [231, 34])
