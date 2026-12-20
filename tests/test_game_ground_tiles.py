"""Check the linked ground tile caller with deterministic engine helpers."""

import struct
import unittest
from pathlib import Path

ENTRY = 0x150CA150


class GroundTilesTest(unittest.TestCase):
    def test_ground_tiles(self):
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
        pos = elf_slot_offset(elf, ENTRY, 2016)
        code = elf[pos : pos + 2016]
        self.assertEqual(code, rom.read_bytes()[0xF7600:0xF7DE0])
        u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        for base in (0, 0x10000000, 0x15000000):
            u.mem_map(base, 0x200000)
        u.mem_write(ENTRY, code)

        constants = elf_slot_offset(elf, 0x800A05A0, 12)
        u.mem_write(0xA05A0, elf[constants:constants + 12])
        stack = 0x180000

        def word(value):
            return struct.pack(">I", value)

        def hook(cpu, addr, size, data):
            sp = cpu.reg_read(UC_MIPS_REG_SP)
            self.assertEqual(sp, stack - 24 - 360)
            a0, a1, a2, a3 = [cpu.reg_read(UC_MIPS_REG_A0 + j) for j in range(4)]
            calls.append(addr)
            result = 0
            if addr == 0x1504715C:
                self.assertEqual(a1, 0x80110000)
                cpu.mem_write(a0, bytes(36))
            elif addr == 0x15046C80:
                result = int(hit)
                cpu.mem_write(a3, struct.pack(">f", 32))
            elif addr == 0x150CCD90:
                for ptr in (a1, a2, a3):
                    cpu.mem_write(ptr, struct.pack(">f", 42))
            elif addr == 0x150C88D0:
                self.assertEqual(cpu.mem_read(a0 + 4, 4), struct.pack(">f", 32 if hit else -10))
            elif addr == 0x151423D8:
                cpu.mem_write(0, struct.pack(">f", int(a0 == 192)))
            elif addr == 0x1513C5B0:
                tiles.append((cpu.mem_read(a0 + 6, 1)[0], struct.unpack(">fff", cpu.mem_read(sp + 16, 12))))
            cpu.reg_write(UC_MIPS_REG_V0, result)

        for addr in (0x1504715C, 0x1512D748, 0x15046C80, 0x150CCD90, 0x151D5404,
                     0x150C88D0, 0x151423D8, 0x150ADA68, 0x150ADA20, 0x1513C5B0,
                     0x150CA930, 0x1514C678):
            delay = {0x151423D8: 0xC4000000, 0x150ADA68: 0x44800000}.get(addr, 0)
            u.mem_write(addr, word(0x03E00008) + word(delay))
            u.hook_add(UC_HOOK_CODE, hook, begin=addr, end=addr)

        caller = 0x15070014
        start = elf_slot_offset(elf, caller, 40)
        u.mem_write(caller, elf[start:start + 40])
        u.mem_write(0x110180, struct.pack(">f", -10))
        u.mem_write(0xDBFF0, word(0x80120000))
        for stage in range(3):
            hit = stage == 2
            calls, tiles = [], []
            u.mem_write(0xD154C, word(0x80110000 if stage else 0))
            u.reg_write(UC_MIPS_REG_RA, ENTRY + 2048)
            u.reg_write(UC_MIPS_REG_SP, stack)
            u.emu_start(caller, ENTRY + 2048, count=5000)
            self.assertEqual(u.reg_read(UC_MIPS_REG_PC), ENTRY + 2048)
            self.assertEqual(u.reg_read(UC_MIPS_REG_SP), stack)
            self.assertEqual(len(calls), (0, 6, 19)[stage])
            self.assertEqual(calls.count(0x150C88D0), int(stage > 0))
            self.assertEqual(tiles, [(81, (176, 42, 176)), (82, (176, 42, -176)),
                                     (83, (-176, 42, 176)), (84, (-176, 42, -176))] if hit else [])
