"""Check the radial burst before padding and after linking."""
import csv
from pathlib import Path
import shlex
import struct
import subprocess
import tempfile
import unittest

from tools.check_radial_burst_1514ab5c_pool import verify
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class RadialBurstTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        obj = cls.root / 'build/src/game/generated_176A00.c.o'
        cls.installed, cls.refs = payload(obj, 'func_1514AB5C')

    def linked(self, address, size):
        start = elf_slot_offset(self.image, address, size)
        return self.image[start:start + size]


    def test_linked_burst(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x17800C)
            self.assertEqual(self.linked(0x1514AB5C, 576), rom.read(576))
        self.assertEqual(len(self.refs), 22)
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as f:
            self.assertFalse(any(r[1] == 'func_1514AB5C' for r in csv.reader(f) if r))

    def test_direct_and_reject_changed_body(self):
        obj = 'build/src/game/generated_176A00.c.o'
        plan = subprocess.check_output(['make', '-Bn', obj], cwd=self.root, text=True)
        with tempfile.TemporaryDirectory(dir='/tmp') as folder:
            outputs = {}
            for line in plan.splitlines():
                for command in line.split(' && '):
                    if '/cc -c ' not in command or f' -o {obj}.' not in command:
                        continue
                    args = shlex.split(command)
                    target = Path(folder) / Path(args[-2]).name
                    outputs[Path(args[-1]).stem] = target
                    subprocess.run([*args[:-2], target, args[-1]], cwd=self.root, check=True)
            raw = outputs['generated_176A00']
            pools = [('D_800A5810', outputs['radial_spray']),
                     ('D_800A5860', outputs['effect_payload'])]
            verify(raw, literal_objects=pools)
            body, refs = payload(raw, 'func_1514AB5C')
            self.assertEqual(body, self.installed)
            anchored = {off: [(kind, 'D_800A57B0' if name == '.rodata' else name)
                              for kind, name in rows] for off, rows in refs.items()}
            self.assertEqual(anchored, self.refs)

            data = bytearray(raw.read_bytes())
            self.assertEqual(data.count(body), 1)
            data[data.index(body) + 0x83] ^= 1
            raw.write_bytes(data)
            with self.assertRaisesRegex(ValueError, 'owner body or bindings changed'):
                verify(raw, literal_objects=pools)
