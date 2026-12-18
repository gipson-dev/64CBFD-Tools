"""Check arc burst caller, random draws and emitter constants."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class ArcBurstTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_129EE0.c.o'
        cls.raw, cls.refs = payload(obj, 'func_150FCBC0')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_three_indices_and_full_slot(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x129EE0)
            self.assertEqual(self.linked(0x150FCA30, 400), rom.read(400))
            rom.seek(0x12A070)
            self.assertEqual(self.linked(0x150FCBC0, 215 * 4), rom.read(215 * 4))
        self.assertEqual(struct.unpack('>6I', self.linked(0x150FCA40, 24)),
                         (0x0D43F2F0, 0x2025, 0x0D43F2F0, 0x24040001, 0x0D43F2F0, 0x24040002))

    def test_random_draws_and_emitter_calls(self):
        self.assertEqual(len(self.raw), 215 * 4)
        self.assertEqual(len(self.refs), 24)
        calls = [symbol for offset in sorted(self.refs)
                 for kind, symbol in self.refs[offset] if kind == 'R_MIPS_26']
        self.assertEqual(calls, ['func_150ADA68', 'func_150ADA20', 'func_151541B8',
                                 'func_150ADA20', 'func_150ADA20', 'func_15143874',
                                 'func_150ADA68', 'func_1514FCE8'])

    def test_arcs_and_guard_ledger(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            self.assertFalse(any('func_150FCBC0' in row for row in csv.reader(ledger)))
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x2469A0)
            self.assertEqual(self.linked(0x800A1EE0, 12), rom.read(12))
            rom.seek(0x2469D4)
            self.assertEqual(self.linked(0x800A1F14, 24), rom.read(24))
