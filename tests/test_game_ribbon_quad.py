"""Check ribbon quad registration, helper order and vertex writes."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class RibbonQuadTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_12FDD0.c.o'
        cls.raw, cls.refs = payload(obj, 'func_15102EB8')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_direct_slot(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x130368)
            self.assertEqual(self.linked(0x15102EB8, 924), rom.read(924))
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            self.assertFalse(any('func_15102EB8' in row for row in csv.reader(ledger)))

    def test_callback_and_helper_order(self):
        self.assertEqual(self.linked(0x80089E74, 4), struct.pack('>I', 0x15102EB8))
        self.assertEqual(len(self.refs), 5)
        calls = [symbol for offset in sorted(self.refs)
                 for kind, symbol in self.refs[offset] if kind == 'R_MIPS_26']
        self.assertEqual(calls, ['func_15144B34', 'func_151D5D60', 'memcpy',
                                 'memcpy', 'func_15145548'])

    def test_four_vertex_writes_and_cursor_advances(self):
        words = struct.unpack('>231I', self.raw)
        offsets = [word & 0xFFFF for word in words if word >> 26 == 41]
        self.assertEqual(offsets, [0, 2, 4, 6] * 4)
        self.assertEqual(sum(word >> 26 == 9 and word & 0xFFFF == 16
                             for word in words), 3)
