"""Verify the camera orbit, spring arguments and minimum range."""
from pathlib import Path
import csv
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob


class CameraOrbitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        with (cls.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x14F8F0)
            cls.words = struct.unpack('>336I', rom.read(1344))

    def test_orbit_words(self):
        start = elf_slot_offset(self.image, 0x15122440, 1344)
        self.assertEqual(struct.unpack_from('>336I', self.image, start), self.words)
        obj = self.root / 'build/src/game/generated_14F8F0.c.o'
        data, refs = payload(obj, 'func_15122440')
        symbols = {n: row[1] for _, n, row, _ in symbol_rows(self.image) if n}
        self.assertEqual(len(refs), 28)
        self.assertEqual(tuple(bound_blob(data, refs, symbols)), self.words)
        self.assertEqual(self.words[0], 0x27BDFF88)
        self.assertEqual(self.words[-3:], (0x8FB00020, 0x03E00008, 0x27BD0078))


    def test_orbit_calls(self):
        caller = elf_slot_offset(self.image, 0x1512842C, 8)
        self.assertEqual(struct.unpack_from('>2I', self.image, caller), (0x0D448910, 0))
        calls = [(i, 0x10000000 | ((w & 0x03FFFFFF) << 2))
                 for i, w in enumerate(self.words) if w >> 26 == 3]
        self.assertEqual(calls, [
            (22, 0x1512A390), (105, 0x15123070),
            (132, 0x15047C00), (137, 0x15047D60), (144, 0x15047D60), (147, 0x15047C00),
            (224, 0x150495B0), (235, 0x150495B0), (246, 0x150495B0), (279, 0x150491EC)])

    def test_orbit_guards(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_15122440']
        self.assertEqual(len(rows), 63)
        raw = list(self.words)
        offsets = set()
        for row in rows:
            i, rem = divmod(int(row['offset'], 0), 4)
            self.assertEqual(rem, 0)
            self.assertNotIn(i, offsets)
            offsets.add(i)
            self.assertEqual(row['filename'], 'generated_14F8F0')
            self.assertEqual(row['omit'], 'false')
            self.assertFalse(row['insert_after'])
            relocation = 'R_MIPS_LO16:D_800A3490' if i == 207 else '-'
            self.assertEqual(row['expected_relocations'], relocation)
            self.assertEqual(row['replacement_relocations'], relocation)
            self.assertEqual(int(row['replacement'], 0), self.words[i] & (0xFFFF0000 if i == 207 else 0xFFFFFFFF))
            raw[i] = int(row['expected'], 0)
        self.assertEqual([i for i, w in enumerate(raw) if w >> 26 == 3],
                         [i for i, w in enumerate(self.words) if w >> 26 == 3])
        # The likely branch executes the same load in its delay slot that
        # the ordinary branch reaches at word 204. Both skip the reset.
        self.assertEqual(raw[194] >> 26, 20)
        self.assertEqual(195 + (raw[194] & 65535), 205)
        self.assertEqual(raw[195], self.words[204])
        self.assertEqual(self.words[194] >> 26, 4)
        self.assertEqual(195 + (self.words[194] & 65535), 204)
        self.assertEqual((raw[185], raw[190]), (0xC7AC006C, 0xC7AE0070))
