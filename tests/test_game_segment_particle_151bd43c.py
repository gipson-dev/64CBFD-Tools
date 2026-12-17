"""Check the segment emitter independently of its unfinished dispatcher."""
from pathlib import Path
import csv
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob


class SegmentEmitterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        cls.symbols = {n: row[1] for _, n, row, _ in symbol_rows(cls.image) if n}

    def retail(self, start, size):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(start)
            data = rom.read(size)
        self.assertEqual(len(data), size)
        return data

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_segment_words(self):
        expected = self.retail(0x1EA8EC, 788)
        self.assertEqual(self.linked(0x151BD43C, 788), expected)
        obj = self.root / 'build/src/game/generated_1E73B0.c.o'
        data, refs = payload(obj, 'func_151BD43C')
        self.assertEqual(len(refs), 15)
        self.assertEqual(tuple(bound_blob(data, refs, self.symbols)), struct.unpack('>197I', expected))
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            self.assertFalse(any(row['function'] == 'func_151BD43C' for row in csv.DictReader(ledger)))

    def test_segment_table(self):
        self.assertEqual(self.symbols['D_80089B38'] + 4 * 4, 0x80089B48)
        table = self.retail(0x22E5F8, 36)
        self.assertEqual(table, self.linked(0x80089B38, 36))
        self.assertEqual(struct.unpack_from('>I', table, 16)[0], 0x151BD43C)
        # Only the retail dispatcher establishes the six argument positions.
        window = self.retail(0x1625F8, 64)
        self.assertEqual(struct.unpack_from('>4I', window, 36),
                         (0xE7B40010, 0xAFB00014, 0xE7A20084, 0x0320F809))

    def test_segment_constants(self):
        self.assertEqual(self.retail(0x24F314, 12), self.linked(0x800AA854, 12))
