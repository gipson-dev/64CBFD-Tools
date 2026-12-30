"""Check callback slot 7, script selection, and temporary register use."""
from collections import Counter
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class ScriptTargetSelectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_E3C90.c.o'
        cls.raw, cls.refs = payload(obj, 'func_150B67E0')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_slot_seven_and_target_defaults(self):
        self.assertEqual(self.linked(0x80089670 + 7 * 4, 4), struct.pack('>I', 0x150B67E0))
        self.assertEqual(self.linked(0x80088710, 4), struct.pack('>I', 999))
        self.assertEqual(self.linked(0x8009FCF0, 8), struct.pack('>ff', 650, 650))
        with (self.root / 'conker.us.bin').open('rb') as rom:
            for start, end in ((0x15130230, 0x15130280), (0x150B67E0, 0x150B6BC0)):
                rom.seek(start - 0x15000000 + 0x2D4B0)
                self.assertEqual(self.linked(start, end - start), rom.read(end - start))

    def test_script_and_state_helpers(self):
        self.assertEqual(len(self.raw), 246 * 4)
        self.assertEqual(self.linked(0x150B6BB8, 8), bytes(8))
        self.assertEqual(len(self.refs), 40)
        calls = Counter(symbol for refs in self.refs.values()
                        for kind, symbol in refs if kind == 'R_MIPS_26')
        self.assertEqual(calls, {
            'func_1509BE40': 11, 'func_1509BFB0': 7, 'func_15123934': 2,
            'func_151239CC': 2, 'func_15124B18': 2, 'func_151254F4': 2,
        })

    def test_target_registers_and_three_probe_exit(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_150B67E0']
        fields = {16: (94, 101), 21: (98,), (21, 16): (95, 100)}
        # IDO tests i < 3, retail branches while i != 3 after incrementing from zero.
        loop = [(0x1FC, 0x2A190003, 0x24010003), (0x200, 0x5720FFED, 0x5601FFED)]
        self.assertEqual([(int(r['offset'], 0), int(r['expected'], 0), int(r['replacement'], 0))
                          for r in rows[-2:]], loop)
        shifts = {i: key if isinstance(key, tuple) else (key,)
                  for key, indices in fields.items() for i in indices}
        self.assertEqual([int(r['offset'], 0) for r in rows[:-2]], [4 * i for i in sorted(shifts)])
        for row in rows:
            offset = int(row['offset'], 0)
            index = offset // 4
            before, after = int(row['expected'], 0), int(row['replacement'], 0)
            self.assertEqual(row['filename'], 'generated_E3C90')
            self.assertEqual((row['omit'], row['insert_after'], row['insert_after_relocations']),
                             ('false', '', ''))
            self.assertEqual(struct.unpack_from('>I', self.raw, offset)[0], after)
            if index in (127, 128):
                self.assertNotIn(offset, self.refs)
                self.assertEqual((row["expected_relocations"], row["replacement_relocations"]), ("-", "-"))
                continue
            self.assertEqual((before ^ after) & ~sum(31 << s for s in shifts[index]), 0)
            for shift in shifts[index]:
                self.assertNotEqual(before >> shift & 31, after >> shift & 31)
            refs = self.refs.get(offset, [])
            spec = ':'.join(refs[0]) if refs else '-'
            self.assertEqual((row['expected_relocations'], row['replacement_relocations']), (spec, spec))
            if index in (94, 95):
                self.assertEqual(refs, [('R_MIPS_HI16' if index == 94 else 'R_MIPS_LO16', 'D_80088710')])
            else:
                self.assertFalse(refs)
