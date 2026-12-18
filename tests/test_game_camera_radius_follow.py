"""Verify the mode 0x40 camera follow routine and its frame bounds."""
from pathlib import Path
import csv
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob


class CameraRadiusFollowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        with (cls.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x156DE4)
            cls.words = struct.unpack('>191I', rom.read(764))

    def test_follow_words(self):
        start = elf_slot_offset(self.image, 0x15129934, 764)
        self.assertEqual(struct.unpack_from('>191I', self.image, start), self.words)
        obj = self.root / 'build/src/game/generated_156160.c.o'
        data, refs = payload(obj, 'func_15129934')
        symbols = {n: row[1] for _, n, row, _ in symbol_rows(self.image) if n}
        self.assertEqual(len(refs), 18)
        self.assertEqual(tuple(bound_blob(data, refs, symbols)), self.words[:-1])

    def test_frame(self):
        self.assertEqual(self.words[0], 0x27BDFF88)
        self.assertEqual(self.words[-4:], (0x27BD0078, 0x03E00008, 0, 0))
        stack = [(w >> 26, w & 0xFFFF) for w in self.words[1:187] if w >> 21 & 31 == 29]
        self.assertEqual([off for op, off in stack if op == 9], [104, 104, 104, 88])
        accesses = [off for op, off in stack if op in (35, 43, 49, 57)]
        self.assertEqual(len(accesses), 31)
        self.assertEqual(max(accesses) + 4, 116)

    def test_dispatch_and_helpers(self):
        caller = elf_slot_offset(self.image, 0x1512843C, 8)
        self.assertEqual(struct.unpack_from('>2I', self.image, caller), (0x0D44A64D, 0))
        calls = [0x10000000 | ((w & 0x03FFFFFF) << 2) for w in self.words if w >> 26 == 3]
        self.assertEqual(calls, [
            0x15048F90, 0x1504917C, 0x15049148, 0x150495B0, 0x150495B0,
            0x150495B0, 0x1512C150, 0x150A3FC4, 0x1510E7A4, 0x151236D0])
        start = elf_slot_offset(self.image, 0x800A3614, 12)
        self.assertEqual(struct.unpack_from('>3I', self.image, start), (0x3F99999A, 0xC61C4000, 0xC61C4000))

    def test_only_frame_adjustments(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_15129934']
        self.assertEqual([(int(r['offset'], 0), int(r['expected'], 0), int(r['replacement'], 0))
                          for r in rows], [(0, 0x27BDFF80, 0x27BDFF88), (748, 0x27BD0080, 0x27BD0078)])
        self.assertTrue(all(r['omit'] == 'false' and not r['insert_after'] for r in rows))
