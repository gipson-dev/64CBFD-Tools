"""Check the linked surface flash callback with deterministic engine helpers."""

import struct
import unittest
from pathlib import Path

ENTRY = 0x150CB1F4


class SurfaceFlashTest(unittest.TestCase):
    def test_surface_flash(self):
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
        pos = elf_slot_offset(elf, ENTRY, 1496)
        code = elf[pos : pos + 1496]
        self.assertEqual(code, rom.read_bytes()[0xF86A4:0xF8C7C])
        u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        for base in (0, 0x10000000, 0x15000000):
            u.mem_map(base, 0x200000)
        u.mem_write(ENTRY, code)

        constants = elf_slot_offset(elf, 0x800A05F8, 12)
        u.mem_write(0xA05F8, elf[constants:constants + 12])
        stack = 0x180000

        def word(value):
            return struct.pack(">I", value)

        def hook(cpu, addr, size, data):
            sp = cpu.reg_read(UC_MIPS_REG_SP)
            self.assertEqual(sp, stack - 304)
            a0, a1, a2, a3 = [cpu.reg_read(UC_MIPS_REG_A0 + j) for j in range(4)]
            calls.append(addr)
            result = 0
            if addr == 0x150CB0E0:
                self.assertEqual((a1, a3), (0x80110000, side))
                cpu.mem_write(a0, struct.pack(">fff", 10, -20, 30))
                cpu.mem_write(a2, struct.pack(">f", 32))
                result = int(hit)
            elif addr == 0x150CCD90:
                for ptr, channel in zip((a1, a2, a3), (11, 42, 213)):
                    cpu.mem_write(ptr, struct.pack(">f", channel + 0.5))
            elif addr == 0x1513D668:
                self.assertEqual(cpu.mem_read(a0, 1)[0], 76 if side == 1 else 75)
                self.assertEqual(cpu.mem_read(a0 + 32, 4), struct.pack(">f", 42))
                self.assertEqual(cpu.mem_read(a1, 40), struct.pack(">5h", 11, 42, 213, 255, 0) * 4)
                self.assertEqual(cpu.mem_read(sp + 24, 4), word(72 if side == 1 else 56))
                result = 0x150000 if allocated else 0
            elif addr == 0x10022EC0:
                self.assertEqual((a0, a2), (0x150128, 8))
                cpu.mem_write(a0, bytes(cpu.mem_read(a1, a2)))
            elif addr == 0x1518ABD0:
                self.assertEqual((a1, a2), (0x150000, 2))
                result = int(queued)
            elif addr == 0x1514C678:
                kind = int.from_bytes(cpu.mem_read(sp + 28, 4), "big")
                tint = int.from_bytes(cpu.mem_read(sp + 40, 4), "big")
                particles.append((kind, bytes(cpu.mem_read(tint, 3)) if tint else None))
            cpu.reg_write(UC_MIPS_REG_V0, result)

        # Return zero for both random generators, including the float in f0.
        for addr in (0x150CB0E0, 0x1512D748, 0x151D5404, 0x150CCD90, 0x150ADA68,
                     0x150ADA20, 0x1513D668, 0x10022EC0, 0x1518ABD0, 0x1516972C, 0x1514C678):
            u.mem_write(addr, word(0x03E00008) + word(0x44800000 if addr == 0x150ADA68 else 0))
            u.hook_add(UC_HOOK_CODE, hook, begin=addr, end=addr)

        for side in (1, 2):
            for stage in range(5):
                hit, allocated, queued = stage >= 2, stage >= 3, stage == 4
                calls, particles = [], []
                u.mem_write(0x1101D4, word(int(stage > 0)))
                u.mem_write(0x11007A, bytes([64, 0]))
                u.reg_write(UC_MIPS_REG_A0, 0x80110000)
                u.reg_write(UC_MIPS_REG_A0 + 1, side)
                u.reg_write(UC_MIPS_REG_RA, ENTRY + 2048)
                u.reg_write(UC_MIPS_REG_SP, stack)
                u.emu_start(ENTRY, ENTRY + 2048, count=1000)
                self.assertEqual(u.reg_read(UC_MIPS_REG_PC), ENTRY + 2048)
                self.assertEqual(u.reg_read(UC_MIPS_REG_SP), stack)
                self.assertEqual(calls.count(0x150CB0E0), int(stage > 0))
                self.assertEqual(calls.count(0x1513D668), int(hit))
                self.assertEqual(calls.count(0x1518ABD0), int(allocated))
                self.assertEqual(calls.count(0x1516972C), int(allocated and not queued))
                self.assertEqual(particles, [(14, None), (15, bytes([11, 42, 213]))] if hit else [])
