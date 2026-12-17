"""Verify the horizontal camera response and timer scheduling."""
from pathlib import Path
import csv
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob


class CameraEdgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        with (cls.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x158BE0)
            cls.words = struct.unpack('>248I', rom.read(992))

    def test_camera_edge_words(self):
        start = elf_slot_offset(self.image, 0x1512B730, 992)
        self.assertEqual(struct.unpack_from('>248I', self.image, start), self.words)
        obj = self.root / 'build/src/game/generated_157840.c.o'
        data, refs = payload(obj, 'func_1512B730')
        symbols = {n: row[1] for _, n, row, _ in symbol_rows(self.image) if n}
        self.assertEqual(len(refs), 14)
        self.assertEqual(tuple(bound_blob(data, refs, symbols)), self.words)

    def test_camera_edge_caller(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x158440)
            self.assertEqual(struct.unpack('>7I', rom.read(28)), (
                0x02002025, 0xAD6E0004, 0x8C410008, 0x260503EC,
                0xAD610008, 0x0D44ADCC, 0xAFA20044))
        start = elf_slot_offset(self.image, 0x800A367C, 12)
        self.assertEqual(self.image[start:start + 12], struct.pack('>3f', .005, .1, 275))

    def test_camera_edge_schedule(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_1512B730']
        self.assertEqual(len(rows), 41)
        patches = {int(r['offset'], 0) // 4: r for r in rows}
        self.assertEqual(len(patches), 41)
        for i, row in patches.items():
            old = int(row['expected'], 0)
            new = int(row['replacement'], 0)
            self.assertEqual(self.words[i + (i >= 185)], new)
            self.assertEqual(row['expected_relocations'], '-')
            self.assertEqual(row['replacement_relocations'], '-')
            self.assertEqual(row['omit'], 'false')
            if i != 184:
                self.assertFalse(row['insert_after'])
            if i == 65:
                self.assertEqual((old, new), (0x15410077, 0x15410078))
            elif i == 183:
                self.assertEqual((old, new), (0x10000013, 0xE486026C))
            elif i == 184:
                self.assertEqual((old, new), (0xE486026C, 0x10000014))
                self.assertEqual(int(row['insert_after'], 0), self.words[204])
            else:
                fields = [k for k in (11, 16, 21) if old >> k & 31 != new >> k & 31]
                self.assertEqual(len(fields), 1)
                shift = fields[0]
                self.assertEqual((old ^ new) & ~(31 << shift), 0)
                self.assertIn((old >> shift & 31, new >> shift & 31), ((7, 8), (8, 7), (8, 9)))
        # The active path reads the timer in the branch delay slot and
        # skips the inactive path's load. Both paths resume at word 205.
        self.assertEqual(self.words[185], 0x848203F0)
        self.assertEqual(self.words[185], self.words[204])
        self.assertEqual(185 + (self.words[184] & 0xFFFF), 205)
