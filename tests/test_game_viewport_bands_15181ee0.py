"""Check viewport clipping and edge texture commands in the linked image."""

import struct
import unittest
from pathlib import Path

ENTRY = 0x15181EE0


class ViewportBandsTest(unittest.TestCase):
    def test_clipping_and_texture_order(self):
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
        pos = elf_slot_offset(elf, ENTRY, 1936)
        code = elf[pos : pos + 1936]
        self.assertEqual(code, rom.read_bytes()[0x1AF390:0x1AFB20])
        u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        for address in (0, 0x10000000, 0x15000000):
            u.mem_map(address, 0x200000)
        u.mem_write(ENTRY, code)
        helper = 0x1517F9F4
        offset = elf_slot_offset(elf, helper, 424)
        u.mem_write(helper, elf[offset : offset + 424])
        u.mem_write(0xA72B8, struct.pack(">fff", 0.01, 0.7, 0.7))
        u.mem_write(0x902C8, struct.pack(">II", 1956, 1957))
        u.mem_write(0xBE628, struct.pack(">I", 0x80120000))
        u.mem_write(0x120004, struct.pack(">ff", 320, 240))
        u.mem_write(0x120024, struct.pack(">ffff", 0, 240, 0, 320))

        def resolve(cpu, address, size, data):
            calls.append(tuple(cpu.reg_read(UC_MIPS_REG_A0 + j) for j in range(4)))
            cpu.reg_write(UC_MIPS_REG_V0, calls[-1][0])
            cpu.reg_write(UC_MIPS_REG_PC, cpu.reg_read(UC_MIPS_REG_RA))

        u.hook_add(UC_HOOK_CODE, resolve, begin=0x1510D0EC, end=0x1510D0EC)
        for percent, packets in ((None, 0), (-1, 0), (0, 0), (1, 26), (20, 27), (100, 28), (125, 28)):
            calls = []
            u.mem_write(0xDDE18, struct.pack(">I", 0 if percent is None else 0x80110000))
            u.mem_write(0x110000, struct.pack(">f", percent or 0))
            u.mem_write(0x100000, b"Z" * 256)
            u.reg_write(UC_MIPS_REG_A0, 0x80100000)
            u.reg_write(UC_MIPS_REG_SP, 0x180000)
            u.reg_write(UC_MIPS_REG_RA, ENTRY + 4096)
            u.emu_start(ENTRY, ENTRY + 4096, count=2000)
            self.assertEqual(u.reg_read(UC_MIPS_REG_PC), ENTRY + 4096)
            self.assertEqual(u.reg_read(UC_MIPS_REG_SP), 0x180000)
            self.assertEqual(u.reg_read(UC_MIPS_REG_V0), 0x80100000 + packets * 8)
            self.assertEqual(calls, [(1956, 0, 3, 0), (1957, 0, 3, 0)] if packets else [])
            output = bytes(u.mem_read(0x100000, 256))
            self.assertEqual(output[packets * 8:], b"Z" * (256 - packets * 8))
            if packets:
                words = list(struct.iter_unpack(">II", output[:packets * 8]))
                self.assertEqual([b for a, b in words if a >> 24 == 0xFD], [1956, 1957])
                self.assertEqual(words[-2][1], (409 << 16) | 546)
