"""Check callback attachment selectors, particle descriptor calls and the null-model path."""
from collections import Counter
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class AttachmentRingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_EE710.c.o'
        cls.raw, cls.refs = payload(obj, 'func_150C1260')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_both_script_callers_and_ring(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            for start, end in ((0x1506F0C4, 0x1506F11C), (0x150C1260, 0x150C1660)):
                rom.seek(start - 0x15000000 + 0x2D4B0)
                self.assertEqual(self.linked(start, end - start), rom.read(end - start))
        self.assertEqual(self.linked(0x150C1658, 8), bytes(8))

    def test_ring_constants_and_calls(self):
        self.assertEqual(self.linked(0x800A01D0, 20), struct.pack('>5f', 0.4, -0.9, 0.1, 0.9, 2.23))
        self.assertEqual(len(self.raw), 254 * 4)
        self.assertEqual(len(self.refs), 26)
        calls = Counter(symbol for refs in self.refs.values()
                        for kind, symbol in refs if kind == 'R_MIPS_26')
        self.assertEqual(calls, {
            'func_150ADA20': 3, 'func_150ADA68': 7, 'func_15142314': 1,
            'func_151423D8': 2, 'func_1514C2F0': 1, 'func_15165F80': 1, 'func_15132A4C': 1,
        })
        for index, (hi, lo) in enumerate(((93, 94), (95, 97), (135, 136), (137, 138), (191, 192))):
            self.assertEqual(self.refs[4 * hi], [('R_MIPS_HI16', 'D_800A01D0')])
            self.assertEqual(self.refs[4 * lo], [('R_MIPS_LO16', 'D_800A01D0')])
            self.assertEqual(struct.unpack_from('>H', self.raw, 4 * lo + 2)[0], 4 * index)

    def test_model_exit_and_coordinate_registers(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_150C1260']
        self.assertEqual([int(r['offset'], 0) // 4 for r in rows], [24, 26, 27, 167, 169, 175, 176])
        words = struct.unpack('>254I', self.raw)
        self.assertEqual(words[241], 0x8FBF0074)
        for row in rows:
            offset = int(row['offset'], 0)
            index = offset // 4
            before, after = int(row['expected'], 0), int(row['replacement'], 0)
            self.assertEqual(words[index], after)
            self.assertNotIn(offset, self.refs)
            self.assertEqual(row['filename'], 'generated_EE710')
            self.assertEqual((row['omit'], row['insert_after'], row['insert_after_relocations']),
                             ('false', '', ''))
            self.assertEqual((row['expected_relocations'], row['replacement_relocations']), ('-', '-'))
            if index == 24:
                self.assertEqual((before, after), (0x8E4401D4, 0x8E4301D4))
            elif index == 26:
                self.assertEqual((before, after), (0x508000D7, 0x106000D6))
            elif index == 27:
                self.assertEqual((before, after), (words[241], 0x00602025))
            else:
                self.assertEqual(before ^ after, 2 << (16 if index in (167, 176) else 6))
