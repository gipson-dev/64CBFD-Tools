"""Check height mesh stepping, both callers and helper references."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class HeightMeshStepTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_1AFC80.c.o'
        cls.raw, cls.refs = payload(obj, 'func_151827D0')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_both_callers_and_mesh_step(self):
        for site, delay in ((0x150D0740, 0x00008025), (0x150F531C, 0)):
            self.assertEqual(self.linked(site, 8), struct.pack('>II', 0x0D4609F4, delay))
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x1AFC80)
            self.assertEqual(self.linked(0x151827D0, 291 * 4), rom.read(291 * 4))

    def test_force_random_and_sound_calls(self):
        self.assertEqual(len(self.raw), 291 * 4)
        self.assertEqual(len(self.refs), 29)
        calls = [symbol for offset in sorted(self.refs)
                 for kind, symbol in self.refs[offset] if kind == 'R_MIPS_26']
        self.assertEqual(calls, ['func_15182FDC', 'func_150ADA20', 'func_150ADA20',
                                 'func_10010F88', 'func_10010F88'])

    def test_unguarded_force_buffer(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            self.assertFalse(any('func_151827D0' in row for row in csv.reader(ledger)))
        words = struct.unpack('>291I', self.raw)
        self.assertEqual((words[0], words[-1]), (0x27BDFEA0, 0x27BD0160))
        for index in (44, 75, 264):
            self.assertEqual(words[index], 0x27B200A4)
