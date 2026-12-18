"""Check attachment emission, both callers and helper order."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class AttachmentEmitter1518F8E0Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_1BA1D0.c.o'
        cls.raw, cls.refs = payload(obj, 'func_1518F8E0')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_direct_slot(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x1BCD90)
            self.assertEqual(self.linked(0x1518F8E0, 804), rom.read(804))
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            self.assertFalse(any(len(row) > 1 and row[1] == 'func_1518F8E0'
                                 for row in csv.reader(ledger)))

    def test_emitter_callers(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            for start, end, pc, delay in [(0x1518F7C4, 0x1518F89C, 0x1518F808, 0xAFA2001C),
                                          (0x1518F89C, 0x1518F8E0, 0x1518F8C8, 0xE44A0000)]:
                rom.seek(start - 0x15000000 + 0x2D4B0)
                self.assertEqual(self.linked(start, end - start), rom.read(end - start))
                self.assertEqual(self.linked(pc, 8), struct.pack('>2I', 0x0D463E38, delay))

    def test_random_and_effect_calls(self):
        self.assertEqual(len(self.refs), 15)
        calls = [sym for at in sorted(self.refs)
                 for kind, sym in self.refs[at] if kind == 'R_MIPS_26']
        self.assertEqual(calls, ['func_150ADA20', 'func_150ADA68', 'func_150ADA68',
                                 'func_15143134', 'func_150ADA20', 'func_150ADA20',
                                 'func_1514B8E4', 'func_150ADA20', 'func_151D2BA4'])
