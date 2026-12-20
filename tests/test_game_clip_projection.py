"""Exercise the linked polygon projector with retail clipping callbacks."""

import struct
import unittest
from pathlib import Path

ENTRY = 0x15185F24


class ClipProjectionTest(unittest.TestCase):
    def test_clip_projection(self):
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
        pos = elf_slot_offset(elf, ENTRY, 1544)
        code = elf[pos : pos + 1544]
        self.assertEqual(code, rom.read_bytes()[0x1B33D4:0x1B39DC])
        u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        for base in (0, 0x10000000, 0x15000000):
            u.mem_map(base, 0x200000)
        u.mem_write(ENTRY, code)

        # The caller is still a stub in the linked image. Check its retail ABI.
        self.assertEqual(rom.read_bytes()[0x1B434C:0x1B4360], struct.pack(
            ">5I", 0x24050003, 0x2406001A, 0x02C03825, 0x0D4617C9, 0xAFB90014))
        for addr, size in ((0x15185400, ENTRY - 0x15185400), (0x8008D498, 80)):
            start = elf_slot_offset(elf, addr, size)
            u.mem_write(addr & 0x1FFFFFFF, elf[start:start + size])
        u.mem_write(0xD3688, struct.pack(">ff", -128, -8))
        u.mem_write(0xDE02C, struct.pack(">f", 240))
        planes = []

        def record(cpu, *_):
            planes.append(cpu.reg_read(UC_MIPS_REG_A0 + 2))

        u.hook_add(UC_HOOK_CODE, record, begin=0x15185DD4, end=0x15185DD4)
        for count in (0, 3):
            for split in (0, 1):
                planes.clear()
                for j, (x, y) in enumerate(((-8, -8), (8, -8), (0, 8))):
                    u.mem_write(0x120000 + j * 20, struct.pack(
                        ">fffII", x, y, -64, 0x80110000 + j * 6, 0))
                    u.mem_write(0x110000 + j * 6, struct.pack(">hhh", j, 10, -j))
                u.mem_write(0x180010, struct.pack(">II", 0x80140000, split))
                u.mem_write(0x130000, b"_" * 432)
                for r, arg in enumerate((0x80120000, count, 26, 0x80130000)):
                    u.reg_write(UC_MIPS_REG_A0 + r, arg)
                u.reg_write(UC_MIPS_REG_SP, 0x180000)
                u.reg_write(UC_MIPS_REG_RA, ENTRY + 4096)
                u.emu_start(ENTRY, ENTRY + 4096, count=100000)
                self.assertEqual(u.reg_read(UC_MIPS_REG_PC), ENTRY + 4096)
                self.assertEqual(u.reg_read(UC_MIPS_REG_SP), 0x180000)
                self.assertEqual(planes, list(range(6)) + [6, 7, 8, 8, 9, 9] * split)
                n = u.reg_read(UC_MIPS_REG_V0)
                self.assertLessEqual(n, 26)
                ends = struct.unpack(">5I", u.mem_read(0x140000, 20))
                self.assertEqual(ends, tuple(sorted(ends)))
                self.assertEqual((ends[0], ends[4]), (0, n))
                self.assertEqual(u.mem_read(0x130000 + n * 16, 16), b"_" * 16)
                if count and split:
                    self.assertGreater(n, 0)
                if not split:
                    self.assertEqual(ends, (0, count, count, count, count))
                    if count:
                        self.assertEqual(u.mem_read(0x130000, 16), struct.pack(
                            ">hhhHhh4B", 0, 10, 0, 0, 896, 1151, 0, 0, 0, 128))
