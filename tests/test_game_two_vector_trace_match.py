"""Compare the two-vector effect callback before and after scheduling changes."""
import csv
import struct
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests.test_game_actor_triangle_transform_match import TriangleOracle

ENTRY = 0x15160E30
EFFECT, OWNER, CHILD, TARGET, MATRIX = [0x80020000 + i*4096 for i in range(5)]
TRANSFORM, NORMALIZE, TRACE = 0x15145EA4, 0x15145128, 0x15081690


def bits(value):
    return struct.unpack('>I', struct.pack('>f', value))[0]


class EffectOracle(TriangleOracle):
    control = 0

    def execute(self, word):
        rs, rt = word >> 21 & 31, word >> 16 & 31
        if word >> 26 == 17 and rs in (2, 6):
            assert word >> 11 & 31 == 31
            if rs == 2:
                self.r[rt] = self.control
            else:
                self.control = self.r[rt]
        elif word >> 26 == 17 and rs == 16 and word & 63 == 36:
            # For the finite, clamped values in these cases the conversion cannot overflow.
            value, = struct.unpack('>f', struct.pack('>I', self.f[word >> 11 & 31]))
            assert self.control == 1 and 0 <= value <= 255
            self.f[word >> 6 & 31] = int(value)
        else:
            super().execute(word)

    def record_call(self, target):
        self.calls.append((target, tuple(self.arguments(15 if target == TRACE else 4))))

    def hook(self, target):
        _, args = self.calls[-1]
        a, b, c, d = args[:4]
        result = 0
        if target == TRANSFORM:
            assert (c, d) == (MATRIX + 192, 2)
            for i in range(2):
                assert self.get(a+4*i, 4) == EFFECT + 0x20 + i*12
                dest = self.get(b+4*i, 4)
                for j, v in enumerate((1, 2, 3)):
                    self.put(dest+4*j, bits(v + (i*5 if j == 1 and self.valid else 0)), 4)
        elif target == NORMALIZE:
            assert a == b
            assert [self.get(a+4*i, 4) for i in range(3)] == [0, bits(5*self.valid), 0]
            result = self.valid
            if result:
                self.put(a+4, bits(1), 4)
                self.put(c, bits(5), 4)
                self.put(d, bits(0.2), 4)
        else:
            assert target == TRACE and a == OWNER
            assert args[1:7] == tuple(map(bits, (1, 2, 3, 0, 1, 0)))
            assert args[8:] == (0, 0, 0, 1, 0xffffffff, 0, 0)
            p = args[7]
            self.put(p, TARGET if self.hit >= 2 else 0, 4)
            for i, value in enumerate((self.distance, -20.75, 17.25, 333.5)):
                self.put(p+4+i*4, bits(value), 4)
            self.put(p+89, self.hit, 1)
        for reg in (*range(2, 16), 24, 25):
            self.r[reg] = 0xdead0000 + reg
        self.r[2] = result
        self.f[:20] = [0x7fc00000]*20


def simulate(words, case):
    mode, scale = case % 12, [-1, 0, 0.5, 2, 255, 512][case // 12 % 6]
    mem = {}
    for base, n in ((EFFECT, 64), (OWNER, 0x200), (CHILD, 48), (TARGET, 0x300)):
        mem.update(dict.fromkeys(range(base, base+n), 0xa5))

    def put(addr, value, size=4):
        mem.update(enumerate(value.to_bytes(size, 'big'), addr))

    put(EFFECT+20, CHILD)
    put(EFFECT+24, OWNER)
    put(EFFECT+28, 42, 1)
    put(EFFECT+29, 3, 1)
    put(EFFECT+56, bits(scale))
    put(EFFECT+60, 0 if mode == 3 else 1 if mode == 8 else 3, 1)
    put(OWNER, int(mode != 0))
    put(OWNER+59, 41 if mode == 1 else 42, 1)
    put(OWNER+116, 0xaf if mode == 4 else 0xa2, 1)
    put(OWNER+468, 0 if mode == 2 else MATRIX)
    put(TARGET+4, 7 if mode == 9 else 0x9e, 1)
    for i, v in enumerate((15.5, -12.75, 6.25)):
        put(OWNER+20+4*i, bits(v))
    cpu = EffectOracle(words, mem, phase=case % 2 * 8, entry=ENTRY, arguments=(EFFECT,))
    cpu.memory.update(dict.fromkeys(range(cpu.r[29]-512, cpu.r[29]+16), 0xa5))
    cpu.hit = 0 if mode == 6 else 1 if mode == 7 else 255 if mode == 11 else 2
    cpu.valid = int(mode != 5)
    cpu.distance = [0.5, 1, 3.5, 100][case // 72]
    cpu.run()
    assert cpu.control == 0
    cpu.result = (cpu.r[2], *(cpu.get(CHILD+off, n) for off, n in
                  ((9, 1), (14, 2), (16, 2), (18, 2), (47, 1))), cpu.get(TARGET+740, 4))
    cpu.snapshot = bytes(cpu.memory[k] for k in sorted(mem))
    return cpu


def resolve(word, binding):
    value = int(word, 0)
    if binding == '-':
        return value
    kind, name = binding.split(':')
    address = int(name.split('_')[1], 16)
    return value + {'R_MIPS_HI16': (address + 32768) >> 16,
                    'R_MIPS_LO16': address & 65535}[kind]


class TwoVectorTraceTests(unittest.TestCase):
    def test_effect_scheduling(self):
        root = Path(__file__).resolve().parents[2] / 'conker'
        image = root / 'build/conker.us.elf'
        binary = root / 'conker.us.bin'
        if not image.exists() or not binary.exists():
            self.skipTest('Requires the private US binary and production build')
        elf = image.read_bytes()
        start = elf_slot_offset(elf, ENTRY, 1032)
        code = elf[start:start + 1032]
        self.assertEqual(code, binary.read_bytes()[0x18E2E0:0x18E6E8])
        callback = elf_slot_offset(elf, 0x8008b108, 4)
        self.assertEqual(struct.unpack_from('>I', elf, callback)[0], ENTRY)
        installed = struct.unpack('>258I', code)
        # Undo only the named ledger rows to exercise the pre-adjustment schedule.
        original = list(installed)
        self.assertEqual(original.pop(224), 0)
        seen = set()
        with (root / 'retail_word_patches.us.csv').open(newline='') as stream:
            for row in csv.DictReader(stream):
                if row['function'] != 'func_15160E30':
                    continue
                self.assertEqual(row['filename'], 'game_18D770')
                self.assertEqual(row['omit'], 'false')
                offset = int(row['offset'], 0)
                self.assertIn(offset, range(0, 1028, 4))
                self.assertNotIn(offset, seen)
                seen.add(offset)
                k = offset // 4
                self.assertEqual(row['insert_after'], '0x00000000' if k == 223 else '')
                self.assertEqual(original[k], resolve(row['replacement'], row['replacement_relocations']))
                original[k] = resolve(row['expected'], row['expected_relocations'])
        self.assertEqual(len(seen), 52)
        self.assertIn(223*4, seen)
        visited = set()
        for case in range(288):
            with self.subTest(case=case):
                retail = simulate(installed, case)
                raw = simulate(original, case)
                self.assertEqual(raw.calls, retail.calls)
                self.assertEqual(raw.snapshot, retail.snapshot)
                self.assertEqual(raw.result, retail.result)
                mode = case % 12
                self.assertEqual(retail.result[0], int(mode >= 2))
                self.assertEqual(retail.result[-1], 1 if mode in (10, 11) else 0xa5a5a5a5)
                if 2 <= mode <= 6:
                    self.assertEqual(retail.result[1:6], (1, 15, 65524, 6, 0))
                elif mode >= 7:
                    scale = [-1, 0, 0.5, 2, 255, 512][case // 12 % 6]
                    intensity = int(max(0, min(255, scale * retail.distance)))
                    self.assertEqual(retail.result[1:6], (0, 65516, 17, 333, intensity))
                visited.update(retail.visits)
        missed = {i for i in range(258) if ENTRY + 4*i not in visited}
        self.assertEqual(missed, {12, 18, *range(200, 218)})
