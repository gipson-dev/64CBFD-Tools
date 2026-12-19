"""Verify actor surface effects, random call order and both model factories."""
import struct
import unittest
from itertools import product
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests.test_game_two_vector_trace_match import EffectOracle, bits

ENTRY, ACTOR, SELECTORS = 0x1513783C, 0x80030000, 0x80040000
TYPE, POSITION, INIT, CHECK, FLOOR = 0x15134070, 0x1515C244, 0x1504715C, 0x1514672C, 0x15046C80
BURST, PLUME, MARK, DONE = 0x1513A24C, 0x1513A48C, 0x15136698, 0x15145A50
UNIT, RAND, PULSE, PHASE = 0x150ADA68, 0x150ADA20, 0x151B5BF0, 0x151B6010
CONSTANTS = struct.pack(">3f", 0.001, 0.00001, 0.001)
XYZ = (-12.5, 30.0, 5.75)


def scaled(value, factor):
    return bits(value * struct.unpack(">f", struct.pack(">f", factor))[0])


def sequence(mode, category, seed):
    calls = []
    if mode:
        calls.append(TYPE)
    if mode >= 2:
        calls += [POSITION, INIT, CHECK]
    if mode >= 3:
        calls += [FLOOR, BURST]
        if category != 2:
            calls.append(PLUME)
            if mode == 5:
                calls += [UNIT, UNIT, RAND, RAND, RAND, MARK, RAND, UNIT, UNIT, UNIT, UNIT,
                          PULSE if seed & 1 else PHASE]
        calls.append(DONE)
    return calls


def draws(seed):
    return ([(seed+i*3) % 9 / 8 for i in range(6)],
            [0xffffffff-seed, 0x80000000+seed, 55-seed, seed])


class SurfaceOracle(EffectOracle):
    def execute(self, word):
        if word >> 26 == 0 and word & 63 == 27:
            self.remainder = self.r[word >> 21 & 31] % self.r[word >> 16 & 31]
        elif word >> 26 == 0 and word & 63 == 16:
            self.r[word >> 11 & 31] = self.remainder
        else:
            super().execute(word)

    def record_call(self, target):
        count = {TYPE: 1, POSITION: 4, INIT: 2, CHECK: 1, FLOOR: 4, BURST: 11, PLUME: 3,
                 UNIT: 0, RAND: 0, MARK: 11, PULSE: 14, PHASE: 14, DONE: 1}
        args = tuple(self.arguments(count[target]))
        if target == MARK:
            args = (self.f[12], self.f[14], *args[2:])
        self.calls.append((target, args))

    def vector(self, address):
        return tuple(self.get(address+4*i, 4) for i in range(3))

    def hook(self, target):
        _, a = self.calls[-1]
        assert target == self.order[len(self.calls)-1]
        mode, kind, channel, ctx = self.case
        u, r = self.samples
        if target == TYPE:
            assert a == (ACTOR,)
            self.r[2] = 99 if mode == 1 else kind
        elif target == POSITION:
            assert a[0] == ACTOR
            self.pos = a[1]
            for i, x in enumerate(XYZ):
                self.put(a[1]+i*4, bits(x), 4)
            self.put(a[2], bits(7), 4)
            self.put(a[3], bits(9), 4)
        elif target == INIT:
            assert a[1] == ACTOR
            self.ground = a[0]
            self.put(a[0]+28, 1, 1)
        elif target == CHECK:
            self.point = a[0]
            assert self.vector(self.point) == tuple(map(bits, (-12.5, 130, 5.75)))
            self.r[2] = int(mode != 2)
        elif target == FLOOR:
            assert a == (self.point, 0, bits(-370), self.ground)
            self.put(self.ground, bits(-31.25), 4)
            self.put(self.ground+28, 0x80 | int(mode == 5), 1)
            self.r[2] = int(mode >= 4)
        elif target == BURST:
            assert a == (self.pos, SELECTORS+8, 0x800a3c30, 15, bits(5), kind, 73,
                         ACTOR, self.ground, channel, ctx)
            assert self.vector(self.pos) == tuple(map(bits, XYZ))
            assert self.vector(self.point) == tuple(map(bits, XYZ if mode == 3 else (-12.5, -31.25, 5.75)))
        elif target == PLUME:
            assert a == (self.pos, channel, ctx)
        elif target == RAND:
            self.r[2] = next(self.ints)
        elif target == UNIT:
            self.f[0] = bits(next(self.units))
        elif target == MARK:
            assert a == (scaled(u[0]*25+75, 0.001), scaled(u[1]*106+75, 0.00001),
                         r[0] % 101+155, r[1] % 101+100, r[2] % 56+203,
                         self.ground+4, self.point, 1, 1, channel, ctx)
        elif target in (PULSE, PHASE):
            assert self.vector(a[0]) == tuple(map(bits, (-12.5, -21.25, 5.75)))
            assert self.vector(a[1]) == self.vector(a[4]) == (0, 0, 0)
            assert self.vector(a[3]) == tuple(bits(x*360) for x in u[2:5])
            assert a[2] == scaled(u[5]*101+600, 0.001)
            assert a[5:] == (0, 1000, 255, 255, bits(1), 3, 0, channel, ctx)
        else:
            assert target == DONE and a == (ACTOR,)


def fixtures():
    return product(range(6), (0, 4, 17), (0, 2, 3), range(8), (0, 255))


def simulate(words, mode, kind, category, seed, channel):
    mem = dict(enumerate(CONSTANTS, 0x800a481c))
    for address, value in ((ACTOR+0x14c, bits(3)), (ACTOR+0x150, bits(7)),
                           (0x80089a20+kind*4, SELECTORS), (0x800a3f14+kind*4, 17),
                           (0x800a3f64+kind*4, 73)):
        mem.update(enumerate(struct.pack(">I", value), address))
    mem[0x800a3fe6+kind*16] = category
    ctx = 1 if channel else 0x12345678
    cpu = SurfaceOracle(words, mem, phase=0, entry=ENTRY, arguments=(ACTOR if mode else 0, channel, ctx))
    cpu.memory.update(dict.fromkeys(range(cpu.r[29]-512, cpu.r[29]+16), 0xa5))
    cpu.case = mode, kind, channel, ctx
    cpu.order = sequence(mode, category, seed)
    cpu.samples = draws(seed)
    cpu.units, cpu.ints = map(iter, cpu.samples)
    cpu.run()
    assert len(cpu.calls) == len(cpu.order)
    return cpu


class ActorSurfaceTests(unittest.TestCase):
    def test_effects(self):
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

        self.assertEqual(read(0x800A481C, 12), CONSTANTS)
        self.assertEqual(rom[0x2492DC:0x2492E8], CONSTANTS)
        for offset in (0x880E8, 0x882BC):
            self.assertEqual(rom[offset:offset+4], struct.pack(">I", 0x0D44DE0F))
        code = read(ENTRY, 1064)
        self.assertEqual(code, rom[0x164CEC:0x165114])
        words = struct.unpack(">266I", code)
        visited = set()
        for case in fixtures():
            with self.subTest(case=case):
                visited.update(simulate(words, *case).visits)
        # Both divide-by-zero traps guard division by the constant 101.
        self.assertEqual(set(range(ENTRY, ENTRY+1064, 4)) - visited,
                         {ENTRY+166*4, ENTRY+170*4})
