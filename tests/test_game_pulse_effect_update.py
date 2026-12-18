"""Check the pulse effect update and its callback table entry."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class PulseEffectUpdateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_1F4650.c.o'
        cls.raw, cls.refs = payload(obj, 'func_151C82D0')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_slot_without_guards(self):
        self.assertEqual(len(self.raw), 932)
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x1F5780)
            self.assertEqual(self.linked(0x151C82D0, 932), rom.read(932))
            rom.seek(0x24F710)
            self.assertEqual(self.linked(0x800AAC50, 8), rom.read(8))
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as f:
            self.assertFalse(any(r[1] == 'func_151C82D0' for r in csv.reader(f)))

    def test_pulse_callback_slot(self):
        pointer = self.linked(0x80089CB8 + 26 * 4, 4)
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x22E7E0)
            self.assertEqual(pointer, rom.read(4))
        self.assertEqual(pointer, struct.pack('>I', 0x151C82D0))
        self.assertEqual(self.linked(0x1513D058, 8), struct.pack('>II', 0x0320F809, 0))

    def test_pulse_helpers(self):
        self.assertEqual(len(self.refs), 18)
        calls = [symbol for off in sorted(self.refs)
                 for kind, symbol in self.refs[off] if kind == 'R_MIPS_26']
        self.assertEqual(calls, ['func_15144B68'] * 2 + ['func_150AD78C'] * 3 + ['func_15144B68'])
        self.assertEqual(self.linked(0x800AAC50, 8), struct.pack('>ff', 0.08000000566, 142.5))
