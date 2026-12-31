"""Verify the stage timer, both callback tables and the two guarded words."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class StageTransitionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        cls.raw, cls.refs = payload(cls.root / 'build/src/game_18D770.c.o', 'func_15162B28')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_dispatcher_factory_handler_and_callbacks(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            for start, end in ((0x151603FC, 0x151604A0), (0x1516295C, 0x15162FAC)):
                rom.seek(start - 0x15000000 + 0x2D4B0)
                self.assertEqual(self.linked(start, end - start), rom.read(end - start))

    def test_indirect_calls(self):
        self.assertEqual(self.linked(0x8008B0F0 + 12 * 4, 4), bytes.fromhex('15162B28'))
        self.assertEqual(self.linked(0x8008B364, 8), bytes.fromhex('15162EF8 15162F50'))
        for site in (0x15160468, 0x15162E90):
            self.assertEqual(self.linked(site, 8), bytes.fromhex('0320F809 00000000'))

    def test_timer_and_table_relocations(self):
        self.assertEqual(len(self.raw), 244 * 4)
        # Restore FCSR before materializing the rising stage constant.
        self.assertEqual(struct.unpack_from('>II', self.raw, 380), (0x44D9F800, 0x240A0001))
        self.assertEqual(self.refs, {
            856: [('R_MIPS_HI16', 'D_8008B364')],
            864: [('R_MIPS_LO16', 'D_8008B364')],
            884: [('R_MIPS_HI16', 'D_800BE9A4')],
            888: [('R_MIPS_LO16', 'D_800BE9A4')],
        })

    def test_only_prior_stage_register_changes(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_15162B28']
        self.assertEqual([int(r['offset'], 0) for r in rows], [16, 768])
        for r in rows:
            self.assertEqual(r['filename'], 'game_18D770')
            self.assertEqual((r['expected_relocations'], r['replacement_relocations']), ('-', '-'))
            self.assertEqual((r['omit'], r['insert_after']), ('false', ''))
            word, = struct.unpack_from('>I', self.raw, int(r['offset'], 0))
            self.assertEqual(word, int(r['replacement'], 0))
        before = [int(r['expected'], 0) for r in rows]
        after = [int(r['replacement'], 0) for r in rows]
        self.assertEqual(before, [0x9086003C, 0x10A6001C])
        self.assertEqual(after, [before[0] ^ (5 << 16), before[1] ^ (5 << 16)])
