"""Check twin trail attachment, light visibility, pulse and collision behavior."""
import math
import struct
import unittest
from itertools import product
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests.test_game_two_vector_trace_match import EffectOracle, bits

ENTRY = 0x150EF38C
EFFECT, SOURCE, LIGHT, STATE, MATRIX, TARGET = [0x80020000 + 4096*i for i in range(6)]
ACTORS = 0x800CC2D0
TRANSFORM, NORMALIZE, TRACE = 0x15143134, 0x15145128, 0x15081690
WRAP, SINE, COLOR, EVENT = 0x15144B68, 0x15047D60, 0x1502EA98, 0x1505D024
START = (-12.5, 3.75, 20.5)


def floating(value):
    return struct.unpack('>f', struct.pack('>I', value))[0]


class TrailOracle(EffectOracle):
    def record_call(self, target):
        if target in (WRAP, SINE):
            args = (self.f[12],)
        else:
            count = {TRANSFORM: 3, NORMALIZE: 4, TRACE: 15, COLOR: 7, EVENT: 4}[target]
            args = tuple(self.arguments(count))
        self.calls.append((target, args))

    def hook(self, target):
        _, args = self.calls[-1]
        result = fp = 0
        if target == TRANSFORM:
            assert args == (0x800a15f0 + self.selector*12, EFFECT+52,
                            MATRIX + (22, 26)[self.selector]*64)
            for i, value in enumerate(START):
                self.put(EFFECT+52+4*i, bits(value), 4)
        elif target == NORMALIZE:
            assert args == (EFFECT+320, EFFECT+320, EFFECT+332, EFFECT+336)
            vector = [floating(self.get(args[0]+4*i, 4)) for i in range(3)]
            assert vector == ([0, 0, 0] if self.mode == 7 else [3, 4, 0])
            if self.mode != 7:
                result = 1
                for i, value in enumerate(vector):
                    self.put(args[0]+4*i, bits(value/5), 4)
                self.put(args[2], bits(5), 4)
                self.put(args[3], bits(0.2), 4)
        elif target == WRAP:
            fp = args[0]
        elif target == SINE:
            fp = bits(math.sin(floating(args[0])))
        elif target == TRACE:
            assert args[:7] == (self.owner, *map(bits, (*START, 0.6, 0.8, 0)))
            assert args[8:] == (bits(5), 1, 0, 1, 4, 0, 0)
            self.put(args[7], TARGET if self.hit >= 2 else 0, 4)
            self.put(args[7]+89, self.hit, 1)
        elif target == COLOR:
            assert args == (TARGET, 255, 0, 0, 144, 0, 1)
        else:
            assert target == EVENT and args == (TARGET, 0xa0038, 0, self.slot)
        for reg in (*range(2, 16), 24, 25):
            self.r[reg] = 0xdead0000 + reg
        self.r[2] = result
        self.f[:20] = [0x7fc00000]*20
        self.f[0] = fp


def simulate(words, mode, selector, light, hit, slot, delta):
    owner = ACTORS + slot*812
    mem = {}
    for base, size in ((EFFECT, 340), (SOURCE, 64), (owner, 812), (LIGHT, 24), (STATE, 48)):
        mem.update(dict.fromkeys(range(base, base+size), 0xa5))

    def put(address, value, size=4):
        mem.update(enumerate(value.to_bytes(size, 'big'), address))

    put(owner, int(mode != 1))
    put(owner+4, 255 if mode == 2 else 12, 1)
    put(owner+59, 99 if mode == 0 else 42, 1)
    put(owner+148, (64 >> selector) if mode == 5 else 0)
    put(owner+468, 0 if mode == 6 else MATRIX)
    put(SOURCE, int(mode != 4))
    put(SOURCE+59, 9 if mode == 3 else 18, 1)
    for i, start in enumerate(START):
        put(SOURCE+20+4*i, bits(start + (0 if mode == 7 else (3, 4, 0)[i])))
    put(EFFECT+272, owner)
    put(EFFECT+276, 42, 1)
    put(EFFECT+280, SOURCE)
    put(EFFECT+284, 18, 1)
    put(EFFECT+285, selector, 1)
    put(EFFECT+288, bits(0.25))
    put(EFFECT+292, bits(-0.5))
    put(EFFECT+316, LIGHT if light else 0)
    put(LIGHT+20, STATE)
    put(0x800a1638, 0x161a0000)
    put(0x800a163c, 0x40200000)
    put(0x800a181c, 0x3e23d70b)
    put(0x800a1820, 0x3e23d70b)
    put(0x800be9a4, bits(delta))
    cpu = TrailOracle(words, mem, phase=8*selector, entry=ENTRY, arguments=(EFFECT,))
    cpu.memory.update(dict.fromkeys(range(cpu.r[29]-512, cpu.r[29]+16), 0xa5))
    cpu.mode, cpu.selector, cpu.hit, cpu.slot, cpu.owner = mode, selector, hit, slot, owner
    cpu.run()
    assert cpu.control == 0
    cpu.result = (cpu.r[2], *(cpu.get(EFFECT+off, n) for off, n in
                  ((44, 4), (92, 1), (288, 4), (292, 4), (296, 1))),
                  *(cpu.get(EFFECT+off, 4) for off in (*range(52, 76, 4), *range(320, 340, 4))),
                  *(cpu.get(STATE+off, n) for off, n in ((9, 1), (14, 2), (16, 2), (18, 2))))
    calls = [target for target, _ in cpu.calls]
    expected = []
    if mode >= 6:
        if mode != 6:
            expected += [TRANSFORM, NORMALIZE]
        expected += [WRAP, SINE, WRAP, SINE]
        if mode == 8:
            expected += [TRACE]
            if hit >= 2:
                expected += [COLOR, EVENT]
    assert calls == expected
    assert cpu.r[2] == int(mode >= 6)
    assert cpu.get(EFFECT+296, 1) == (0xa4 if mode in (6, 7) else 0xa5)
    assert cpu.get(STATE+9, 1) == (int(mode != 8) if light and mode >= 6 else 0xa5)
    if light and mode == 8:
        assert cpu.result[-3:] == (65524, 3, 20)
    return cpu


def fixtures():
    return product(range(9), (0, 1), (0, 1), (0, 1, 2, 255), (0, 7, 25), (0.0, 1.0, 2.0))



class TwinTrailTests(unittest.TestCase):
    def test_production_callback(self):
        root = Path(__file__).resolve().parents[2] / "conker"
        image = root / "build/conker.us.elf"
        binary = root / "conker.us.bin"
        if not image.exists() or not binary.exists():
            self.skipTest("Requires local production ELF and retail image")
        elf = image.read_bytes()
        start = elf_slot_offset(elf, ENTRY, 1016)
        code = elf[start:start+1016]
        self.assertEqual(code, binary.read_bytes()[0x11C83C:0x11CC34])
        for address, value in ((0x80089D2C, ENTRY), (0x800A1638, 0x161A0000), (0x800A163C, 0x40200000),
                               (0x800A181C, 0x3E23D70B), (0x800A1820, 0x3E23D70B)):
            offset = elf_slot_offset(elf, address, 4)
            self.assertEqual(struct.unpack_from(">I", elf, offset)[0], value)
        words = struct.unpack(">254I", code)
        visited = set()
        for case in fixtures():
            with self.subTest(case=case):
                visited.update(simulate(words, *case).visits)
        self.assertEqual({i for i in range(254) if ENTRY + i * 4 not in visited}, {21, 30, 40, *range(142, 160), 242})
