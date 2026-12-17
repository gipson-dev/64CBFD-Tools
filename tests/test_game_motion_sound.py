"""Check the actor motion sound callback, its registration and the keep-alive path."""
from pathlib import Path
import csv
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob


class MotionSoundTests(unittest.TestCase):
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

    def test_sound_words(self):
        expected = self.retail(0x1E8590, 1340)
        self.assertEqual(self.linked(0x151BB0E0, 1340), expected)
        obj = self.root / 'build/src/game/generated_1E73B0.c.o'
        data, refs = payload(obj, 'func_151BB0E0')
        self.assertEqual(len(refs), 14)
        self.assertEqual(tuple(bound_blob(data, refs, self.symbols)), struct.unpack('>335I', expected))
        for offset in (720, 980):
            self.assertEqual(refs[offset], [('R_MIPS_HI16', 'func_151BB0E0')])
            self.assertEqual(refs[offset + 4], [('R_MIPS_LO16', 'func_151BB0E0')])

    def test_sound_dispatch(self):
        self.assertEqual(self.linked(0x151BB044, 156), self.retail(0x1E84F4, 156))
        self.assertEqual(self.linked(0x10011624, 1428), self.retail(0x11624, 1428))
        # A live sound skips handle cleanup and returns zero to the dispatcher.
        words = struct.unpack('>335I', self.linked(0x151BB0E0, 1340))
        self.assertEqual(words[309:311], (0x11800011, 0))
        self.assertEqual(words[327:330], (0x10000002, 0x00001025, 0x24020001))

    def test_sound_schedule(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_151BB0E0']
        raw = {int(r['offset'], 0): int(r['expected'], 0) for r in rows}
        self.assertEqual(len(rows), 32)
        self.assertEqual(len(raw), len(rows))
        # The two independent stack spills and reloads also exchange order.
        swaps = {452: 456, 456: 452, 472: 476, 476: 472}
        for row in rows:
            offset = int(row['offset'], 0)
            self.assertIn(offset, range(68 * 4, 299 * 4, 4))
            self.assertEqual(row['omit'], 'false')
            self.assertFalse(row['insert_after'])
            self.assertEqual(row['expected_relocations'], '-')
            self.assertEqual(row['replacement_relocations'], '-')
            word = raw[swaps.get(offset, offset)]
            self.assertIn(word >> 26, (0, 4, 5, 9, 12, 13, 35, 43))
            for shift in ((21, 16, 11) if word >> 26 == 0 else (21, 16)):
                if (word >> shift) & 31 in (3, 8):
                    word ^= (3 ^ 8) << shift
            self.assertEqual(word, int(row['replacement'], 0))
            self.assertEqual(struct.pack('>I', word), self.linked(0x151BB0E0 + offset, 4))
