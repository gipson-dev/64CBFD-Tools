"""Check the two-slot trail callback and its scheduling adjustments."""
import csv
import shlex
import subprocess
import tempfile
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
        cls.fitted, cls.refs = payload(obj, 'func_1518C0B8')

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
        self.assertEqual(len(self.fitted), 290 * 4)
        self.assertEqual(self.refs, {
            112: [('R_MIPS_HI16', 'D_800BE9A4')],
            116: [('R_MIPS_LO16', 'D_800BE9A4')],
            636: [('R_MIPS_HI16', 'D_800BE9A4')],
            648: [('R_MIPS_LO16', 'D_800BE9A4')],
        })

    def test_compiler_emits_traversal_and_normalization_directly(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_1518C0B8']
        self.assertEqual([int(row['offset'], 0) for row in rows], [0x424, 0x428])
        obj = 'build/src/game/generated_1B8F40.c.o'
        plan = subprocess.check_output(['make', '-Bn', obj], cwd=self.root, text=True)
        cmd = next(shlex.split(line) for line in plan.splitlines()
                   if ' -o ' + obj + '.compact ' in line)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'trail.o'
            subprocess.run([*cmd[:-2], path, cmd[-1]], cwd=self.root, check=True)
            raw, refs = payload(path, 'func_1518C0B8')
        self.assertEqual(refs, self.refs)
        constants = [0x240F0002, 0x240D0003]
        self.assertEqual(list(struct.unpack_from('>II', raw, 0x424)), constants)
        expected = bytearray(raw)
        struct.pack_into('>II', expected, 0x424, *reversed(constants))
        self.assertEqual(expected, self.fitted)
        for index, row in enumerate(rows):
            self.assertEqual(row['filename'], 'generated_1B8F40')
            self.assertEqual(int(row['expected'], 0), constants[index])
            self.assertEqual(int(row['replacement'], 0), constants[1-index])
            self.assertEqual((row['expected_relocations'], row['replacement_relocations']), ('-', '-'))
            self.assertEqual((row['omit'], row['insert_after'], row['insert_after_relocations']),
                             ('false', '', ''))
