"""Verify damped effect allocation, caller ABI and random draws."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class DampedEffectConstructorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_1B1600.c.o'
        cls.raw, cls.refs = payload(obj, 'func_151875E0')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_direct_slot(self):
        self.assertEqual(len(self.raw), 920)
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x1B4A90)
            self.assertEqual(self.linked(0x151875E0, 920), rom.read(920))
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as f:
            self.assertFalse(any(row[1] == 'func_151875E0' for row in csv.reader(f)))

    def test_allocation_and_random_calls(self):
        self.assertEqual(len(self.refs), 12)
        calls = [symbol for off in sorted(self.refs)
                 for kind, symbol in self.refs[off] if kind == 'R_MIPS_26']
        self.assertEqual(calls, ['func_15167A68', 'allocate_memory', 'func_1516972C']
                         + ['func_150ADA20'] * 9)
        words = struct.unpack('>230I', self.raw)
        self.assertEqual(words[22], 0x240600B0)
        self.assertEqual(words[27], 0x24040780)
        self.assertIn(0x241E0438, words)

    def test_void_callers(self):
        for site in (0x1506DEFC, 0x1506DF5C, 0x1506E1E4, 0x150D8A98):
            self.assertEqual(self.linked(site, 4), struct.pack('>I', 0x0D461D78))
        for source in ('game_981E0.c', 'game/generated_105760.c'):
            text = (self.root / 'src' / source).read_text()
            self.assertIn('void func_151875E0(f32, f32, f32, s32, s32, s32, f32, f32);', text)
