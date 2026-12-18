"""Check asset-block decoding, its caller and the output buffer layout."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob


class AssetRunTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        cls.raw, cls.refs = payload(cls.root / 'build/src/game/generated_42DC0.c.o', 'func_15015A38')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_walker_decoder_and_alignment(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x42DD0)
            self.assertEqual(self.linked(0x15015920, 280 + 1096), rom.read(280 + 1096))
        self.assertEqual(self.linked(0x15015E7C, 4), bytes(4))

    def test_no_decoder_guards(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            self.assertFalse(any(row['function'] == 'func_15015A38' for row in csv.DictReader(ledger)))
        symbols = {n: row[1] for _, n, row, _ in symbol_rows(self.image) if n}
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x42EE8)
            expected = struct.unpack('>273I', rom.read(1092))
        self.assertEqual(tuple(bound_blob(self.raw, self.refs, symbols)), expected)

    def test_output_bindings(self):
        expected = {}
        for hi, lo, symbol in ((44, 48, 'D_80085994'), (152, 156, 'D_80085990'),
                               (92, 172, 'D_80085990'), (836, 840, 'D_80085990')):
            expected[hi] = [('R_MIPS_HI16', symbol)]
            expected[lo] = [('R_MIPS_LO16', symbol)]
        self.assertEqual(self.refs, expected)
        pixels, metadata = struct.unpack('>II', self.linked(0x80085990, 8))
        self.assertEqual(metadata - pixels, 95 * 224)

    def test_cursor_index_and_selector(self):
        self.assertEqual(struct.unpack('>4I', self.linked(0x150159B4, 16)),
                         (0x02002025, 0x02202825, 0x0D40568E, 0x02803025))
        self.assertEqual(struct.unpack('>II', self.linked(0x80082F80, 8)), (0x40F10, 0x42450))
