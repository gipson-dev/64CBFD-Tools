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
        cls.raw, cls.refs = payload(obj, 'func_151C5280')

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
        self.assertEqual(len(rows), 44)
        self.assertEqual(len({r['offset'] for r in rows}), 44)
        samples = {113: (176, 136), 115: (172, 140), 138: (176, 136), 147: (172, 140)}
        for row in rows:
            offset = int(row['offset'], 0)
            before = int(row['expected'], 0)
            after = int(row['replacement'], 0)
            self.assertNotIn(offset, self.refs)
            self.assertEqual(struct.unpack_from('>I', self.raw, offset)[0], after)
            self.assertEqual((before >> 21) & 31, 29)
            self.assertEqual(before >> 16, after >> 16)
            if offset == 0:
                self.assertEqual((before, after), (0x27BDFF18, 0x27BDFF20))
            elif offset // 4 in samples:
                self.assertEqual((before & 65535, after & 65535), samples[offset // 4])
            else:
                self.assertGreaterEqual(before & 65535, 184)
                self.assertEqual(after, before - 8)

    def test_attachment_and_random_calls(self):
        self.assertEqual(len(self.refs), 20)
        calls = [symbol for offset in sorted(self.refs)
                 for kind, symbol in self.refs[offset] if kind == 'R_MIPS_26']
        self.assertEqual(calls, ['func_15145740', 'func_1503195C', 'func_1514654C',
                                 'func_151C56A4', 'func_150ADA20', 'func_151C5588',
                                 'func_150ADA68', 'func_150ADA68', 'func_150ADA20',
                                 'func_151C229C'])
