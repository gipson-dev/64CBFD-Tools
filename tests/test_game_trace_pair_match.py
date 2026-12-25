"""Verify the bidirectional trace callback and its outgoing o32 argument slots."""
import csv
import shlex
import subprocess
import tempfile
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.tests.test_game_actor_triangle_transform_match import TriangleOracle

ENTRY = 0x151C71A0
SOURCE = 0x80020000
ROOT = Path(__file__).resolve().parents[2] / 'conker'


def bits(value):
    return struct.unpack('>I', struct.pack('>f', value))[0]


class TraceOracle(TriangleOracle):
    def record_call(self, target):
        count = {0x150A8050: 4, 0x150A7960: 7, 0x150AC9C0: 15, 0x151C756C: 24}[target]
        args = self.r[4:8] + [self.get(self.r[29] + i * 4, 4) for i in range(4, count)]
        if target == 0x150AC9C0:
            args[:2] = self.f[12:15:2]
        self.calls.append((target, args))

    def hook(self, target):
        args = self.calls[-1][1]
        self.r[2] = 0
        if target == 0x150A7960:
            for address, value in zip(args[4:], (4, -6, 8)):
                self.put(address, bits(value), 4)
        elif target == 0x150AC9C0:
            index = len(self.calls) - 3
            self.r[2] = self.hits >> index & 1
            for axis, address in enumerate(args[8:11]):
                self.put(address, bits(index * 10 + axis), 4)

    def execute(self, word):
        if word & 0xffe0003f == 0x46000007:  # neg.s
            self.f[word >> 6 & 31] = self.f[word >> 11 & 31] ^ 0x80000000
        else:
            super().execute(word)


class TracePairTests(unittest.TestCase):
    def test_compiler_match(self):
        path = ROOT / 'retail_word_patches.us.csv'
        if not path.exists():
            self.skipTest('Requires the decomp checkout')
        with path.open(newline='') as stream:
            rows = [r for r in csv.DictReader(stream) if r['function'] == 'func_151C71A0']
        self.assertEqual(rows, [])
        obj = 'build/src/game/generated_1F4650.c.o'
        plan = subprocess.check_output(['make', '-Bn', obj], cwd=ROOT, text=True)
        command, = [shlex.split(line) for line in plan.splitlines()
                    if '/cc -c ' in line and ' -o ' + obj + '.compact ' in line]
        with tempfile.TemporaryDirectory() as tmp:
            raw = Path(tmp) / 'trace.o'
            subprocess.run([*command[:-2], raw, command[-1]], cwd=ROOT, check=True)
            code, refs = payload(raw, 'func_151C71A0')
        self.assertEqual((len(code), len(refs)), (972, 9))
        self.assertEqual((code, refs), payload(ROOT / obj, 'func_151C71A0'))

    def test_trace_and_dispatch(self):
        image = ROOT / 'build/conker.us.elf'
        binary = ROOT / 'conker.us.bin'
        if not image.exists() or not binary.exists():
            self.skipTest('Requires private US binary and production build')
        elf = image.read_bytes()
        start = elf_slot_offset(elf, ENTRY, 972)
        code = elf[start:start + 972]
        self.assertEqual(code, binary.read_bytes()[0x1F4650:0x1F4A1C])
        table = elf_slot_offset(elf, 0x80082EC0, 4)
        self.assertEqual(struct.unpack_from('>I', elf, table)[0], ENTRY)
        constants = elf_slot_offset(elf, 0x800AAC38, 8)
        scales = elf[constants:constants + 8]
        x, y = struct.unpack('>ff', scales)
        for mode, hits in [(1, 3), (0, 0), (0, 1), (0, 2), (0, 3)]:
            for high in range(256):
                flags = high << 24 | 0x563412
                record = struct.pack('>6hIIB3xIII', 3, -2, 4, 0, 10, 0, bits(1), bits(2),
                                     mode, flags, 0xabcdef, 0x807f)
                memory = dict(enumerate(record, SOURCE))
                memory.update(enumerate(scales, 0x800AAC38))
                cpu = TraceOracle(struct.unpack('>243I', code), memory, entry=ENTRY,
                                  arguments=(SOURCE,), phase=(high & 1) * 8)
                cpu.memory.update(dict.fromkeys(range(cpu.r[29] - 384, cpu.r[29]), 0))
                cpu.hits = hits
                cpu.run()
                self.assertEqual(cpu.r[2], 1)
                self.assertEqual(len(cpu.calls), 0 if mode else 5 if hits == 3 else 4)
                if mode:
                    continue
                self.assertEqual(cpu.calls[0][1][1:], [bits(1), bits(2), 0])
                self.assertEqual(cpu.calls[1][1][1:4], [0, bits(10), 0])
                first, second = (cpu.calls[i][1] for i in (2, 3))
                for args, sign in ((first, -1), (second, 1)):
                    self.assertEqual(args[:6], list(map(bits, (5, -5, 8, 4*sign, -6*sign, 8*sign))))
                if hits == 3:
                    self.assertEqual(cpu.calls[4][1], [
                        first[8], first[7], second[8], second[7], SOURCE, SOURCE,
                        0xef, 0xcd, 0xab, high & 1, 0x12, 0x34, 0x56, high >> 1 & 1,
                        high >> 2 & 1, 1 - (high >> 3 & 1), 1 - (high >> 5 & 1),
                        high >> 6 & 1, high >> 4 & 1, bits(127*x), bits(128*y),
                        1 - (high >> 7), 255, 1])
