"""Check surface quad registration, helper order and vertex writes."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class SurfaceQuadTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_12DAB0.c.o'
        cls.raw, cls.refs = payload(obj, 'func_15101F50')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_direct_slot(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x12F400)
            self.assertEqual(self.linked(0x15101F50, 860), rom.read(860))
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            self.assertFalse(any('func_15101F50' in row for row in csv.reader(ledger)))

    def test_callback_and_helper_order(self):
        self.assertEqual(self.linked(0x80089E68, 4), struct.pack('>I', 0x15101F50))
        self.assertEqual(len(self.refs), 6)
        calls = [symbol for offset in sorted(self.refs)
                 for kind, symbol in self.refs[offset] if kind == 'R_MIPS_26']
        self.assertEqual(calls, ['func_151D5D60', 'memcpy', 'memcpy',
                                 'func_15144E80', 'func_15145128', 'func_15145128'])

    def test_only_positions_and_flags_written_by_halfword_stores(self):
        words = struct.unpack('>215I', self.raw)
        offsets = [word & 0xFFFF for word in words if word >> 26 == 41]
        self.assertEqual(offsets, [16 * vertex + field for vertex in range(4)
                                   for field in (0, 2, 4, 6)])
