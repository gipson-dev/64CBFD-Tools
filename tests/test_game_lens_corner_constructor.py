"""Check the lens constructor and its framebuffer callback."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class LensCornerConstructorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_1F4650.c.o'
        cls.raw, cls.refs = payload(obj, 'func_151CAD28')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_slot_without_guards(self):
        self.assertEqual(len(self.raw), 1000)
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x1F81D8)
            self.assertEqual(self.linked(0x151CAD28, 1000), rom.read(1000))
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as f:
            self.assertFalse(any(r[1] == 'func_151CAD28' for r in csv.reader(f)))

    def test_corner_sprites_and_lens_record(self):
        self.assertEqual(len(self.refs), 18)
        calls = [symbol for off in sorted(self.refs)
                 for kind, symbol in self.refs[off] if kind == 'R_MIPS_26']
        self.assertEqual(calls, ['func_1515548C', 'memcpy'] * 4 + ['func_1515FF74', 'memcpy'])
        globals_used = [symbol for off in sorted(self.refs)
                        for kind, symbol in self.refs[off] if kind == 'R_MIPS_HI16']
        self.assertEqual(globals_used, ['D_80082FA0', 'D_800BE616', 'D_800BE628', 'D_800BE620'])

    def test_dispatch_and_framebuffer_callback(self):
        for site in (0x151C9C88, 0x151C9C9C):
            self.assertEqual(self.linked(site, 8), struct.pack('>II', 0x0D472B4A, 0x00002825))
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x1F85C0)
            self.assertEqual(self.linked(0x151CB110, 908), rom.read(908))
