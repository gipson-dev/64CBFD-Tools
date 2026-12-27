"""Check the trail callback, sample interval and allocation path."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class TrailSamplesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_124920.c.o'
        cls.raw, cls.refs = payload(obj, 'func_150F81BC')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_trail_slot(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x12566C)
            self.assertEqual(self.linked(0x150F81BC, 996), rom.read(996))
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            rows = [r for r in csv.reader(ledger) if 'func_150F81BC' in r]
        self.assertEqual(len(rows), 16)
        self.assertEqual(sum(r[5].endswith(':.rodata') for r in rows), 12)
        self.assertEqual([int(r[2], 16) for r in rows], [
            0, 0xF4, 0xFC, 0x144, 0x148, 0x14C, 0x150, 0x154,
            0x15C, 0x160, 0x1E4, 0x1E8, 0x1FC, 0x230, 0x384, 0x3E0,
        ])

    def test_lifetime_callback(self):
        self.assertEqual(self.linked(0x800898B0 + 20 * 4, 4), struct.pack('>I', 0x150F81BC))
        self.assertEqual(self.linked(0x15132264, 8), struct.pack('>2I', 0x0320F809, 0))
        self.assertEqual(self.linked(0x800A1BE0, 4), struct.pack('>f', 1 / 20))

    def test_step_and_child_copy(self):
        self.assertEqual(len(self.refs), 22)
        calls = [(at, sym) for at in sorted(self.refs)
                 for kind, sym in self.refs[at] if kind == 'R_MIPS_26']
        self.assertEqual(calls, [(200, 'func_15145128'), (320, 'func_15146078'),
                                 (820, 'func_1513D2F0'), (840, 'memcpy')])
        self.assertEqual(self.linked(0x150F81BC + 844, 4), struct.pack('>I', 0x2406002C))
