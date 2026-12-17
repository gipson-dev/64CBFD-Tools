"""Check mesh projection, its caller and the buffer selection table."""
from pathlib import Path
import csv
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob


class MeshProjectionTests(unittest.TestCase):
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

    def test_mesh_words(self):
        expected = self.retail(0x1E7534, 996)
        self.assertEqual(self.linked(0x151BA084, 996), expected)
        obj = self.root / 'build/src/game/generated_1E73B0.c.o'
        data, refs = payload(obj, 'func_151BA084')
        self.assertEqual(len(refs), 25)
        self.assertEqual(tuple(bound_blob(data, refs, self.symbols)), struct.unpack('>249I', expected))
        self.assertEqual(refs[4 * 144], [('R_MIPS_LO16', 'D_800AA7B8')])
        self.assertNotIn(4 * 145, refs)

    def test_mesh_dispatch(self):
        self.assertEqual(self.symbols['D_80089C28'] + 3 * 4, 0x80089C34)
        table = self.retail(0x22E6E8, 28)
        self.assertEqual(table, self.linked(0x80089C28, 28))
        self.assertEqual(struct.unpack_from('>I', table, 12)[0], 0x151BA084)
        self.assertEqual(self.retail(0x168CEC, 300), self.linked(0x1513B83C, 300))
        self.assertEqual(self.linked(0x1513B8BC, 4), bytes.fromhex('0320F809'))
        self.assertEqual(self.retail(0x24F278, 4), self.linked(0x800AA7B8, 4))

    def test_mesh_schedule(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_151BA084']
        for row in rows:
            self.assertFalse(row['insert_after'])
            self.assertEqual(row['omit'], 'false')
            offset = int(row['offset'], 0)
            self.assertEqual(offset % 4, 0)
            self.assertIn(offset, range(996))
            before, after = (int(row[k], 0) for k in ('expected', 'replacement'))
            self.assertNotIn(before >> 26, (2, 3))
            if before >> 26 in (4, 5, 20, 21):
                self.assertEqual(before & 0xFC00FFFF, after & 0xFC00FFFF)
