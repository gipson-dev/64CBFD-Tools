"""Check the framebuffer lens callback and its sampling constants."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class FramebufferLensTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_1F4650.c.o'
        cls.raw, cls.refs = payload(obj, 'func_151CB110')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_lens_slot_and_guards(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x1F85C0)
            self.assertEqual(self.linked(0x151CB110, 908), rom.read(908))
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            rows = [r for r in csv.reader(ledger) if 'func_151CB110' in r]
        self.assertEqual(len(rows), 33)
        self.assertEqual(len({int(r[2], 16) for r in rows}), 33)

    def test_draw_callback(self):
        self.assertEqual(self.linked(0x8008B0DC, 4), struct.pack('>I', 0x151CB110))
        self.assertEqual(self.linked(0x1515FEF0, 8), struct.pack('>2I', 0x0320F809, 0))
        calls = [(offset, symbol) for offset in sorted(self.refs)
                 for kind, symbol in self.refs[offset] if kind == 'R_MIPS_26']
        self.assertEqual(calls, [(172, 'memcpy'), (260, 'func_15145A0C'),
                                 (420, 'func_15145A0C')])

    def test_lens_constants(self):
        self.assertEqual(len(self.refs), 17)
        self.assertEqual(self.linked(0x800AAE9C, 12),
                         bytes.fromhex('3f2b580b 3daaaaab 3daaaaab'))
        for hi, lo, symbol in [(312, 388, 'D_800AAE9C'), (440, 784, 'D_800AAEA0'),
                               (808, 812, 'D_800AAEA4')]:
            self.assertEqual(self.refs[hi], [('R_MIPS_HI16', symbol)])
            self.assertEqual(self.refs[lo], [('R_MIPS_LO16', symbol)])
