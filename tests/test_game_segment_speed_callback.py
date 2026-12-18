"""Check segment speed callback, dispatch table and random stream."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class SegmentSpeedCallbackTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_1C0B10.c.o'
        cls.raw, cls.refs = payload(obj, 'func_151938FC')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_selector_three_and_full_slot(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x22E5F8)
            self.assertEqual(self.linked(0x80089B38, 36), rom.read(36))
            self.assertEqual(self.linked(0x80089B44, 4), struct.pack('>I', 0x151938FC))
            rom.seek(0x162628)
            self.assertEqual(struct.unpack('>II', rom.read(8)), (0x0320F809, 0xE7AC0080))
            rom.seek(0x1C0DAC)
            self.assertEqual(self.linked(0x151938FC, 233 * 4), rom.read(233 * 4))

    def test_random_stream_and_emitter(self):
        self.assertEqual(len(self.raw), 232 * 4)
        self.assertEqual(len(self.refs), 27)
        calls = [symbol for offset in sorted(self.refs)
                 for kind, symbol in self.refs[offset] if kind == 'R_MIPS_26']
        self.assertEqual(calls, ['func_1515C0F8', 'func_150ADA20']
                         + ['func_150ADA68'] * 8 + ['func_15157898'])

    def test_speed_threshold_and_constants(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            self.assertFalse(any('func_151938FC' in row for row in csv.reader(ledger)))
        self.assertEqual(self.linked(0x800A81EC, 32),
                         struct.pack('>8f', 8.1, 0.001, 0.01, 0.01,
                                     0.001, 0.9828829765, 1814, 0.001))
