"""Check the actor image renderer and its retail caller."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class ActorImageRendererTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_1B1600.c.o'
        cls.raw, cls.refs = payload(obj, 'func_15184FA4')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_slot_and_retail_caller(self):
        self.assertEqual(len(self.raw), 1200)
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x1B2454)
            self.assertEqual(self.linked(0x15184FA4, 1200), rom.read(1200))
            rom.seek(0x1B4138)
            self.assertEqual(rom.read(8), struct.pack('>II', 0x0D4613E9, 0x00008825))
            rom.seek(0x1B4154)
            self.assertEqual(rom.read(4), struct.pack('>I', 0x24500008))

    def test_final_pipe_sync_schedule(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as f:
            rows = [r for r in csv.reader(f) if r[1] == 'func_15184FA4']
        self.assertEqual(rows, [])
        self.assertEqual(struct.unpack_from('>3I', self.raw, 269*4),
                         (0xAC490000, 0xAC400004, 0x26100008))
        for word in range(269, 272):
            self.assertNotIn(word*4, self.refs)

    def test_actor_submission_and_view_restore(self):
        self.assertEqual(len(self.refs), 27)
        calls = [symbol for off in sorted(self.refs)
                 for kind, symbol in self.refs[off] if kind == 'R_MIPS_26']
        self.assertEqual(calls, ['func_' + x for x in (
            '1506196C', '1502CCFC', '1501A680', '1501A490', '1510B7B4')])
        images = [off for off in sorted(self.refs)
                  if self.refs[off] == [('R_MIPS_HI16', 'D_800DF088')]]
        self.assertEqual(len(images), 3)
