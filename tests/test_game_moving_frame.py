"""Check moving frame rotations and point transformation."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class MovingFrameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_13D350.c.o'
        cls.raw, cls.refs = payload(obj, 'func_15114348')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_direct_slot(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x1417F8)
            self.assertEqual(self.linked(0x15114348, 1012), rom.read(1012))
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            self.assertFalse(any('func_15114348' in row for row in csv.reader(ledger)))

    def test_position_argument_addresses(self):
        self.assertEqual(struct.unpack('>2I', self.linked(0x15114774, 8)),
                         (0x0D4450D2, 0x2607001C))
        self.assertEqual(struct.unpack('>I', self.linked(0x15114764, 4))[0], 0x26050014)
        self.assertEqual(struct.unpack('>I', self.linked(0x15114770, 4))[0], 0x26060018)

    def test_axis_and_matrix_calls(self):
        self.assertEqual(len(self.refs), 29)
        calls = [symbol for offset in sorted(self.refs)
                 for kind, symbol in self.refs[offset] if kind == 'R_MIPS_26']
        rotate, transform, multiply = 'guRotateF', 'func_150A7960', 'func_150A7A48'
        self.assertEqual(calls, [rotate, transform, transform] * 3
                         + [rotate, rotate, multiply, rotate, multiply, transform])
