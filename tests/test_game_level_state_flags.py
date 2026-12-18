"""Verify slot 12, its state helpers and the register-only level ID changes."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class LevelStateFlagTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_10E240.c.o'
        cls.raw, cls.refs = payload(obj, 'func_150E0D90')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_dispatch_slot_and_all_three_owner_functions(self):
        self.assertEqual(self.linked(0x80089670 + 12 * 4, 4), struct.pack('>I', 0x150E0D90))
        with (self.root / 'conker.us.bin').open('rb') as rom:
            for start, end in ((0x15130230, 0x15130280), (0x150E0D90, 0x150E1570)):
                rom.seek(start - 0x15000000 + 0x2D4B0)
                self.assertEqual(self.linked(start, end - start), rom.read(end - start))

    def test_helper_sequence(self):
        self.assertEqual(len(self.raw), 180 * 4)
        self.assertEqual(len(self.refs), 23)
        calls = [symbol for _, refs in sorted(self.refs.items())
                 for kind, symbol in refs if kind == 'R_MIPS_26']
        self.assertEqual(calls, ['func_1509BFB0', 'func_15123934', 'func_15124B18',
                                 'func_151239CC', 'func_1509BFB0'] + ['func_1509BE40'] * 4)

    def test_guards_only_move_level_id_from_v0_to_v1(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_150E0D90']
        high = {56, 77, 85, 95, 131, 136}
        low = {58, 78, 86, 97, 133, 141}
        branches = {81: 0x14410005, 88: 0x5441000A, 99: 0x1441002A, 143: 0x1441001F}
        self.assertEqual([int(r['offset'], 0) for r in rows],
                         [4 * i for i in sorted(high | low | set(branches))])
        for row in rows:
            index = int(row['offset'], 0) // 4
            self.assertEqual(row['filename'], 'generated_10E240')
            self.assertEqual((row['omit'], row['insert_after'], row['insert_after_relocations']),
                             ('false', '', ''))
            if index in branches:
                before, mask, refs = branches[index], 0x200000, []
            elif index in high:
                before, mask, refs = 0x3C020000, 0x10000, [('R_MIPS_HI16', 'D_800BE9F0')]
            else:
                before, mask, refs = 0x8C420000, 0x210000, [('R_MIPS_LO16', 'D_800BE9F0')]
            spec = ':'.join(refs[0]) if refs else '-'
            self.assertEqual(self.refs.get(4 * index, []), refs)
            self.assertEqual((row['expected_relocations'], row['replacement_relocations']), (spec, spec))
            self.assertEqual(int(row['expected'], 0), before)
            self.assertEqual(int(row['replacement'], 0), before ^ mask)
            self.assertEqual(struct.unpack_from('>I', self.raw, index * 4)[0], before ^ mask)
