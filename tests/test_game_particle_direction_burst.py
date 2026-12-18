"""Check particle direction burst, retail owner and helper references."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class ParticleDirectionBurstTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_E1280.c.o'
        cls.raw, cls.refs = payload(obj, 'func_150B5088')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_retail_owner_argument_and_installed_burst(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0xE1890)
            self.assertEqual(struct.unpack('>II', rom.read(8)), (0x0D42D422, 0x02002025))
            rom.seek(0xE2538)
            self.assertEqual(self.linked(0x150B5088, 193 * 4), rom.read(193 * 4))

    def test_burst_helper_order(self):
        self.assertEqual(len(self.raw), 193 * 4)
        self.assertEqual(len(self.refs), 14)
        calls = [symbol for offset in sorted(self.refs)
                 for kind, symbol in self.refs[offset] if kind == 'R_MIPS_26']
        self.assertEqual(calls, (
            ['func_150ADA68'] + ['func_150ADA20'] * 2 + ['func_151423D8'] * 4
            + ['func_150ADA20'] * 2 + ['func_150ADA68'] * 2 + ['func_15147DA0']
        ))

    def test_unguarded_burst_and_preset(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            self.assertFalse(any('func_150B5088' in row for row in csv.reader(ledger)))
        self.assertEqual(self.linked(0x8009FBF0, 36),
                         struct.pack('>7f4h', 5, 2, 3, 20, 20, 1.7, 0.605, 70, 0, 4, 3))
        words = struct.unpack('>193I', self.raw)
        self.assertEqual((words[0], words[-1]), (0x27BDFEE0, 0x27BD0120))
