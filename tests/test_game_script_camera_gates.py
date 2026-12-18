"""Check callback slot 6, camera gates, and temporary register use."""
from collections import Counter
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class ScriptCameraGateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_F52B0.c.o'
        cls.raw, cls.refs = payload(obj, 'func_150C7E00')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_slot_six_and_camera_defaults(self):
        self.assertEqual(self.linked(0x80089670 + 6 * 4, 4), struct.pack('>I', 0x150C7E00))
        self.assertEqual(self.linked(0x800A04E0, 8), struct.pack('>ff', 287, 750))
        with (self.root / 'conker.us.bin').open('rb') as rom:
            for start, end in ((0x15130230, 0x15130280), (0x150C7E00, 0x150C8350)):
                rom.seek(start - 0x15000000 + 0x2D4B0)
                self.assertEqual(self.linked(start, end - start), rom.read(end - start))

    def test_script_and_state_helpers(self):
        self.assertEqual(len(self.raw), 337 * 4)
        self.assertEqual(self.linked(0x150C8344, 12), bytes(12))
        self.assertEqual(len(self.refs), 43)
        calls = Counter(symbol for refs in self.refs.values()
                        for kind, symbol in refs if kind == 'R_MIPS_26')
        self.assertEqual(calls, {
            'func_1509BE40': 12, 'func_1509BFB0': 3, 'func_15123934': 2,
            'func_151239CC': 4, 'func_15124B18': 1, 'func_151254F4': 5,
            'func_15083E90': 1, 'func_15123070': 1,
        })

    def test_guards_change_only_register_fields(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_150C7E00']
        shifts = {33: (16,), 34: (16,), 36: (21, 16), 60: (21, 16), 239: (16,), 241: (16,)}
        self.assertEqual([int(r['offset'], 0) for r in rows], [4 * i for i in sorted(shifts)])
        for row in rows:
            offset = int(row['offset'], 0)
            index = offset // 4
            before, after = int(row['expected'], 0), int(row['replacement'], 0)
            self.assertEqual(row['filename'], 'generated_F52B0')
            self.assertEqual((row['omit'], row['insert_after'], row['insert_after_relocations']),
                             ('false', '', ''))
            self.assertEqual(struct.unpack_from('>I', self.raw, offset)[0], after)
            self.assertEqual((before ^ after) & ~sum(31 << s for s in shifts[index]), 0)
            for shift in shifts[index]:
                self.assertEqual({before >> shift & 31, after >> shift & 31}, {2, 3})
            self.assertNotIn(offset, self.refs)
            self.assertEqual((row['expected_relocations'], row['replacement_relocations']), ('-', '-'))
