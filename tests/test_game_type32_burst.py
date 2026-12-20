"""Check the linked type-32 bursts and first-pass allocation failure with deterministic engine helpers."""

import struct
import unittest
from pathlib import Path

ENTRY = 0x150BC488


class ActorBurstTest(unittest.TestCase):
    def test_paired_emitter_command(self):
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
        pos = elf_slot_offset(elf, ENTRY, 1844)
        code = elf[pos : pos + 1844]
        self.assertEqual(code, rom.read_bytes()[0xE9938:0xEA06C])
        u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        for base in (0, 0x10000000, 0x15000000):
            u.mem_map(base, 0x200000)
        u.mem_write(ENTRY, code)

        site = elf_slot_offset(elf, 0x1507DABC, 8)
        self.assertEqual(elf[site:site + 8], struct.pack(">II", 0x0D42F122, 0x02002025))
        offset = elf_slot_offset(elf, 0x8009FEBC, 40)
        u.mem_write(0x9FEBC, elf[offset:offset + 40])

        def hook(cpu, addr, size, data):
            result = 0
            calls.append(addr)
            if addr == 0x150ADA20:
                result = random_bits
            if addr == 0x15132A4C:
                packet = cpu.reg_read(UC_MIPS_REG_A0)
                flags.append(struct.unpack(">I", cpu.mem_read(packet + 80, 4))[0])
                result = 0x80150000 if allocated else 0
            cpu.reg_write(UC_MIPS_REG_V0, result)

        for addr in (0x150ADA68, 0x150ADA20, 0x151423D8, 0x15132A4C, 0x151DA6F8):
            delay = 0x44800000 if addr in (0x150ADA68, 0x151423D8) else 0
            u.mem_write(addr, struct.pack(">II", 0x03E00008, delay))
            u.hook_add(UC_HOOK_CODE, hook, begin=addr, end=addr)

        for kind, active, allocated, random_bits in (
            (31, 1, True, 0), (32, 0, True, 0), (32, 1, True, 0),
            (32, 1, False, 3), (32, 1, True, 3),
        ):
            calls, flags = [], []
            u.mem_write(0x120000, struct.pack(">IB", active, kind))
            u.mem_write(0x1200E4, struct.pack(">h", 25))
            u.reg_write(UC_MIPS_REG_A0, 0x80120000)
            u.reg_write(UC_MIPS_REG_SP, 0x180000)
            u.reg_write(UC_MIPS_REG_RA, ENTRY + 2048)
            u.emu_start(ENTRY, ENTRY + 2048, count=10000)
            self.assertEqual(u.reg_read(UC_MIPS_REG_PC), ENTRY + 2048)
            self.assertEqual(u.reg_read(UC_MIPS_REG_SP), 0x180000)
            if kind != 32 or not active:
                self.assertEqual(calls, [])
                continue
            primary = 6 + random_bits if allocated else 1
            self.assertEqual(flags, [0x29E9] * primary + [0x39E8] * (2 * (random_bits & 1)))
            self.assertEqual(calls.count(0x151DA6F8), 2 + random_bits)
