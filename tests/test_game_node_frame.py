"""Check the frame lookup callback and the original indirect dispatch."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob


class NodeFrameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        cls.raw, cls.refs = payload(cls.root / 'build/src/game/generated_1228D0.c.o', 'func_150F56B0')

    def test_callback_and_tables(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            for address, size in ((0x150F56B0, 932), (0x800841D0, 4),
                                  (0x80090274, 36), (0x800A1B3C, 20)):
                base = 0x15000000 - 0x2D4B0 if address < 0x80000000 else 0x800841D0 - 0x228C90
                rom.seek(address - base)
                start = elf_slot_offset(self.image, address, size)
                self.assertEqual(self.image[start:start + size], rom.read(size))

    def test_no_word_guards(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            self.assertFalse(any(row['function'] == 'func_150F56B0' for row in csv.DictReader(ledger)))
        symbols = {n: row[1] for _, n, row, _ in symbol_rows(self.image) if n}
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x122B60)
            expected = struct.unpack('>233I', rom.read(932))
        self.assertEqual(tuple(bound_blob(self.raw, self.refs, symbols)), expected)

    def test_scale_and_index_bindings(self):
        expected = {}
        for hi, lo, symbol in ((236, 260, 'D_800A1B3C'), (332, 356, 'D_800A1B40'),
                               (428, 452, 'D_800A1B44'), (636, 660, 'D_800A1B48'),
                               (732, 756, 'D_800A1B4C'), (904, 912, 'D_80090274')):
            expected[hi] = [('R_MIPS_HI16', symbol)]
            expected[lo] = [('R_MIPS_LO16', symbol)]
        self.assertEqual(self.refs, expected)

    def test_retail_dispatch_slot_four(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x228C80 + 4 * 4)
            self.assertEqual(rom.read(4), bytes.fromhex('150F56B0'))
            rom.seek(0x5DA28)
            self.assertEqual(struct.unpack('>10I', rom.read(40)),
                             (0x92220007, 0x3C198008, 0x10400008, 0x00027080,
                              0x032EC821, 0x8F3941C0, 0x02202025, 0x02602825, 0x0320F809, 0))
