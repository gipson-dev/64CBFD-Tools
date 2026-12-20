"""Check the linked type-32 mark, particle passes and positional sound with deterministic engine helpers."""

import struct
import unittest
from pathlib import Path

ENTRY = 0x150BBB5C


class MarkedBurstTest(unittest.TestCase):
    def test_marked_burst(self):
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
        pos = elf_slot_offset(elf, ENTRY, 2348)
        code = elf[pos : pos + 2348]
        self.assertEqual(code, rom.read_bytes()[0xE900C:0xE9938])
        u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        for base in (0, 0x10000000, 0x15000000):
            u.mem_map(base, 0x200000)
        u.mem_write(ENTRY, code)

        site = elf_slot_offset(elf, 0x1507DACC, 8)
        self.assertEqual(elf[site:site + 8], struct.pack(">II", 0x0D42EED7, 0x02002025))
        offset = elf_slot_offset(elf, 0x8009FEA8, 20)
        u.mem_write(0x9FEA8, elf[offset:offset + 20])

        def hook(cpu, addr, size, data):
            args = [cpu.reg_read(UC_MIPS_REG_A0 + i) for i in range(4)]
            sp = cpu.reg_read(UC_MIPS_REG_SP)
            calls.append(addr)
            if addr == 0x1516865C:
                self.assertEqual(args[1:], [255] * 3)
                self.assertEqual(cpu.mem_read(sp + 16, 4), struct.pack(">I", 255))
                self.assertEqual(cpu.mem_read(args[0] + 128, 4), struct.pack(">I", alpha))
                self.assertEqual(struct.unpack(">8h", cpu.mem_read(args[0] + 136, 16)),
                                 (0, 128, 15, 52, -27, 25, 50, -8))
            elif addr == 0x15132A4C:
                flags.append(struct.unpack(">I", cpu.mem_read(args[0] + 80, 4))[0])
            elif addr == 0x10010F88:
                self.assertEqual(args, [170, 26000, 0, 0])
                self.assertEqual(struct.unpack(">6i", cpu.mem_read(sp + 16, 24)),
                                 (0, 15, 23, -27, 200, 2000))
            cpu.reg_write(UC_MIPS_REG_V0, bits if addr == 0x150ADA20 else 0)

        for addr in (0x150ADA68, 0x150ADA20, 0x151423D8, 0x15132A4C, 0x151DA6F8,
                     0x1516865C, 0x15168800, 0x10010F88):
            delay = 0x44800000 if addr in (0x150ADA68, 0x151423D8) else 0
            u.mem_write(addr, struct.pack(">II", 0x03E00008, delay))
            u.hook_add(UC_HOOK_CODE, hook, begin=addr, end=addr)

        for kind, active, faded, bits in (
            (31, 1, 0, 0), (32, 0, 0, 0), (32, 1, 0, 0), (32, 1, 1, 3),
        ):
            calls, flags = [], []
            alpha = 63 if faded else 255
            u.mem_write(0x120000, struct.pack(">IB", active, kind))
            u.mem_write(0x120014, struct.pack(">3f", 15.5, 23.25, -27.75))
            u.mem_write(0x1200E4, struct.pack(">hh", 25, 50))
            u.mem_write(0x120180, struct.pack(">fI", -8.0, 96))
            u.mem_write(0x1201D4, struct.pack(">I", faded))
            u.reg_write(UC_MIPS_REG_A0, 0x80120000)
            u.reg_write(UC_MIPS_REG_SP, 0x180000)
            u.reg_write(UC_MIPS_REG_RA, ENTRY + 4096)
            u.emu_start(ENTRY, ENTRY + 4096, count=15000)
            self.assertEqual(u.reg_read(UC_MIPS_REG_PC), ENTRY + 4096)
            self.assertEqual(u.reg_read(UC_MIPS_REG_SP), 0x180000)
            if kind != 32 or not active:
                self.assertEqual(calls, [])
                continue
            self.assertEqual(flags, [0x29E9] * (6 + bits) + [0x39E8] * 2)
            effects = [a for a in calls if a not in (0x150ADA68, 0x150ADA20, 0x151423D8)]
            self.assertEqual(effects, [0x1516865C, 0x15168800] + [0x15132A4C] * (6 + bits)
                             + [0x151DA6F8] * (10 + bits) + [0x15132A4C] * 2 + [0x10010F88])
