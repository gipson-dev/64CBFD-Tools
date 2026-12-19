"""Exercise both scene-buffer passes with modeled graphics and surface helpers."""
import csv
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests.test_game_actor_triangle_transform_match import TriangleOracle

ENTRY = 0x150045C4
RECORDS = 0x80020000
MATRICES = 0x80031000
VERTICES = 0x80040000
CALLBACKS = (0, 0x15116058, 0x15116110, 0x151150B0, 0x151150BC)


def bits(value):
    return struct.unpack('>I', struct.pack('>f', value))[0]


def floating(value):
    return struct.unpack('>f', struct.pack('>I', value))[0]


class SceneOracle(TriangleOracle):
    def record_call(self, target):
        self.calls.append(target)

    def hook(self, target):
        a, b, c, d = self.r[4:8]
        if target == 0x15004A4C:
            pass
        elif target == 0x150A7BC0:
            self.identities.append(a)
        elif target == 0x1511490C:
            self.record = (b - RECORDS) // 160
            self.transforms.append(self.record)
        elif target == 0x150A7790:
            self.matrix_outputs.append(b)
            for i in range(16):
                self.put(b + 4*i, 0x100 + self.record + i, 4)
        elif target == 0x10023A10:
            self.copies.append((a, b, c))
            for k in range(c):
                self.put(b + k, self.get(a + k, 1), 1)
        elif target == 0x150A7960:
            for k, value in enumerate((b, c, d)):
                ptr = self.get(self.r[29] + 16 + 4*k, 4)
                self.put(ptr, bits(floating(value) + (2.5, -3.25, 4.75)[k]), 4)
        elif target == 0x1510F800:
            self.resets.append(a)
        elif target == 0x150A44F0:
            self.notifications.append((a, self.get(b, 2), c))
        elif target == 0x1510E7A4:
            args = list(self.arguments(14))
            self.queries.append((len(self.resets), args[1], args[3], *args[5:]))
            self.put(a, 1000 + args[10], 4)
            self.put(c, bits(args[10] + 0.25), 4)
            self.put(args[4], 42, 4)
        else:
            raise AssertionError(hex(target))
        for reg in (*range(2, 16), 24, 25):
            self.r[reg] = 0xdead0000 + reg
        self.f[:20] = [0x7fc00000] * 20


def simulate(words, case):
    count = case % 7 - 1
    active = case // 7 % 2
    memory = {}

    def set_value(address, value, size=4):
        memory.update(enumerate((value % (1 << (size*8))).to_bytes(size, 'big'), address))

    set_value(0x800DBEF0, count)
    set_value(0x800DBEF4, RECORDS)
    set_value(0x800BE9C0, active, 1)
    set_value(0x800D37E0, 0, 2)
    set_value(0x800959D0, bits(-10000))
    set_value(0x800959D4, bits(20000))
    for i in range(2):
        set_value(0x80089250 + 4*i, MATRICES - 8 + i*4)
        set_value(MATRICES - 8 + i*4, MATRICES + i*512)
    memory.update(dict.fromkeys(range(MATRICES, MATRICES + 1024), 0xa5))
    for i in range(max(count, 0)):
        base = RECORDS + 160*i
        v = VERTICES + 256*i
        memory.update(dict.fromkeys(range(base, base + 160), 0))
        memory.update(dict.fromkeys(range(v, v + 256), 0x5a))
        seed = case + i*17
        for j, val in enumerate((-32 + i, 11, 70 - i, seed % 4)):
            set_value(base + 16 + 2*j, val, 2)
        for j in range(3):
            set_value(base + 32 + 4*j, v + j*64)
            for axis in range(3):
                set_value(v + 128 + 16*j + 2*axis, j*10 + axis - 13, 2)
        set_value(base + 56, CALLBACKS[seed % 5])
        set_value(base + 79, seed & 96, 1)
        set_value(base + 110, seed % 3, 1)
        set_value(base + 111, seed * 19, 1)
        set_value(base + 112, seed // 4 % 2, 1)
    cpu = SceneOracle(words, memory, phase=case % 2 * 8, entry=ENTRY, arguments=(42,))
    cpu.memory.update(dict.fromkeys(range(cpu.r[29] - 256, cpu.r[29] + 16), 0xa5))
    cpu.identities, cpu.transforms, cpu.matrix_outputs, cpu.copies = [], [], [], []
    cpu.resets, cpu.notifications, cpu.queries = [], [], []
    cpu.run()
    return cpu


class SceneBufferTests(unittest.TestCase):
    def test_installed_scene_buffers(self):
        root = Path(__file__).resolve().parents[2] / 'conker'
        image = root / 'build/conker.us.elf'
        binary = root / 'conker.us.bin'
        if not image.exists() or not binary.exists():
            self.skipTest('Requires the private US binary and production build')
        elf = image.read_bytes()
        start = elf_slot_offset(elf, ENTRY, 992)
        code = elf[start:start + 992]
        self.assertEqual(code, binary.read_bytes()[0x31A74:0x31E54])
        data = elf_slot_offset(elf, 0x800959D0, 8)
        self.assertEqual(struct.unpack_from('>ff', elf, data), (-10000, 20000))
        with (root / 'retail_word_patches.us.csv').open(newline='') as stream:
            self.assertFalse(any(r['function'] == 'func_150045C4' for r in csv.DictReader(stream)))
        words = struct.unpack('>248I', code)
        for case in range(336):
            with self.subTest(case=case):
                self.check_buffers(words, case)

    def check_buffers(self, words, case):
        cpu = simulate(words, case)
        count = max(0, case % 7 - 1)
        active = case // 7 % 2
        self.assertEqual(cpu.identities, [0x800DBF08, 0x800DBF48])
        self.assertEqual(cpu.transforms, list(range(count)))
        self.assertEqual(cpu.resets, [2] * count)
        copies, matrices, notices, queries = [], [], [], []
        for i in range(count):
            seed = case + i*17
            addr = RECORDS + 160*i
            callback = CALLBACKS[seed % 5]
            self.assertEqual(cpu.get(addr + 78, 1), 3 if seed % 5 < 3 else 0)
            self.assertEqual(cpu.get(addr + 56, 4), 0 if callback == 0x151150B0 else callback)
            if seed // 4 % 2:
                v = VERTICES + i*256
                copies.append((v, v + 64, 16*(seed % 4)))
                for k in range(seed % 4):
                    for axis, delta in enumerate((2.5, -3.25, 4.75)):
                        expected = int(k*10 + axis - 13 + delta) & 65535
                        for buffer in (v, v + 64):
                            self.assertEqual(cpu.get(buffer + 16*k + 2*axis, 2), expected)
                    self.assertEqual(cpu.get(v + 64 + 16*k + 6, 2), 0x5a5a)
            else:
                m = MATRICES + i*64
                matrices.append(m + active*512)
                copies.append((m + active*512, m + (1-active)*512, 64))
                for j in range(16):
                    self.assertEqual(cpu.get(m + 4*j, 4), 0x100 + i + j)
                    self.assertEqual(cpu.get(m + 512 + 4*j, 4), 0x100 + i + j)
            flags = seed * 19 & 255
            if flags & 128 and seed & 96 != 32:
                notices.append((1, i, 1))
            query = seed % 3 != 1 and flags & 32
            if query:
                queries.append((count, 0, 0, 0, bits(i-32), bits(11), bits(70-i), bits(11),
                                i+1, 0, bits(-10000), bits(20000)))
            self.assertEqual(cpu.get(addr + 128, 4), 1001+i if query else 0)
            self.assertEqual(cpu.get(addr + 132, 4), bits(i+1.25) if query else 0)
        self.assertEqual(cpu.matrix_outputs, matrices)
        self.assertEqual(cpu.copies, copies)
        self.assertEqual(cpu.notifications, notices)
        self.assertEqual(cpu.queries, queries)
