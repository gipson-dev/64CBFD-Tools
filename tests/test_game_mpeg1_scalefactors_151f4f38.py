"""Check MPEG-1 scalefactors with the linked bit reader and synthetic input."""

import struct
import unittest
from pathlib import Path

ENTRY = 0x151F4F38


class Mpeg1ScalefactorTest(unittest.TestCase):
    def test_band_widths_and_granule_reuse(self):
        try:
            from unicorn import (
                UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32, Uc,
            )
            from unicorn.mips_const import (
                UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2, UC_MIPS_REG_A3, UC_MIPS_REG_PC, UC_MIPS_REG_RA,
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
        pos = elf_slot_offset(elf, ENTRY, 2132)
        code = elf[pos : pos + 2132]
        self.assertEqual(code, rom.read_bytes()[0x2223E8:0x222C3C])
        u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        for address in (0, 0x10000000, 0x15000000):
            u.mem_map(address, 0x200000)
        u.mem_write(ENTRY, code)
        write = u.mem_write

        reader = elf_slot_offset(elf, 0x151F8960, 52)
        write(0x151F8960, elf[reader : reader + 52])
        # Long and short band boundaries followed by the two width rows.
        write(0xAEB54, bytes([
            0, 6, 11, 16, 21, 0, 6, 12,
            0, 0, 0, 0, 3, 1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4,
            0, 1, 2, 3, 0, 1, 2, 3, 1, 2, 3, 1, 2, 3, 2, 3,
        ]))
        for granule, channel, short, mixed, reuse, index, consumed in (
            (0, 0, 0, 0, 0, 0, 0),
            (0, 1, 0, 0, 15, 15, 74),
            (1, 0, 0, 0, 15, 15, 0),
            (1, 1, 0, 0, 3, 15, 30),
            (0, 1, 1, 0, 0, 15, 126),
            (1, 0, 1, 1, 0, 15, 122),
        ):
            ctx = bytearray([0xFF]) * 0x4100
            struct.pack_into(">I", ctx, 0x2020, 5)
            for j, value in enumerate((index, short, 2, mixed)):
                struct.pack_into(">I", ctx, 0x3C90 + 4 * (granule + channel) + 8 * j, value)
            for j in range(4):
                struct.pack_into(">I", ctx, 0x3BF8 + 128 * channel + 4 * j, (reuse >> j) & 1)
            write(0x100000, bytes(ctx))
            u.reg_write(UC_MIPS_REG_A0, 0x80100000)
            u.reg_write(UC_MIPS_REG_A1, granule)
            u.reg_write(UC_MIPS_REG_A2, channel)
            u.reg_write(UC_MIPS_REG_SP, 0x180000)
            u.reg_write(UC_MIPS_REG_RA, ENTRY + 4096)
            u.emu_start(ENTRY, ENTRY + 4096, count=6000)
            self.assertEqual(u.reg_read(UC_MIPS_REG_PC), ENTRY + 4096)
            self.assertEqual(u.reg_read(UC_MIPS_REG_V0), 1)
            self.assertEqual(u.mem_read(0x102020, 4), struct.pack(">I", 5 + consumed))
            start = 0x103D08 + (granule + channel) * 248
            bands = struct.unpack(">62I", u.mem_read(start, 248))
            if short:
                for window in range(3):
                    first = 23 + window * 13
                    self.assertEqual(bands[first + 6 : first + 13], (7,) * 6 + (0,))
                    self.assertEqual(bands[first], 0xFFFFFFFF if mixed else 15)
                if mixed:
                    self.assertEqual(bands[:8], (15,) * 8)
            else:
                self.assertEqual(bands[22], 0)
                self.assertEqual(bands[0], 0xFFFFFFFF if granule else (15 if index else 0))
                self.assertEqual(bands[20], 0xFFFFFFFF if granule and reuse == 15 else (7 if index else 0))
