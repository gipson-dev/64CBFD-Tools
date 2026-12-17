"""Verify the camera pivot projection and smoothing calls."""
from pathlib import Path
import csv
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob


class CameraProjectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        with (cls.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x158204)
            cls.words = struct.unpack('>235I', rom.read(940))

    def test_projection_words(self):
        start = elf_slot_offset(self.image, 0x1512AD54, 940)
        self.assertEqual(struct.unpack_from('>235I', self.image, start), self.words)
        obj = self.root / 'build/src/game/generated_157840.c.o'
        data, refs = payload(obj, 'func_1512AD54')
        symbols = {n: row[1] for _, n, row, _ in symbol_rows(self.image) if n}
        self.assertEqual(len(refs), 28)
        self.assertEqual(tuple(bound_blob(data, refs, symbols)), self.words)
        self.assertEqual(self.words[0], 0x27BDFF90)
        self.assertEqual(self.words[-3:], (0x27BD0070, 0x03E00008, 0))

    def test_projection_calls(self):
        caller = elf_slot_offset(self.image, 0x1512B184, 8)
        self.assertEqual(self.image[caller:caller + 8], bytes.fromhex('0D44AB55 00000000'))
        calls = [(0x1512AD54 + 4 * i, 0x10000000 | ((w & 0x3FFFFFF) << 2))
                 for i, w in enumerate(self.words) if w >> 26 == 3]
        self.assertEqual(calls, [
            (0x1512AD6C, 0x1512B53C), (0x1512ADF8, 0x1501A764),
            (0x1512AF6C, 0x1512B1B8), (0x1512AFA4, 0x1512B730),
            (0x1512AFD8, 0x1508EF80), (0x1512B040, 0x150495B0),
            (0x1512B068, 0x150495B0), (0x1512B090, 0x150495B0)])
        start = elf_slot_offset(self.image, 0x800A3674, 4)
        self.assertEqual(self.image[start:start + 4], struct.pack('>f', 1.2))

    def test_projection_schedule(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_1512AD54']
        patches = {int(r['offset'], 0) // 4: r for r in rows}
        self.assertEqual(len(rows), 43)
        self.assertEqual(len(patches), 43)
        for i, row in patches.items():
            self.assertEqual(row['omit'], 'false')
            self.assertEqual(int(row['replacement'], 0) >> 16, self.words[i + (i > 210)] >> 16)
            if row['replacement_relocations'] == '-':
                self.assertEqual(int(row['replacement'], 0), self.words[i + (i > 210)])
            if i != 210:
                self.assertFalse(row['insert_after'])
        # Moving the flag clear out of the delay slot adds a nop. The
        # earlier exits still reach the epilogue or the inactive path.
        self.assertEqual(int(patches[210]['insert_after'], 0), 0)
        self.assertEqual(self.words[209:213], (0xA60005F8, 0x10000002, 0, 0xA60805F8))
        for i in (8, 130, 158):
            self.assertEqual(int(patches[i]['expected'], 0) + 1, self.words[i])
        for old, new, kind in ((173, 172, 'HI16'), (174, 177, 'LO16')):
            symbol = 'R_MIPS_' + kind + ':D_800A3674'
            self.assertEqual(patches[old]['expected_relocations'], symbol)
            self.assertEqual(patches[new]['replacement_relocations'], symbol)
