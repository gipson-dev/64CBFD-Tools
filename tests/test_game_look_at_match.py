"""Verify the retail look-at matrix builder, including the three zero fallbacks."""

import csv
import math
import re
import struct
import subprocess
import unittest
from pathlib import Path

from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import TimelineOracle, bits, floating
from tools.tests import test_game_look_at_matrix as camera

ROOT = Path(__file__).resolve().parents[2]
IDENTITY, SQRT = 0x150A7BC0, 0x10026530
MATRIX = 0x100000
FALLBACK = 0x80098D60


class MatrixGuest(TimelineOracle):
    """Model single-precision arithmetic and the two helper interfaces."""

    def __init__(self, values, forced=-1):
        self.r = [0] + [0xA5000000+i for i in range(1, 32)]
        self.r[4:8] = [MATRIX, *map(bits, values[:3])]
        self.r[29], self.r[31] = self.STACK, 0xDEAD0000
        self.before = self.r[:]
        self.f = [bits(i+.25) for i in range(32)]
        self.saved = self.f[20:]
        self.memory = {}
        self.forced = forced
        self.writes, self.events, self.roots, self.loads = [], [], [], []
        self.visits = set()
        for i, value in enumerate(values[3:]):
            self.put(self.STACK+16+i*4, bits(value), 4)
        for i in range(3):
            self.put(FALLBACK+i*4, bits(.001), 4)

    def execute(self, w):
        op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
        rd, fd, fn = w >> 11 & 31, w >> 6 & 31, w & 63
        addr = (self.r[rs] + ((w & 65535) ^ 32768) - 32768) & 0xFFFFFFFF
        if op == 61:
            self.put(addr, self.f[rt+1], 4)
            self.put(addr+4, self.f[rt], 4)
            self.writes.append((addr, 8))
        elif op == 53:
            self.f[rt+1], self.f[rt] = self.get(addr, 4), self.get(addr+4, 4)
        elif (op, rs, fn) == (17, 16, 3):
            self.f[fd] = bits(floating(self.f[rd]) / floating(self.f[rt]))
        elif (op, rs, fn) == (17, 16, 7):
            self.f[fd] = self.f[rd] ^ 0x80000000
        else:
            if op == 49 and FALLBACK <= addr < FALLBACK+12:
                self.loads.append((len(self.roots), addr))
            super().execute(w)

    def call(self, target):
        self.events.append(target)
        if target == IDENTITY:
            if self.r[4] != MATRIX:
                raise AssertionError('wrong matrix pointer')
            for i in range(16):
                self.put(MATRIX+4*i, bits(float(i % 5 == 0)), 4)
        elif target == SQRT:
            stage = len(self.roots)
            self.roots.append(self.f[12])
            value = bits(math.sqrt(floating(self.f[12])))
            if self.forced == stage:
                value = bits(-0.)
                self.put(FALLBACK+4*stage, bits(stage+2), 4)
        else:
            raise AssertionError(hex(target))
        self.f[:20] = [bits(-99.)]*20
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xDEAD0000+i
        if target == SQRT:
            self.f[0] = value

    def scan(self, words):
        pc = 0
        for _ in range(200):
            self.visits.add(pc)
            w = words[pc]
            if w >> 16 == 0x4502:  # bc1fl annuls its delay slot on fallthrough.
                if self.condition:
                    pc += 2
                else:
                    self.visits.add(pc+1)
                    self.execute(words[pc+1])
                    pc += 1 + (w & 65535)
            elif w >> 26 == 3 or w == 0x03E00008:
                self.visits.add(pc+1)
                if w >> 26 == 3:
                    self.r[31] = 0x15047390 + 4*(pc+2)
                self.execute(words[pc+1])
                if w == 0x03E00008:
                    return [self.get(MATRIX+4*i, 4) for i in range(16)]
                self.call(0x10000000 | ((w & 0x3FFFFFF) << 2))
                pc += 2
            else:
                self.execute(w)
                pc += 1
        raise AssertionError('missing return')


class LookAtMatchTests(unittest.TestCase):
    run_case = camera.GameLookAtMatrixTests.run_case

    @classmethod
    def setUpClass(cls):
        camera.GameLookAtMatrixTests.setUpClass.__func__(cls)
        cls.words = struct.unpack('>190I', (ROOT/'conker/conker.us.bin').read_bytes()[0x74840:0x74B38])

    def test_direct_compiler_match(self):
        source = (ROOT/'conker/src/game/generated_71820.c').read_text()
        body = re.search(r'void func_15047390\([^;{]*\{\n.*?\n\}', source, re.S).group()
        unit = """typedef float f32;
extern f32 D_80098D60, D_80098D64, D_80098D68;
void guMtxIdentF(f32 mf[4][4]);
f32 sqrtf(f32);
"""
        (self.path/'unit.c').write_text(unit + body + '\n')
        args = '-c -32 -G 0 -Xfullwarn -Xcpluscomm -signed -nostdinc -non_shared -Wab,-r4300_mul'
        args += ' -mips2 -o32 -O2 -g3 -o unit.o unit.c'
        subprocess.run([str(ROOT/'ido/ido5.3_recomp/cc'), *args.split()], cwd=self.path, check=True)
        raw, refs = payload(self.path/'unit.o', 'func_15047390')
        self.assertEqual(len(refs), 10)
        bindings = {f'D_{FALLBACK+i:08X}': FALLBACK+i for i in (0, 4, 8)}
        bindings.update(guMtxIdentF=IDENTITY, sqrtf=SQRT)
        self.assertEqual(tuple(bound_blob(raw, refs, bindings)), self.words)
        with (ROOT/'conker/retail_word_patches.us.csv').open(newline='') as f:
            self.assertFalse(any(r['function'] == 'func_15047390' for r in csv.DictReader(f)))

    def test_native_matrix_and_norms_against_guest(self):
        visits = set()
        lines = []
        for args in ((1, 2, 5, 0, 0, 0, 0, 1, 0), (-4, 2, 1, 5, -2, 4, 1, 2, 3),
                     (3, 3, 3, 3, 3, 3, 0, 0, 0), (0, 0, 5, 0, 0, 0, 0, 0, 1),
                     (0, 0, .0001, 0, 0, 0, 0, 1, 0)):
            for forced in (-1, 0, 1, 2):
                guest = MatrixGuest(args, forced)
                result = guest.scan(self.words)
                self.assertEqual(guest.events, [IDENTITY, SQRT, SQRT, SQRT])
                self.assertEqual(guest.f[20:], guest.saved)
                for reg in (*range(16, 24), 29, 30, 31):
                    self.assertEqual(guest.r[reg], guest.before[reg])
                self.assertEqual(guest.loads, [(i+1, FALLBACK+4*i) for i, root in
                                                enumerate(guest.roots) if root == 0 or i == forced])
                visits.update(guest.visits)
                lines.append('initialize();')
                for i, arg in enumerate(args):
                    lines.append(f'parameters[{i}] = from_bits({bits(arg)}u);')
                lines.append(f'forced_stage = {forced}; forced_bits = 0x80000000;')
                lines.append('constant_mutation = 1; build(); CHECK(phase == 4 && !error);')
                for i, value in enumerate(result):
                    lines.append(f'CHECK(bits(matrix[{i//4}][{i%4}]) == {value}u);')
                for i, value in enumerate(guest.roots):
                    lines.append(f'CHECK(bits(roots[{i}]) == {value}u);')
        self.assertEqual(visits, set(range(190)))
        self.run_case('\n'.join(lines))
