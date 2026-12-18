"""Check height sample strength, retail caller and helper references."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class HeightSampleStrengthTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_1AFC80.c.o'
        cls.raw, cls.refs = payload(obj, 'func_15182FDC')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_retail_caller_and_full_slot(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x1AFD58)
            self.assertEqual(struct.unpack('>II', rom.read(8)), (0x0D460BF7, 0x02E03025))
            rom.seek(0x1B048C)
            self.assertEqual(self.linked(0x15182FDC, 173 * 4), rom.read(173 * 4))

    def test_sample_projection_calls(self):
        self.assertEqual(len(self.raw), 170 * 4)
        self.assertEqual(len(self.refs), 15)
        calls = [symbol for offset in sorted(self.refs)
                 for kind, symbol in self.refs[offset] if kind == 'R_MIPS_26']
        self.assertEqual(calls, ['func_150A8050', 'func_150A7960', 'func_15182F58'])

    def test_unguarded_strength(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            self.assertFalse(any('func_15182FDC' in row for row in csv.reader(ledger)))
        words = struct.unpack('>170I', self.raw)
        self.assertEqual(words[159:163], (0x00031080, 0x24010007, 0x0041001A, 0x00001012))
