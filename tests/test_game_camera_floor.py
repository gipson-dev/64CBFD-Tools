"""Verify the camera vertical target and terrain queries."""
from pathlib import Path
import csv
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob


class CameraFloorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        with (cls.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x157840)
            cls.words = struct.unpack('>538I', rom.read(2152))

    def test_floor_words(self):
        start = elf_slot_offset(self.image, 0x1512A390, 2152)
        self.assertEqual(struct.unpack_from('>538I', self.image, start), self.words)
        obj = self.root / 'build/src/game/generated_157840.c.o'
        data, refs = payload(obj, 'func_1512A390')
        symbols = {n: row[1] for _, n, row, _ in symbol_rows(self.image) if n}
        self.assertEqual(len(refs), 35)
        self.assertEqual(tuple(bound_blob(data, refs, symbols)), self.words)
        self.assertEqual(self.words[0], 0x27BDFF80)
        self.assertEqual(self.words[-3:], (0x27BD0080, 0x03E00008, 0))

    def test_floor_calls(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            for pc, delay in [(0x15097208, 0xE6280300), (0x15097258, 0xE62A0300),
                              (0x15122098, 0x02002025), (0x151223DC, 0x02002025),
                              (0x15122498, 0xE7A40064), (0x15122AC0, 0x02002025),
                              (0x15128018, 0xE4880800)]:
                rom.seek(pc - 0x15000000 + 0x2D4B0)
                self.assertEqual(rom.read(8), struct.pack('>II', 0x0D44A8E4, delay))
        calls = [(0x1512A390 + 4 * i, 0x10000000 | ((w & 0x3FFFFFF) << 2))
                 for i, w in enumerate(self.words) if w >> 26 == 3]
        self.assertEqual(calls, [
            (0x1512A3EC, 0x1507C3E0), (0x1512A474, 0x150A3FC4),
            (0x1512A4E4, 0x1510E8BC), (0x1512A528, 0x151236D0),
            (0x1512A58C, 0x15128774), (0x1512A63C, 0x1510E8BC),
            (0x1512A8A4, 0x1512523C), (0x1512A914, 0x15125490),
            (0x1512AA8C, 0x150495B0)])
        start = elf_slot_offset(self.image, 0x800A3650, 36)
        self.assertEqual(self.image[start:start + 36], struct.pack('>9f', *([-10000] * 5), 10000, -10000, -10000, .85))

    def test_floor_allocation(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_1512A390']
        # Only the tracked actor spill and three register lifetimes may change.
        masks = {7: 100 ^ 88, 24: 100 ^ 88}
        masks.update({i: 2 << 16 for i in (210, 213, 216, 225, 227, 367, 369)})
        masks.update({i: 2 << 11 for i in (221, 375)})
        masks.update({i: 12 << 16 for i in (501, 505, 515)})
        masks.update({517: 12 << 21, 519: 1 << 16, 521: (1 << 21) | (23 << 16), 522: 23 << 21})
        self.assertEqual(len(rows), len(masks))
        for row in rows:
            i, rem = divmod(int(row['offset'], 0), 4)
            self.assertEqual(rem, 0)
            self.assertEqual(row['omit'], 'false')
            self.assertEqual(row['expected_relocations'], '-')
            self.assertEqual(row['replacement_relocations'], '-')
            self.assertFalse(row['insert_after'])
            self.assertEqual(int(row['replacement'], 0), self.words[i])
            self.assertEqual(int(row['expected'], 0) ^ self.words[i], masks.pop(i))
        self.assertFalse(masks)
