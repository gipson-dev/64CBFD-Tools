"""Check the attachment effect frame, caller and helper order."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class AttachmentEffectTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_1F2730.c.o'
        cls.fitted, cls.refs = payload(obj, 'func_151C5280')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_slot_and_caller(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x1F2730)
            self.assertEqual(self.linked(0x151C5280, 776), rom.read(776))
        self.assertEqual(struct.unpack('>2I', self.linked(0x150701DC, 8)),
                         (0x0D4714A0, 0x24060001))

    def test_frame_and_random_sample_slots(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_151C5280']
        words = struct.unpack('>194I', self.fitted)
        self.assertEqual(words[0], 0x27BDFF20)
        self.assertEqual(words[191], 0x27BD00E0)
        # Only the two ordered random samples move out of the discarded up vector.
        samples = {
            113: (0xE7A000B0, 0xE7A00088),
            115: (0xE7A000B4, 0xE7A0008C),
            138: (0xC7A800B0, 0xC7A80088),
            147: (0xC7B000B4, 0xC7B0008C),
        }
        self.assertEqual(len(rows), len(samples))
        self.assertEqual({int(r['offset'], 0) for r in rows}, {4*i for i in samples})
        for row in rows:
            offset = int(row['offset'], 0)
            self.assertNotIn(offset, self.refs)
            before, after = samples[offset // 4]
            self.assertEqual(int(row['expected'], 0), before)
            self.assertEqual(int(row['replacement'], 0), after)
            self.assertEqual(words[offset // 4], after)

    def test_attachment_and_random_calls(self):
        self.assertEqual(len(self.refs), 20)
        calls = [symbol for offset in sorted(self.refs)
                 for kind, symbol in self.refs[offset] if kind == 'R_MIPS_26']
        self.assertEqual(calls, ['func_15145740', 'func_1503195C', 'func_1514654C',
                                 'func_151C56A4', 'func_150ADA20', 'func_151C5588',
                                 'func_150ADA68', 'func_150ADA68', 'func_150ADA20',
                                 'func_151C229C'])
