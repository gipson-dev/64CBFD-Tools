"""Check the unguarded particle emitter against the installed US image."""
import csv
import struct
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests.test_game_actor_triangle_transform_match import TriangleOracle

ROOT = Path(__file__).resolve().parents[2] / 'conker'
ENTRY = 0x150B19E0
ACTOR = 0x80022000


def bits(value):
    return struct.unpack('>I', struct.pack('>f', value))[0]


class ParticleOracle(TriangleOracle):
    packet = None

    def record_call(self, target):
        self.calls.append(target)

    def hook(self, target):
        if target == 0x150ADA20:
            self.r[2] = next(self.random_words)
        elif target in (0x150489B0, 0x15048A40):
            self.f[0] = bits(0.5 if target == 0x150489B0 else -0.25)
        elif target == 0x1510F8D8:
            self.r[2] = 0x12345678
        elif target == 0x15167D84:
            self.packet = self.r[4]
            self.dispatch = self.arguments(6)[1:]
        elif target not in (0x150562FC, 0x15059140, 0x150597FC, 0x1505E650,
                            0x1502178C, 0x1510F800):
            raise AssertionError(hex(target))

    def execute(self, word):
        op, rs, rt = word >> 26, word >> 21 & 31, word >> 16 & 31
        fn = word & 63
        if op == 0 and fn in (26, 27):
            # Both signed divisions here use a zero-extended byte shifted by 12.
            assert fn == 27 or self.r[rs] < 0x80000000
            self.lo, self.hi = divmod(self.r[rs], self.r[rt])
        elif op == 0 and fn in (16, 18):
            self.r[word >> 11 & 31] = self.hi if fn == 16 else self.lo
        elif op == 17 and rs == 16 and fn == 7:
            self.f[word >> 6 & 31] = self.f[word >> 11 & 31] ^ 0x80000000
        else:
            super().execute(word)


class ParticleEmitterTests(unittest.TestCase):
    def test_no_word_guards(self):
        path = ROOT / 'retail_word_patches.us.csv'
        if not path.exists():
            self.skipTest('Requires the decomp checkout')
        with path.open(newline='') as stream:
            self.assertFalse(any(r['function'] == 'func_150B19E0' for r in csv.DictReader(stream)))

    def test_emission_boundaries(self):
        image = ROOT / 'build/conker.us.elf'
        binary = ROOT / 'conker.us.bin'
        if not image.exists() or not binary.exists():
            self.skipTest('Requires the private US binary and production build')
        elf = image.read_bytes()
        start = elf_slot_offset(elf, ENTRY, 976)
        code = elf[start:start + 976]
        self.assertEqual(code, binary.read_bytes()[0xDEE90:0xDF260])
        slot = elf_slot_offset(elf, 0x8008603C, 4)
        self.assertEqual(struct.unpack_from('>I', elf, slot)[0], ENTRY)
        for selector in (0, 1):
            for speed in (1.0, 1.25):
                for tick in (8, 9):
                    for roll in (0, 39, 40, 255):
                        self.check_case(code, selector, speed, tick, roll)

    def check_case(self, code, selector, speed, tick, roll):
        memory = dict.fromkeys(range(ACTOR, ACTOR + 812), 0)
        for address, value in ((0x8009F8CC, bits(0.2)), (0x800CC2E4, bits(10)),
                               (0x800CC2EC, bits(-3)), (0x800B89D0, 0), (0x800CC250, 0),
                               (0x8008CAE0, 42), (0x800CC30C, bits(2)), (0x800CC346, 0)):
            memory.update(enumerate(value.to_bytes(4, 'big'), address))
        cpu = ParticleOracle(struct.unpack('>244I', code), memory, entry=ENTRY, arguments=(ACTOR,))
        cpu.memory.update(dict.fromkeys(range(cpu.r[29] - 256, cpu.r[29] + 16), 0xa5))
        cpu.random_words = iter((0xff00 | roll, 39, 20, 255))
        for offset, value, size in ((0x13d, selector, 1), (0x3c, bits(speed), 4),
                                    (0x21c, tick, 2), (0x14c, bits(2), 4), (0x25c, 0x41, 4)):
            cpu.put(ACTOR + offset, value, size)
        cpu.run()
        self.assertEqual(cpu.get(ACTOR + 0xf8, 4), 0x84 if speed > 1 else 0x80)
        self.assertEqual(cpu.get(ACTOR + 0x25c, 4), 1)
        self.assertEqual(cpu.get(ACTOR + 0x2c, 4), bits(10))
        self.assertEqual(cpu.get(ACTOR + 0x34, 4), bits(-3))
        self.assertEqual(cpu.get(ACTOR + 0xb8, 4), bits(-4 if selector and tick >= 9 else 0))
        emit = bool(selector and roll < 40)
        self.assertEqual(cpu.calls.count(0x150ADA20), 4 if emit else selector)
        self.assertEqual(cpu.packet is not None, emit)
        if emit:
            self.assertEqual(list(cpu.dispatch), [0, 0, 0xffffffff, 255, 0])
            self.assertEqual(cpu.get(cpu.packet + 4, 4), 0x12345678)
            self.assertEqual([cpu.get(cpu.packet + k, 2) for k in (16, 18, 20, 22, 24, 26)],
                             [39, 0, (-19) & 65535, 64, 32, (-30) & 65535])
            self.assertEqual(cpu.get(cpu.packet + 36, 2), 408)
            self.assertEqual(cpu.get(cpu.packet + 38, 2), 162)
            self.assertEqual(cpu.get(cpu.packet + 44, 4), 0xffff00ff)
