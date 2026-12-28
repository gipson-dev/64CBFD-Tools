"""Check the menu transition slot and direct compiler match."""
import csv
import shlex
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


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

    def test_no_word_guards(self):
        ledger = self.root / 'retail_word_patches.us.csv'
        if not ledger.exists():
            self.skipTest('Requires the decomp checkout')
        with ledger.open(newline='') as stream:
            rows = [row for row in csv.DictReader(stream)
                    if row['function'] == 'func_151DF1BC']
        self.assertEqual(rows, [])

    def test_raw_compiler_output(self):
        target = 'build/src/game/generated_20AE20.c.o'
        if not (self.root / target).exists():
            self.skipTest('Requires the production object')
        plan = subprocess.check_output(['make', '-Bn', target], cwd=self.root, text=True)
        command, = [shlex.split(line) for line in plan.splitlines()
                    if '/cc -c ' in line and target + '.compact ' in line]
        self.assertEqual(command[-2:], [target + '.compact', 'src/game/generated_20AE20.c'])
        with tempfile.TemporaryDirectory(dir=self.root / 'build') as folder:
            raw = Path(folder) / 'menu.o'
            command[-2] = str(raw.relative_to(self.root))
            subprocess.run(command, cwd=self.root, check=True)
            code, refs = payload(raw, 'func_151DF1BC')
            self.assertEqual((len(code), len(refs)), (952, 76))
            self.assertEqual((code, refs), payload(self.root / target, 'func_151DF1BC'))
