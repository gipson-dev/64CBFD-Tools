"""Check the two attachment selectors and the effect submission chain."""
import csv
from pathlib import Path
import shlex
import struct
import subprocess
import tempfile
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class PairedAttachmentEffectTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_11C2B0.c.o'
        cls.installed, cls.refs = payload(obj, 'func_150F03F8')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]

    def test_slot_and_attachment_inputs(self):
        self.assertEqual(len(self.installed), 1004)
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x11D8A8)
            self.assertEqual(self.linked(0x150F03F8, 1004), rom.read(1004))
        self.assertEqual(self.linked(0x800A1670, 2), bytes((22, 26)))
        self.assertEqual(self.linked(0x800A1838, 28), struct.pack(
            '>7f', 1 / 150, 363, 1906, 969, .001, 911, .1))

    def test_unpatched_compiler_output(self):
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as f:
            self.assertFalse(any(r[1] == 'func_150F03F8' for r in csv.reader(f) if r))
        obj = 'build/src/game/generated_11C2B0.c.o'
        plan = subprocess.check_output(['make', '-Bn', obj], cwd=self.root, text=True)
        command, = [line for line in plan.splitlines()
                    if '/cc -c ' in line and f' -o {obj}.compact ' in line]
        args = shlex.split(command)
        with tempfile.TemporaryDirectory(dir='/tmp') as folder:
            raw = Path(folder) / 'raw.o'
            subprocess.run([*args[:-2], raw, args[-1]], cwd=self.root, check=True)
            self.assertEqual(payload(raw, 'func_150F03F8'), (self.installed, self.refs))

    def test_selectors_and_random_sequence(self):
        for site in (0x15070724, 0x15070748):
            self.assertEqual(self.linked(site, 8), struct.pack('>II', 0x0D43C0FE, 0x24070001))
        self.assertEqual(len(self.refs), 38)
        calls = [symbol for off in sorted(self.refs)
                 for kind, symbol in self.refs[off] if kind == 'R_MIPS_26']
        self.assertEqual(calls, ['func_' + x for x in (
            '15145EA4', '150ADA68', '150ADA68', '150ADA20', '151C229C',
            '150ADA20', '150ADA20', '151602C0', '150ADA68', '150ADA68',
            '150ADA20', '150ADA20', '150ADA68', '15102B38')])
