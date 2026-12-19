"""Check mode-8 camera heading selection against retail code."""
import struct
import unittest
from itertools import product
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests.test_game_two_vector_trace_match import EffectOracle, bits

ENTRY, CAM, ACTOR, VIEW = 0x15121C80, 0x80030000, 0x80032000, 0x80033000
RATE, TURN, WRAP = 0x150495B0, 0x15049688, 0x15048758
TAIL = [0x1512A390, 0x15123A54, 0x1512E140]
RAD = struct.unpack(">f", struct.pack(">f", 0.01745329238))[0]
DATA = struct.pack(">6f", RAD, .02, 999, 2.8, 2.2, RAD)


class HeadingOracle(EffectOracle):
    def record_call(self, target):
        self.calls.append((target, tuple(self.arguments(6 if target in (RATE, TURN) else 1))))

    def hook(self, target):
        _, args = self.calls[-1]
        if target in (RATE, TURN):
            self.put(args[0], args[1], 4)
            self.put(args[2], args[3], 4)
        elif target == WRAP:
            assert self.get(args[0], 4) == bits(self.angle)
            self.put(args[0], bits(77), 4)
        else:
            assert args == (CAM,)


def fixtures():
    return product((1, 9, 59, 56, 57, 55, 18, 28), range(4), range(16))


def simulate(words, mode, lock, flags):
    active, focus, snap, blocked = [bool(flags & mask) for mask in (1, 2, 4, 8)]
    mem = dict.fromkeys(range(CAM, CAM+0xA00), 0)
    mem.update(enumerate(DATA, 0x800A3440))

    def put(addr, value, size=4):
        mem.update(enumerate(value.to_bytes(size, "big"), addr))

    put(CAM+0x36C, VIEW)
    put(VIEW, 16 if lock & 2 else 0, 2)
    put(CAM+0x5F0, 16 if lock & 1 else 0)
    put(CAM+0x3D0, ACTOR)
    put(CAM+0x3D4, VIEW)
    put(CAM+0x23E, mode, 1)
    put(CAM+0x23C, int(snap), 1)
    put(CAM+0x698, int(blocked and snap))
    put(CAM+0x600, int(lock == 2), 1)
    put(CAM+0x84, 0x200000 if lock == 1 else 0)
    put(CAM+0x7B4, bits(.5))
    put(CAM+0x37C, bits(33))
    put(ACTOR+0x40, bits(240))
    put(ACTOR+0x7C, 0xC000, 2)
    put(ACTOR+0x2E4, 100 << 16)
    put(VIEW+0x12, 0xE000, 2)
    put(VIEW+0x1B3, int(focus), 1)
    put(VIEW+0x18C, bits(999 if active else 42))
    for i in range(3):
        put(VIEW+0x160+4*i, bits(i+1))
    put(0x800BE616, int(active), 1)
    put(0x800BEA0C, int(blocked), 1)
    cpu = HeadingOracle(words, mem, phase=0, entry=ENTRY, arguments=(CAM, bits(12)))
    cpu.memory.update(dict.fromkeys(range(cpu.r[29]-512, cpu.r[29]+16), 0xA5))
    locked = lock == 3
    special = mode in (59, 56, 57, 55, 18)
    cpu.angle = 318 - 2*(locked and mode != 28) + 45*(special or mode == 9)
    cpu.run()
    direct = not locked and (active or mode in (9, 59)) and focus
    skip = not direct and blocked and snap
    override = not direct and snap and not blocked and not active
    expected = []
    heading = 33
    if direct:
        expected = ([RATE, RATE] if active else []) + [TURN]
        heading, pair = 60, (5, 8)
    elif not skip:
        expected = [WRAP]
        if snap:
            heading = 42 if override else 77
        elif not blocked:
            expected.append(TURN)
            heading = 77
            if locked or lock == 2:
                pair = (4, 6)
            elif special or (mode == 9 and active):
                pair = (2, 6)
            else:
                pair = (1, 2.8) if lock == 1 else (.75, 2.2)
    assert [t for t, _ in cpu.calls] == expected + TAIL
    if TURN in expected:
        args = dict(cpu.calls)[TURN]
        assert args == (CAM+0x37C, bits(heading), CAM+0x7C8, *map(bits, pair), bits(.5))
    assert cpu.get(CAM+0x37C, 4) == bits(heading)
    assert cpu.get(CAM+0x39C, 4) == bits(0 if skip else heading*RAD)
    assert cpu.get(VIEW+0x18C, 4) == bits(999 if active or override else 42)
    for i in range(6):
        assert cpu.get(CAM+0x2F8+i*4, 4) == bits(i % 3 + 1 if override else 0)
    return cpu


class ModeEightHeadingTests(unittest.TestCase):
    def test_heading(self):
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

        self.assertEqual(read(0x800A3440, 24), DATA)
        self.assertEqual(rom[0x247F00:0x247F18], DATA)
        self.assertEqual(rom[0x15590C:0x155914], struct.pack(">II", 0x0C000000 | (ENTRY >> 2 & 0x3FFFFFF), 0x24050000))
        code = read(ENTRY, 1104)
        self.assertEqual(code, rom[0x14F130:0x14F580])
        self.assertEqual(code[-12:], bytes(12))
        words = struct.unpack_from(">273I", code)
        visited = set()
        for case in fixtures():
            with self.subTest(case=case):
                visited.update(simulate(words, *case).visits)
        self.assertGreaterEqual(len(visited), 266)
