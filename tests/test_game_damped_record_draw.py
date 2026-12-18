"""Check damped record rendering, matrix calls and display-list assets."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class DampedRecordDrawTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_1B1600.c.o'
        cls.raw, cls.refs = payload(obj, 'func_15187A98')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_draw_callback_and_dispatch_windows(self):
        self.assertEqual(self.linked(0x8008B4A8 + 6 * 52 + 8, 4), struct.pack('>I', 0x15187A98))
        with (self.root / 'conker.us.bin').open('rb') as rom:
            for pc, size in [(0x151677D8, 40), (0x15167894, 36), (0x15187A98, 181 * 4)]:
                rom.seek(pc - 0x15000000 + 0x2D4B0)
                self.assertEqual(self.linked(pc, size), rom.read(size))

    def test_matrix_calls_and_frame(self):
        self.assertEqual(len(self.raw), 181 * 4)
        self.assertEqual(struct.unpack_from('>I', self.raw)[0], 0x27BDFF00)
        self.assertEqual(len(self.refs), 11)
        calls = [symbol for offset in sorted(self.refs)
                 for kind, symbol in self.refs[offset] if kind == 'R_MIPS_26']
        self.assertEqual(calls, ['func_150A7DA0', 'guMtxF2L2', 'func_150A7DA0',
                                 'func_150A8050', 'func_15187D6C', 'func_150A7A48', 'guMtxF2L'])

    def test_vertices_and_guard_ledger(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            self.assertFalse(any('func_15187A98' in row for row in csv.reader(ledger)))
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x231FF8)
            self.assertEqual(self.linked(0x8008D538, 64), rom.read(64))
