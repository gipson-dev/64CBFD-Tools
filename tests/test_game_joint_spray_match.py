"""Exercise the joint spray callback and check its two particle formats."""
import struct
import unittest
from itertools import product
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests.test_game_two_vector_trace_match import EffectOracle, bits

ENTRY, OWNER, ACTOR, MODEL = 0x150AE790, 0x80030000, 0x80031000, 0x80032000
JOINT, RAND, SIN, UNIT = 0x15142314, 0x150ADA20, 0x151423D8, 0x150ADA68
SPRAY, FINAL = 0x15147DA0, 0x15167D84
CONSTANTS = struct.pack(">5f", 18.8, 2.3, 2.9, 0.1, 0.7)


def single(x):
    return struct.unpack(">f", struct.pack(">f", x))[0]


def reference(seed, opacity):
    calls = [(JOINT, (), 0)]

    def draw(kind, arg=0):
        n = len(calls) + seed
        value = {RAND: (0x80000000 + n*113) & 0xffffffff,
                 SIN: ((arg >> 5) - 4)/4, UNIT: n % 9 / 8}[kind]
        calls.append((kind, (arg,) if kind == SIN else (), value))
        return value

    for _ in range(draw(RAND) % 9 + 12):
        yaw, pitch = draw(RAND) & 255, draw(RAND) % 51
        ys, yc = draw(SIN, yaw), draw(SIN, (yaw-64) & 255)
        ps, pc = draw(SIN, pitch), draw(SIN, (pitch-64) & 255)
        speed = single(draw(UNIT)*0.5 + single(18.8))
        lifetime = (draw(RAND) & 15) + 35
        first = single(single(draw(UNIT)*single(2.3)) + single(2.9))
        second = single(single(draw(UNIT)*single(0.1)) + single(0.7))
        horizontal = single(speed*ps)
        fields = (first, horizontal*yc, -speed*pc, horizontal*ys, second, 1.25)
        calls.append((SPRAY, (lifetime, *map(bits, fields), 255-((opacity >> 5) & 3)*64), 0))
    divisor = draw(UNIT) + 2.5
    extent = draw(UNIT)*200 + 600
    calls.append((FINAL, (int(extent/divisor), int(extent)), 0))
    return calls


class SprayOracle(EffectOracle):
    def execute(self, word):
        if word >> 21 == 0x230 and word & 63 == 7:
            self.f[word >> 6 & 31] = self.f[word >> 11 & 31] ^ 0x80000000
        elif word >> 26 == 0 and word & 63 == 27:
            self.remainder = self.r[word >> 21 & 31] % self.r[word >> 16 & 31]
        elif word >> 26 == 0 and word & 63 == 16:
            self.r[word >> 11 & 31] = self.remainder
        else:
            super().execute(word)

    def record_call(self, target):
        count = {JOINT: 3, RAND: 0, SIN: 1, UNIT: 0, SPRAY: 15, FINAL: 6}
        self.calls.append((target, tuple(self.arguments(count[target]))))

    def hook(self, target):
        _, args = self.calls[-1]
        kind, data, value = self.expected_calls[len(self.calls)-1]
        assert target == kind
        if target == JOINT:
            assert args[:2] == (MODEL, 213)
            for i, x in enumerate((-12.75, 4.5, 28.25)):
                self.put(args[2]+4*i, bits(x), 4)
        elif target == RAND:
            self.r[2] = value
        elif target in (SIN, UNIT):
            assert args == data
            self.f[0] = bits(value)
        elif target == SPRAY:
            req, payload, render = args[0], args[1], args[11]
            assert req == self.calls[0][1][2]
            assert args[2:11] == (0, 1, 2, 0, 0, 0, 0, 0, 0)
            assert args[12:] == (0, 231, 129)
            assert [self.get(req+k, n) for k, n in ((12, 2), (14, 2), (16, 4), (21, 1))] == [data[0], 1, 1, 4]
            assert tuple(self.get(payload+4*i, 4) for i in range(6)) == data[1:7]
            assert self.get(payload+24, 4) == 0x080000ff | data[7] << 8
            assert [self.get(render+i*4, 4) for i in range(7)] == [0, 1, 0x160600, 3, 16, 128, 32]
            assert self.get(render+28, 2) == 9
            self.r[2] = 0
        else:
            assert args[1:] == (0, 0, 0xffffffff, 231, 129)
            p = args[0]
            for offset, size, expected in (
                (0, 4, 0x80080000), (4, 4, data[0]), (16, 2, 65524), (18, 2, 4),
                (20, 2, 28), (26, 2, data[1]), (31, 1, 11), (40, 2, 100), (44, 4, 0xffffffff),
            ):
                assert self.get(p+offset, size) == expected
            for start, end in ((8, 16), (22, 26), (28, 31), (32, 40), (42, 44), (48, 51), (52, 54)):
                assert not any(self.get(p+i, 1) for i in range(start, end))


def fixtures():
    return product(range(5), range(9), (0, 31, 32, 63, 64, 96, 128, 0xffffffff))


def simulate(words, mode, seed, opacity):
    mem = dict(enumerate(CONSTANTS, 0x8009F774))

    def put(addr, value, n=4):
        mem.update(enumerate(value.to_bytes(n, "big"), addr))

    put(OWNER+40, ACTOR if mode else 0)
    put(OWNER+44, 72 if mode == 3 else 71, 1)
    put(OWNER+45, 213, 1)
    put(OWNER+12, 231, 1)
    put(OWNER+1, 129, 1)
    put(ACTOR, 0 if mode == 1 else 1)
    put(ACTOR+0x1d4, 0 if mode == 2 else MODEL)
    put(ACTOR+59, 71, 1)
    put(ACTOR+384, bits(1.25))
    put(ACTOR+388, opacity)
    put(0x8008CB14, 0x80080000)
    cpu = SprayOracle(words, mem, phase=0, entry=ENTRY, arguments=(OWNER,))
    cpu.memory.update(dict.fromkeys(range(cpu.r[29]-512, cpu.r[29]+16), 0xa5))
    cpu.expected_calls = reference(seed, opacity) if mode == 4 else []
    cpu.run()
    assert len(cpu.calls) == len(cpu.expected_calls)
    return cpu


class JointSprayTests(unittest.TestCase):
    def test_spray(self):
        root = Path(__file__).resolve().parents[2] / "conker"
        image = root / "build/conker.us.elf"
        binary = root / "conker.us.bin"
        if not image.exists() or not binary.exists():
            self.skipTest("Requires local production ELF and retail image")
        elf = image.read_bytes()
        rom = binary.read_bytes()

        def read(addr, size):
            pos = elf_slot_offset(elf, addr, size)
            return elf[pos:pos+size]

        self.assertEqual(read(0x8008A4C0, 4), struct.pack(">I", ENTRY))
        self.assertEqual(read(0x8009F774, 20), CONSTANTS)
        self.assertEqual(rom[0x244234:0x244248], CONSTANTS)
        code = read(ENTRY, 1036)
        self.assertEqual(code, rom[0xDBC40:0xDC04C])
        words = struct.unpack(">259I", code)
        visited = set()
        for case in fixtures():
            with self.subTest(case=case):
                visited.update(simulate(words, *case).visits)
        # The pitch modulus is 51, so the divide-by-zero trap cannot execute.
        self.assertEqual(set(range(ENTRY, ENTRY+1036, 4)) - visited, {ENTRY+94*4})
