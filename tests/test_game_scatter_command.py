"""Check the linked scatter command and optional child allocation with deterministic engine helpers."""

import struct
import unittest
from pathlib import Path

ENTRY = 0x150DECC0


class ScatterCommandTest(unittest.TestCase):
    def test_scatter_command(self):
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
        pos = elf_slot_offset(elf, ENTRY, 1652)
        code = elf[pos : pos + 1652]
        self.assertEqual(code, rom.read_bytes()[0x10C170:0x10C7E4])
        u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        for base in (0, 0x10000000, 0x15000000):
            u.mem_map(base, 0x200000)
        u.mem_write(ENTRY, code)

        caller = 0x1509D180
        for addr, length in ((caller, 0x600), (0x8009F0D4, 208), (0x800A0D60, 0x1F4),
                             (0x80088960, 24), (0x800A5480, 12)):
            offset = elf_slot_offset(elf, addr, length)
            u.mem_write(addr & 0x1FFFFFFF, elf[offset:offset + length])

        def word(n):
            return struct.pack(">I", n)

        u.mem_write(0xDBFF0, word(0x80120000))
        u.mem_write(0x82FA4, word(1))
        u.mem_write(0x120380 + 2464, struct.pack(">f", 90))
        point = struct.pack(">fff", 20, -30, 40)

        def hook(cpu, addr, size, data):
            a0, a1, a2 = [cpu.reg_read(UC_MIPS_REG_A0 + j) for j in range(3)]
            calls.append(addr)
            result = 0
            if addr == 0x1513264C:
                self.assertEqual((a1, a2), (3, 255))
                i = len(effects)
                group = int(struct.unpack(">f", cpu.mem_read(0xA0EC8 + 4 * i, 4))[0])
                value = struct.unpack(">f", cpu.mem_read(a0 + 56, 4))[0]
                self.assertEqual(value, (28, 23, 15)[group])
                effects.append(struct.unpack(">HH", cpu.mem_read(a0 + 84, 4)))
            elif addr == 0x151A6F00:
                self.assertEqual(cpu.mem_read(a0 + 4, 12), point)
                self.assertEqual(cpu.mem_read(a0 + 24, 2), bytes(2))
                self.assertEqual(a2, 255)
            elif addr == 0x15149130:
                result = 0x80150000 if allocated else 0
            elif addr == 0x10022EC0:
                self.assertEqual((a0, a2), (0x80150028, 12))
                cpu.mem_write(a0 & 0x1FFFFFFF, bytes(cpu.mem_read(a1 & 0x1FFFFFFF, a2)))
            elif addr == 0x150E81A8:
                self.assertEqual((a0, a1, a2), (4, 255, 1))
            cpu.reg_write(UC_MIPS_REG_V0, result)

        for addr in (0x150ADA68, 0x150ADA20, 0x1513264C, 0x15165F80, 0x151D5404,
                     0x151D5334, 0x151D5514, 0x151D3FF4, 0x151541B8, 0x151A6F00,
                     0x15149130, 0x10022EC0, 0x150E81A8):
            u.mem_write(addr, word(0x03E00008) + word(0x44800000 if addr == 0x150ADA68 else 0))
            u.hook_add(UC_HOOK_CODE, hook, begin=addr, end=addr)

        for selector, allocated in ((4, False), (999, False), (999, True)):
            calls, effects = [], []
            u.mem_write(0x150000, b"Q" * 64)
            u.mem_write(0x110000, struct.pack(">5i", 0, selector, 20, -30, 40))
            u.reg_write(UC_MIPS_REG_A0, 7)
            u.reg_write(UC_MIPS_REG_A0 + 1, 0x80110000)
            u.reg_write(UC_MIPS_REG_SP, 0x180000)
            u.reg_write(UC_MIPS_REG_RA, ENTRY + 2048)
            u.emu_start(caller, ENTRY + 2048, count=5000)
            self.assertEqual(u.reg_read(UC_MIPS_REG_PC), ENTRY + 2048)
            self.assertEqual(u.reg_read(UC_MIPS_REG_SP), 0x180000)
            if selector != 999:
                self.assertEqual(calls, [0x150E81A8])
                continue
            self.assertEqual(effects, [(130, 197)] * 15)
            self.assertEqual(calls.count(0x150ADA68), 31)
            self.assertEqual(calls.count(0x150ADA20), 32)
            self.assertEqual(calls.count(0x151A6F00), 1)
            self.assertEqual(calls.count(0x15149130), 1)
            expected = b"Q" * 40 + (point if allocated else b"Q" * 12) + b"Q" * 12
            self.assertEqual(u.mem_read(0x150000, 64), expected)
