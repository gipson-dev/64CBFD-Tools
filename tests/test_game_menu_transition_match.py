"""Check the menu transition slot and constrain its compiler adjustments."""
import csv
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset


class MenuTransitionTests(unittest.TestCase):
    root = Path(__file__).resolve().parents[2] / 'conker'

    def test_installed_slot(self):
        rom = self.root / 'conker.us.bin'
        image = self.root / 'build/conker.us.elf'
        if not rom.exists() or not image.exists():
            self.skipTest('Requires private US binary and production build')
        elf = image.read_bytes()
        start = elf_slot_offset(elf, 0x151DF1BC, 952)
        self.assertEqual(elf[start:start + 952], rom.read_bytes()[0x20C66C:0x20CA24])

    def test_only_stack_and_register_fields_change(self):
        ledger = self.root / 'retail_word_patches.us.csv'
        if not ledger.exists():
            self.skipTest('Requires the decomp checkout')
        with ledger.open(newline='') as stream:
            rows = [row for row in csv.DictReader(stream)
                    if row['function'] == 'func_151DF1BC']
        self.assertEqual(len(rows), 45)
        self.assertEqual(len({row['offset'] for row in rows}), 45)
        stack = 0
        for row in rows:
            offset = int(row['offset'], 0)
            self.assertIn(offset, range(0, 952, 4))
            self.assertEqual(row['filename'], 'generated_20AE20')
            self.assertEqual(row['expected_relocations'], row['replacement_relocations'])
            self.assertEqual(row['omit'], 'false')
            self.assertFalse(row['insert_after'])
            old, new = (int(row[key], 0) for key in ('expected', 'replacement'))
            if offset < 179 * 4:
                self.assertEqual(old >> 21 & 31, 29)  # SP
                self.assertIn(old & 0xffff, (40, 44))
                self.assertEqual(new, old - 4)
                stack += 1
            else:
                # REGIMM encodes the branch condition in rt. Preserve it.
                opcode = old >> 26
                mask = {0: 0x0000f800, 1: 0x03e00000}.get(opcode, 0x03ff0000)
                self.assertNotEqual(old, new)
                self.assertEqual((old ^ new) & ~mask, 0)
        self.assertEqual(stack, 18)
