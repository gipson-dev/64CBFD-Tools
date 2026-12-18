"""Check the four-port startup routine and its controller SDK calls."""
import csv
from pathlib import Path
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class ControllerStartupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        cls.raw, cls.refs = payload(cls.root / 'build/src/game_33660.c.o', 'func_15006234')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_entrypoint_queue_setup_and_controller_loop(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            for start, end in ((0x150061B0, 0x150064E0), (0x150078E0, 0x150078E8)):
                rom.seek(start - 0x15000000 + 0x2D4B0)
                self.assertEqual(self.linked(start, end - start), rom.read(end - start))
        self.assertEqual(len(self.raw), 170 * 4)
        self.assertEqual(self.linked(0x150064DC, 4), bytes(4))

    def test_controller_retry_and_accessory_calls(self):
        calls = {offset: symbol for offset, refs in self.refs.items()
                 for kind, symbol in refs if kind == 'R_MIPS_26'}
        self.assertEqual(calls, {
            0x04C: 'osContInit',
            0x068: 'osContInit',
            0x1B0: 'osPfsInit',
            0x1EC: '_MakeMotorData',
            0x218: 'osMotorStop',
        })
        self.assertEqual(len(self.refs), 47)

    def test_no_word_patches(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            self.assertFalse(any(row['function'] == 'func_15006234'
                                 for row in csv.DictReader(ledger)))
