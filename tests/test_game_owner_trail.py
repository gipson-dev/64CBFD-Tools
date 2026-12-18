"""Check the two-slot trail callback and its scheduling adjustments."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class OwnerTrailTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_1B8F40.c.o'
        cls.raw, cls.refs = payload(obj, 'func_1518C0B8')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_trail_creator_dispatch_and_callback(self):
        self.assertEqual(self.linked(0x8008A3E0 + 5 * 4, 4), bytes.fromhex('1518C0B8'))
        with (self.root / 'conker.us.bin').open('rb') as rom:
            for start, end in ((0x15147EC0, 0x15147EF0), (0x1518BD60, 0x1518C540)):
                rom.seek(start - 0x15000000 + 0x2D4B0)
                self.assertEqual(self.linked(start, end - start), rom.read(end - start))

    def test_delta_time_relocations(self):
        self.assertEqual(len(self.raw), 290 * 4)
        self.assertEqual(self.refs, {
            112: [('R_MIPS_HI16', 'D_800BE9A4')],
            116: [('R_MIPS_LO16', 'D_800BE9A4')],
            636: [('R_MIPS_HI16', 'D_800BE9A4')],
            648: [('R_MIPS_LO16', 'D_800BE9A4')],
        })

    def test_nop_preserves_branch_destinations_and_mode_values(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_1518C0B8']
        offsets = [int(r['offset'], 0) for r in rows]
        self.assertEqual(offsets, [84, 320, 360, 1056, 1060])
        self.assertEqual([r['insert_after'] for r in rows], ['', '', '0x00000000', '', ''])
        self.assertEqual(self.raw[364:368], bytes(4))
        for offset, row in zip(offsets, rows):
            self.assertEqual(row['filename'], 'generated_1B8F40')
            self.assertEqual((row['expected_relocations'], row['replacement_relocations']), ('-', '-'))
            self.assertEqual((row['omit'], row['insert_after_relocations']), ('false', ''))
            word, = struct.unpack_from('>I', self.raw, offset + (4 if offset > 360 else 0))
            self.assertEqual(word, int(row['replacement'], 0))
        before = [int(r['expected'], 0) for r in rows]
        self.assertEqual(before, [0x10000109, 0x4501000C, 0x46088302, 0x240F0002, 0x240D0003])
        self.assertEqual([int(r['replacement'], 0) for r in rows],
                         [before[0] + 1, before[1] + 1, before[2], before[4], before[3]])
