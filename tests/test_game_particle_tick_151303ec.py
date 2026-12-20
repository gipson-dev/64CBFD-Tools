"""Exercise the particle tick with controlled update and finalization callbacks."""

import struct
import unittest
from pathlib import Path

ENTRY = 0x151303EC


class ParticleTickTest(unittest.TestCase):
    def test_animation_boundaries_and_callback_order(self):
        try:
            from unicorn import (
                UC_HOOK_CODE, UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32, Uc,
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
        pos = elf_slot_offset(elf, ENTRY, 1712)
        code = elf[pos : pos + 1712]
        self.assertEqual(code, rom.read_bytes()[0x15D89C:0x15DF4C])
        u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        for address in (0, 0x10000000, 0x15000000):
            u.mem_map(address, 0x200000)
        u.mem_write(ENTRY, code)
        write = u.mem_write

        def word(address, value):
            write(address, struct.pack(">I", value))


        particle = 0x100000
        update, finish, dispose = 0x15100000, 0x15100010, 0x1516972C
        calls = []

        def callback(cpu, pc, size, data):
            self.assertEqual(cpu.reg_read(UC_MIPS_REG_A0), 0x80100000)
            if pc == update:
                old = cpu.reg_read(UC_MIPS_REG_A0 + 1)
                self.assertEqual(cpu.mem_read(old, 12), struct.pack(">fff", 1, 2, 3))
                cpu.reg_write(UC_MIPS_REG_V0, keep)
            calls.append(pc)

        for target in (update, finish, dispose):
            write(target, struct.pack(">II", 0x03E00008, 0))
            u.hook_add(UC_HOOK_CODE, callback, begin=target, end=target)
        word(0x89760, update)
        word(0x89800, finish)
        word(0xBE9E4, 1)
        write(0xBE9A4, struct.pack(">f", 1))
        write(0x90B64, bytes([2]))
        limit = (2 << 16) - 1

        for flags, start, step, keep, frame, rate, expected in (
            (0, limit - 1, 1, 1, limit, 1, [update]),
            (0, limit, 2, 1, 2, 2, [update]),
            (0, 0, -2, 1, limit - 2, -2, [update]),
            (8, limit, 2, 1, limit - 2, -2, [update]),
            (8, 0, -2, 1, 2, 2, [update]),
            (16, limit, 1, 1, limit + 1, 1, [finish, dispose]),
            (32, 0, -1, 1, -1, -1, [finish, dispose]),
            (1, 0, 1, 1, 0, 1, [finish, dispose]),
            (0, 0, 1, 0, 1, 1, [update, finish, dispose]),
        ):
            calls.clear()
            write(particle, bytes(128))
            write(particle + 28, struct.pack(">ii", start, step))
            write(particle + 64, struct.pack(">fff", 1, 2, 3))
            write(particle + 88, struct.pack(">fff", 4, 5, 6))
            word(particle + 104, flags | 4)
            u.reg_write(UC_MIPS_REG_A0, 0x80100000)
            u.reg_write(UC_MIPS_REG_RA, ENTRY + 4096)
            u.reg_write(UC_MIPS_REG_SP, 0x180000)
            u.emu_start(ENTRY, ENTRY + 4096, count=2000)
            self.assertEqual(u.reg_read(UC_MIPS_REG_PC), ENTRY + 4096)
            self.assertEqual(u.reg_read(UC_MIPS_REG_SP), 0x180000)
            self.assertEqual(calls, expected)
            self.assertEqual(u.mem_read(particle + 28, 8), struct.pack(">ii", frame, rate))
            self.assertEqual(u.mem_read(particle + 64, 12), struct.pack(">fff", 5, 7, 9))
