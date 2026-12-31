"""Compare route selection before and after the scheduling adjustments."""
import csv
import math
from pathlib import Path
import struct
import subprocess
import tempfile
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.test_game_actor_triangle_transform_match import TriangleOracle

ENTRY = 0x15077508
ACTOR = 0x80020000
NODES = 0x80030000
PATH = 0x80040000
RANDOM = 0x150ADA68
NEAREST = 0x15086098
ROUTE = 0x15086364
POSITION = 0x15086CBC


def bits(value):
    return struct.unpack('>I', struct.pack('>f', value))[0]


class RouteOracle(TriangleOracle):
    def execute(self, word):
        op, rs, rt = word >> 26, word >> 21 & 31, word >> 16 & 31
        if op == 32:
            addr = self.r[rs] + ((word & 65535) ^ 32768) - 32768
            self.r[rt] = ((self.get(addr, 1) ^ 128) - 128) & 0xffffffff
        elif op == 17 and rs == 16 and word & 63 == 4:
            value = struct.unpack('>f', struct.pack('>I', self.f[word >> 11 & 31]))[0]
            self.f[word >> 6 & 31] = bits(math.sqrt(value))
        else:
            super().execute(word)

    def record_call(self, target):
        if target == NEAREST:
            args = (self.f[12], self.f[14], *self.arguments(7)[2:])
        elif target == ROUTE:
            args = tuple(self.arguments(5))
        elif target == POSITION:
            args = (self.r[4],)
        else:
            assert target == RANDOM
            args = ()
        self.calls.append((target, args))

    def hook(self, target):
        result = 0
        random_value = 0
        if target == POSITION:
            result = self.valid
            if result:
                for address, value in zip(self.r[5:8], self.coords):
                    self.put(address, bits(value), 4)
        elif target == RANDOM:
            random_value = bits(next(self.draws))
        else:
            result = self.answer
        for reg in (*range(2, 16), 24, 25):
            self.r[reg] = 0xdead0000 + reg
        self.r[2] = result
        self.f[:20] = [0x7fc00000] * 20
        self.f[0] = random_value


def simulate(words, case):
    memory = dict.fromkeys(range(ACTOR, ACTOR + 812), 0)
    memory.update(dict.fromkeys(range(PATH, PATH + 16), 0xa5))

    def put(address, value, size=4):
        memory.update(enumerate(value.to_bytes(size, 'big'), address))

    mode = case % 2
    current = (255, 2, 3)[case // 2 % 3]
    previous = (255, 4, 1)[case // 6 % 3]
    goal = (255, 2, 5)[case // 18 % 3]
    avoid = 255 if case & 4 else 1
    count = case % 13 if case % 13 < 2 else 3
    links = (255, previous, 255, previous, 255) if case % 7 == 0 else (1, 4, 5, 255, 3)
    put(0x800d154c, ACTOR)
    put(0x800d1890, mode, 1)
    put(0x800d2108, PATH + 64)
    put(PATH + 65, count, 1)
    put(0x800d2104, PATH + 32)
    put(PATH + 36, PATH)
    put(0x800d2350, NODES)
    put(0x800d2354, 0x12345678)
    for i in range(6):
        put(NODES + 16*i + 8, (case + 9*i) & 255, 1)
        memory.update(enumerate(links, NODES + 16*i + 9))
    for offset, value in ((0x13f, 1), (0x20f, current), (0x210, previous),
                          (0x211, goal), (0x212, avoid), (0x21e, 9)):
        put(ACTOR + offset, value, 1)
    put(ACTOR + 0x214, 0x1379abcd)
    put(ACTOR + 0x25c, 0x815)
    for i, value in enumerate((10, -20, 30)):
        put(ACTOR + 20 + 4*i, bits(value))
    cpu = RouteOracle(words, memory, phase=case // 3 % 2 * 8, entry=ENTRY, arguments=())
    cpu.memory.update(dict.fromkeys(range(cpu.r[29] - 256, cpu.r[29] + 16), 0xa5))
    cpu.answer = 255 if case % 11 == 0 else 3
    cpu.valid = int(case % 17 != 0)
    cpu.coords = [(10, -12, 30), (11, 30, 30), (13, 5, 34), (-37, -7, 90)][case // 5 % 4]
    samples = [0.5] * 6 if case % 5 == 0 else [0.75, 0.25, 0.125, 0.625, 0.5, 0.375]
    cpu.draws = iter(samples)
    cpu.inputs = [mode, current, previous, goal, avoid, count, *links, cpu.answer, cpu.valid,
                  *map(bits, cpu.coords), *map(bits, samples)]
    cpu.run()
    cpu.outputs = [cpu.get(ACTOR + off, n) for off, n in
                   ((0x20f, 1), (0x210, 1), (0x214, 4), (0x21e, 1), (0x25c, 4))]
    cpu.outputs += [cpu.get(PATH + k, 2) for k in range(0, 16, 2)]
    return cpu


def resolve(word, binding):
    value = int(word, 0)
    if binding == '-':
        return value
    kind, name = binding.split(':')
    address = int(name.split('_')[1], 16)
    return value + {'R_MIPS_HI16': (address + 32768) >> 16,
                    'R_MIPS_LO16': address & 65535}[kind]


class RouteSelectionTests(unittest.TestCase):
    def test_route_scheduling(self):
        root = Path(__file__).resolve().parents[2] / 'conker'
        image = root / 'build/conker.us.elf'
        binary = root / 'conker.us.bin'
        if not image.exists() or not binary.exists():
            self.skipTest('Requires the private US binary and production build')
        elf = image.read_bytes()
        start = elf_slot_offset(elf, ENTRY, 1000)
        code = elf[start:start + 1000]
        self.assertEqual(code, binary.read_bytes()[0xA49B8:0xA4DA0])
        callback = elf_slot_offset(elf, 0x80086a78, 4)
        self.assertEqual(struct.unpack_from('>I', elf, callback)[0], ENTRY)
        installed = struct.unpack('>250I', code)
        # Undo only the named ledger rows to exercise the pre-adjustment schedule.
        original = list(installed)
        seen = set()
        with (root / 'retail_word_patches.us.csv').open(newline='') as stream:
            for row in csv.DictReader(stream):
                if row['function'] != 'func_15077508':
                    continue
                self.assertEqual(row['filename'], 'game_A28B0')
                self.assertEqual(row['omit'], 'false')
                self.assertFalse(row['insert_after'])
                offset = int(row['offset'], 0)
                self.assertIn(offset, range(0, 1000, 4))
                self.assertNotIn(offset, seen)
                seen.add(offset)
                self.assertEqual(installed[offset // 4],
                                 resolve(row['replacement'], row['replacement_relocations']))
                original[offset // 4] = resolve(row['expected'], row['expected_relocations'])
        self.assertEqual(len(seen), 83)
        # The X delta now stays in f14 across the random draw, including
        # the square and the spill/reload at SP + 0x48.
        self.assertTrue(seen.isdisjoint(4*i for i in (179, 181, 192, 201)))
        # Width stays in f18 and spills at SP + 0x4c across the random draw.
        self.assertTrue(seen.isdisjoint(4*i for i in (183, 195, 196, 199)))
        flags = """
            -c -32 -G 0 -Xfullwarn -Xcpluscomm -signed -nostdinc -non_shared
            -Wab,-r4300_mul -D_LANGUAGE_C -D_FINALROM -DF3DEX_GBI_2 -D_MIPS_SZLONG=32
            -woff 649,838 -I . -I include -I include/2.0L -I include/2.0L/PR
            -I include/libc -I src/libultra/os -I src/libultra/audio -I src/libultra/io
            -O2 -g3 -mips2 -o32
        """.split()
        with tempfile.TemporaryDirectory(dir=root / 'build') as tmp:
            obj = Path(tmp).relative_to(root) / 'route.o'
            subprocess.run(['../ido/ido5.3_recomp/cc', *flags, '-o', obj, 'src/game_A28B0.c'],
                           cwd=root, check=True)
            data, refs = payload(root / obj, 'func_15077508')
        symbols = {n: row[1] for _, n, row, _ in symbol_rows(elf) if n}
        self.assertEqual(len(refs), 21)
        self.assertEqual(list(bound_blob(data, refs, symbols)), original)
        visited = set()
        for case in range(864):
            with self.subTest(case=case):
                retail = simulate(installed, case)
                raw = simulate(original, case)
                self.assertEqual(raw.calls, retail.calls)
                self.assertEqual(raw.outputs, retail.outputs)
                for cpu in (retail, raw):
                    self.assertEqual(cpu.r[16:24], cpu.before[16:24])
                    self.assertEqual(cpu.r[29:32], cpu.before[29:32])
                visited.update(retail.visits)
        self.assertEqual({i for i in range(250) if ENTRY + 4*i not in visited},
                         {85, 170, 171, 172})
