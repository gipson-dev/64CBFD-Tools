"""Regression checks for camera preset offsets and the retained scale pool."""
from pathlib import Path
import csv
import struct
import subprocess
import tempfile
import unittest

from tools.check_camera_angles_151287e0_pool import verify
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload


class CameraAngleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()

    def test_camera_angle_slot(self):
        start = elf_slot_offset(self.image, 0x151287E0, 1232)
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x155C90)
            self.assertEqual(self.image[start:start + 1232], rom.read(1232))
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            self.assertFalse(any(r['function'] == 'func_151287E0' for r in csv.DictReader(ledger)))

    def test_angle_pool_and_smoothing_calls(self):
        start = elf_slot_offset(self.image, 0x800A35B0, 32)
        self.assertEqual(self.image[start:start + 32], struct.pack('>ff', 1 / 90, 1 / 2700) * 4)
        raw, refs = payload(self.root / 'build/src/game/generated_155C90.c.o', 'func_151287E0')
        self.assertEqual(len(raw), 1228)
        calls = [at // 4 for at, entries in refs.items() if ('R_MIPS_26', 'func_150495B0') in entries]
        self.assertEqual(sorted(calls), [35, 45, 177, 274, 298])

    def test_camera_output_arguments(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            for pc in (0x15123044, 0x15129358, 0x1512F838):
                rom.seek(pc - 0x15000000 + 0x2D4B0)
                self.assertEqual(struct.unpack('>2I', rom.read(8)), (0x0D44A1F8, 0x3025))
            rom.seek(0x15128108 - 0x15000000 + 0x2D4B0)
            self.assertEqual(struct.unpack('>3I', rom.read(12)), (0x26250034, 0x26260038, 0x0D44A1F8))

    def test_reject_changed_scale_or_reference(self):
        compiler = [
            '../ido/ido5.3_recomp/cc', '-c', '-32', '-G', '0',
            '-Xfullwarn', '-Xcpluscomm', '-signed', '-nostdinc', '-non_shared',
            '-Wab,-r4300_mul', '-D_LANGUAGE_C', '-D_FINALROM', '-DF3DEX_GBI_2', '-D_MIPS_SZLONG=32',
            '-woff', '649,838', '-I', '.', '-I',
            'include', '-I', 'include/2.0L', '-I', 'include/2.0L/PR',
            '-I', 'include/libc', '-I', 'src/libultra/os', '-I',
            'src/libultra/audio', '-I', 'src/libultra/io', '-O2', '-g3',
            '-mips2', '-o32',
        ]
        with tempfile.TemporaryDirectory(dir='/tmp') as folder:
            obj = Path(folder) / 'camera.o'
            subprocess.run(compiler + ['-o', str(obj), 'src/game/generated_155C90.c'],
                           cwd=self.root, capture_output=True, check=True)
            verify(obj)
            data = obj.read_bytes()
            for pattern in (struct.pack('>ff', 1 / 90, 1 / 2700) * 4, bytes.fromhex('c4300014')):
                self.assertEqual(data.count(pattern), 1)
                changed = bytearray(data)
                changed[data.index(pattern) + len(pattern) - 1] ^= 4
                obj.write_bytes(changed)
                with self.assertRaises(ValueError):
                    verify(obj)
