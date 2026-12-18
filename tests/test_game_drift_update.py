"""Check drift update registration, constants and random draws."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class DriftUpdateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_12DAB0.c.o'
        cls.raw, cls.refs = payload(obj, 'func_151022AC')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_direct_slot(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x12F75C)
            self.assertEqual(self.linked(0x151022AC, 840), rom.read(840))
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            self.assertFalse(any('func_151022AC' in row for row in csv.reader(ledger)))

    def test_callback_and_scale_constants(self):
        self.assertEqual(self.linked(0x80089DDC, 4), struct.pack('>I', 0x151022AC))
        self.assertEqual(self.linked(0x800A228C, 12), struct.pack('>fff', 32767, 0.2, 0.4))

    def test_phase_and_random_sequence(self):
        self.assertEqual(len(self.raw), 840)
        self.assertEqual(len(self.refs), 22)
        calls = [symbol for offset in sorted(self.refs)
                 for kind, symbol in self.refs[offset] if kind == 'R_MIPS_26']
        self.assertEqual(calls, ['func_15144B68'] + ['func_150ADA68'] * 5
                         + ['func_150ADA20', 'func_150ADA68'])
