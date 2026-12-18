"""Verify segment projection dispatch, helper calls and integer script arguments."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class SegmentProjectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        cls.raw, cls.refs = payload(cls.root / 'build/src/game_123FB0.c.o', 'func_150F6B00')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_dispatch_slot_and_reference_segment(self):
        self.assertEqual(self.linked(0x80089670 + 23 * 4, 4), struct.pack('>I', 0x150F6B00))
        with (self.root / 'conker.us.bin').open('rb') as rom:
            for address, offset, size in ((0x15130230, 0x15D6E0, 80),
                                          (0x800A1B80, 0x246640, 36),
                                          (0x150F6B00, 0x123FB0, 688)):
                rom.seek(offset)
                self.assertEqual(self.linked(address, size), rom.read(size))

    def test_projection_and_script_call_order(self):
        calls = [(offset, symbol) for offset, refs in sorted(self.refs.items())
                 for kind, symbol in refs if kind == 'R_MIPS_26']
        self.assertEqual(calls, [
            (0x01C, 'func_1509BE40'), (0x05C, 'func_15048F90'),
            (0x074, 'func_15048F90'), (0x07C, 'func_150AD930'),
            (0x098, 'func_1504917C'), (0x0A4, 'func_150AD900'),
            (0x130, 'func_1509BE40'), (0x190, 'func_1509BE40'),
            (0x224, 'func_1509BFB0'), (0x230, 'func_15048FC8'),
            (0x264, 'func_15049688'),
        ])
        self.assertEqual(len(self.refs), 25)
        for offset in (0x1EC, 0x20C, 0x218):
            word, = struct.unpack_from('>I', self.raw, offset)
            self.assertEqual(word & 0xFFFF003F, 0x4600000D)  # trunc.w.s

    def test_unpatched_callback_and_alignment(self):
        self.assertEqual(len(self.raw), 171 * 4)
        self.assertEqual(self.linked(0x150F6DAC, 4), bytes(4))
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            self.assertFalse(any(row['function'] == 'func_150F6B00'
                                 for row in csv.DictReader(ledger)))
