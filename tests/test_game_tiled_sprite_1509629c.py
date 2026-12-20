"""Check partial tile boundaries and flips in the retail sprite renderer."""

import struct
import unittest
from pathlib import Path

ENTRY = 0x1509629C


class TiledSpriteTest(unittest.TestCase):
    def test_partial_rows_restart_for_each_column(self):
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

        root = Path(__file__).resolve().parents[2] / "conker"
        rom = root / "conker.us.bin"
        if not rom.exists():
            self.skipTest("Requires local US retail image")
        code = rom.read_bytes()[0xC374C:0xC3DE4]
        self.assertEqual(len(code), 422 * 4)
        cpu = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        cpu.mem_map(0, 0x200000)
        cpu.mem_map(0x15000000, 0x200000)
        cpu.mem_write(ENTRY, code)
        cpu.mem_write(0x110000, struct.pack(">IBBHHBB", 300, 4, 0, 32, 16, 2, 1))

        def load_tile(u, address, size, data):
            cursor, descriptor, index, palette = (
                u.reg_read(UC_MIPS_REG_A0 + j) for j in range(4)
            )
            self.assertEqual((index, palette), (0, 0))
            args = u.mem_read(u.reg_read(UC_MIPS_REG_SP) + 16, 20)
            self.assertEqual(struct.unpack(">5I", args), (0, 0, 0, 2, 3))
            desc = u.mem_read(descriptor & 0x1FFFFFFF, 12)
            tiles.append(struct.unpack(">IBxHHBB", desc))
            u.reg_write(UC_MIPS_REG_V0, cursor + 8)
            u.reg_write(UC_MIPS_REG_PC, u.reg_read(UC_MIPS_REG_RA))

        cpu.hook_add(UC_HOOK_CODE, load_tile, begin=0x15094F70, end=0x15094F70)
        for flags in range(8):
            with self.subTest(flags=flags):
                tiles = []
                # Center a 45 by 21 sprite at unit scale with its origin at (0, 0).
                args = struct.pack(">ff6i", 22.5, 10.5, 45, 21, flags, 5, 2, 3)
                cpu.mem_write(0x180010, args)
                cpu.mem_write(0x100000, bytes(160))
                for j, value in enumerate((0x80100000, 0x80110000, 0x45800000, 0x45800000)):
                    cpu.reg_write(UC_MIPS_REG_A0 + j, value)
                cpu.reg_write(UC_MIPS_REG_SP, 0x180000)
                cpu.reg_write(UC_MIPS_REG_RA, ENTRY + 4096)
                cpu.emu_start(ENTRY, ENTRY + 4096, count=4000)
                self.assertEqual(cpu.reg_read(UC_MIPS_REG_PC), ENTRY + 4096)
                self.assertEqual(cpu.reg_read(UC_MIPS_REG_SP), 0x180000)
                self.assertEqual(cpu.reg_read(UC_MIPS_REG_V0), 0x80100080)
                border = 2 if flags & 1 else 0
                split_x, split_y = 32 - border, 5 + border
                self.assertEqual(len(tiles), 4)
                for i, desc in enumerate(tiles):
                    column, row = divmod(i, 2)
                    x0, x1 = (split_x, 45) if column else (0, split_x)
                    y0, y1 = (split_y, 21) if row else (0, split_y)
                    self.assertEqual(desc, (312 + i, 1, x1 - x0 + border, y1 - y0 + border, 2, 1))
                    s = (287 if flags & 2 else 256) * 32 + 5 + border * 16
                    t = (271 if flags & 4 else 256) * 32 + border * 16
                    dx = 0xFC00 if flags & 2 else 0x400
                    dy = 0xFC00 if flags & 4 else 0x400
                    words = struct.unpack(">6I", cpu.mem_read(0x100008 + i * 32, 24))
                    self.assertEqual(words, (
                        0xE4000000 | ((x1 + 2) << 14) | (y1 << 2),
                        (x0 << 14) | (y0 << 2),
                        0xE1000000, (s << 16) | t,
                        0xF1000000, (dx << 16) | dy,
                    ))

    def test_retail_trace_and_packet_change(self):
        try:
            import unicorn  # noqa: F401
        except ImportError:
            self.skipTest("Requires Unicorn")
        from itertools import islice
        from tools.experiments.tiled_sprite_trace import check, trace

        rom = Path(__file__).resolve().parents[2] / "conker/conker.us.bin"
        if not rom.exists():
            self.skipTest("Requires local US retail image")
        retail = rom.read_bytes()[0xC374C:0xC3DE4]
        check(retail, retail)
        # Case 27 clips a partial first row above the screen. Both columns
        # must restart with that row height or the second T correction drifts.
        record, _ = next(islice(trace(retail), 27, None))
        tiles = list(struct.iter_unpack("<12I", record[4:]))
        self.assertEqual([tile[3] for tile in tiles], [5, 16, 5, 16])
        self.assertEqual([tile[9] & 0xFFFF for tile in tiles], [11728, 11632, 11728, 11632])

        # Change the normal horizontal texture origin by one texel.
        altered = bytearray(retail)
        self.assertEqual(struct.unpack_from(">I", altered, 48 * 4)[0], 0x24182000)
        struct.pack_into(">I", altered, 48 * 4, 0x24182020)
        with self.assertRaisesRegex(ValueError, "packet mismatch in case 0$"):
            check(retail, bytes(altered))
