"""Verify the vertex palette routine, data bindings and retail call conventions."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob


class VertexPaletteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        cls.raw, cls.refs = payload(cls.root / 'build/src/game/generated_487D0.c.o', 'func_1501B660')

    def test_linked_slot_and_palette_tables(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            for address, offset, size in ((0x1501B660, 0x48B10, 1216),
                                          (0x80084040, 0x228B00, 20),
                                          (0x80096920, 0x23B3E0, 5)):
                rom.seek(offset)
                start = elf_slot_offset(self.image, address, size)
                self.assertEqual(self.image[start:start + size], rom.read(size))

    def test_no_patch_or_instruction_padding(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            self.assertFalse(any(row['function'] == 'func_1501B660' for row in csv.DictReader(ledger)))
        symbols = {n: row[1] for _, n, row, _ in symbol_rows(self.image) if n}
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x48B10)
            self.assertEqual(tuple(bound_blob(self.raw, self.refs, symbols)), struct.unpack('>301I', rom.read(1204)))
            self.assertEqual(rom.read(12), bytes(12))

    def test_palette_bindings(self):
        expected = {}
        for hi, lo, symbol in ((60, 64, 'D_800BE9C0'), (100, 116, 'D_800C57A0'),
                               (136, 152, 'D_80084040'), (140, 148, 'D_80096920'),
                               (1112, 1124, 'D_800C57A0')):
            expected[hi] = [('R_MIPS_HI16', symbol)]
            expected[lo] = [('R_MIPS_LO16', symbol)]
        self.assertEqual(self.refs, expected)

    def test_retail_weight_arguments(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x8F400)
            self.assertEqual(struct.unpack('>4I', rom.read(16)),
                             (0x02602025, 0x27A50090, 0x0D406D98, 0x03C03025))
            rom.seek(0x8F638)
            self.assertEqual(struct.unpack('>6I', rom.read(24)),
                             (0x02602025, 0x27A50078, 0x46068482, 0x3025, 0x0D406D98, 0xE7B20078))
