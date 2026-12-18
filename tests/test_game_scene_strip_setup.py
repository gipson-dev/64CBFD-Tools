"""Check scene strip setup, selector and spawn helpers."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class SceneStripSetupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_3CE80.c.o'
        cls.raw, cls.refs = payload(obj, 'func_1500FA64')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_selector_eleven_and_full_slot(self):
        self.assertEqual(self.linked(0x80082D90 + 11 * 4, 4), struct.pack('>I', 0x1500FA64))
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x3B9EC)
            self.assertEqual(self.linked(0x1500E53C, 40), rom.read(40))
            rom.seek(0x3CF14)
            self.assertEqual(self.linked(0x1500FA64, 243 * 4), rom.read(243 * 4))

    def test_strip_and_spawn_calls(self):
        self.assertEqual(len(self.raw), 242 * 4)
        self.assertEqual(len(self.refs), 43)
        calls = [symbol for offset in sorted(self.refs)
                 for kind, symbol in self.refs[offset] if kind == 'R_MIPS_26']
        self.assertEqual(calls, ['func_151ACBD4'] * 4 + ['func_1500F9D0'] * 5)

    def test_endpoints_and_guard_ledger(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            self.assertFalse(any('func_1500FA64' in row for row in csv.reader(ledger)))
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x23ADE0)
            self.assertEqual(self.linked(0x80096320, 120), rom.read(120))
