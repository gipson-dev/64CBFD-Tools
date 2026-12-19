"""Check random draws, floor sampling and primary and secondary effect descriptors."""
import struct
import unittest
from itertools import product
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests.test_game_two_vector_trace_match import EffectOracle, bits

ENTRY, ORIGIN, OBJECT = 0x1518B2A8, 0x80030000, 0x80040000
RAND, UNIT, SIN, FLOOR, SPAWN = 0x150ADA20, 0x150ADA68, 0x151423D8, 0x15046C80, 0x15132A4C
CONSTANTS = struct.pack(">5f", 99999.9, 0.4, -1.3, 0.3, 0.1)


def single(value):
    return struct.unpack(">f", struct.pack(">f", value))[0]


def reference(count, seed, hits, fails, radius, size):
    events = []

    def draw(kind, arg=0):
        n = len(events) + seed
        value = {RAND: 0x12fc + n, UNIT: (n % 9) / 8, SIN: ((arg >> 5) - 4) / 4}[kind]
        events.append((kind, arg, value))
        return value

    def scatter(center, child):
        angle = draw(RAND) & 255
        distance = draw(UNIT) * (size * 16 if child else radius)
        scale = single(single(draw(UNIT) * single(0.3)) + single(0.1)) if child else size
        rotation = [draw(UNIT)*360 for _ in range(3)]
        x = center[0] + draw(SIN, angle)*distance
        y = center[1] + (draw(UNIT)*25 if child else radius - draw(UNIT)*2*radius)
        z = center[2] - draw(SIN, (angle-64) & 255)*distance
        spin = [25 - draw(UNIT)*50 for _ in range(2)]
        return (scale, 0.4, scale, scale, *rotation, 1, 1, 1, x, y, z, 0, 0, 0, *spin, 0, -1.3)

    for i in range(count):
        values = scatter((12, -3, 8), False)
        height = i + 4.5
        hit = (hits >> i) & 1
        events.append((FLOOR, values[10:13], hit))
        if hit:
            events.append((SPAWN, (2, values, height), not (fails & 1)))
            children = (draw(RAND) & 3) + 1
            x, y, z = values[10:13]
            for _ in range(children):
                values = scatter((x, y+size*16, z), True)
                events.append((SPAWN, (3, values, height), not (fails & 2)))
    return events


class ScatterOracle(EffectOracle):
    def record_call(self, target):
        n = {RAND: 0, UNIT: 0, SIN: 1, FLOOR: 4, SPAWN: 6}[target]
        self.calls.append((target, tuple(self.arguments(n))))

    def hook(self, target):
        _, args = self.calls[-1]
        kind, data, value = self.expected_calls[len(self.calls)-1]
        assert kind == target
        if target == SIN:
            assert args == (data,)
        if target in (UNIT, SIN):
            self.f[0] = bits(value)
        elif target == RAND:
            self.r[2] = value
        elif target == FLOOR:
            p, mask, limit, out = args
            assert (mask, limit) == (0, bits(-10000))
            assert [self.get(p+4*i, 4) for i in range(3)] == list(map(bits, data))
            if not self.samples:
                assert self.get(out, 4) == bits(99999.9)
                assert all(self.get(out+k, n) == 0 for k, n in ((24, 4), (28, 1), (29, 1), (32, 4)))
            self.put(out, bits(self.samples+4.5), 4)
            self.samples += 1
            self.r[2] = value
        else:
            mode, fields, height = data
            p = args[0]
            assert args[1:] == (3, 255, 4, 231, 0)
            assert [self.get(p+4*i, 4) for i in range(20)] == list(map(bits, fields))
            for offset, width, expected in (
                (80, 4, 0x9e8), (84, 2, 300), (86, 2, 0xabcd), (88, 1, 0),
                (92, 4, 0), (96, 1, 255), (97, 1, 1), (98, 1, mode), (106, 1, 2),
                (108, 4, 0), (112, 1, 0), (114, 2, 1), (116, 2, 255),
            ):
                assert self.get(p+offset, width) == expected
            assert not any(self.get(p+i, 1) for i in range(99, 105))
            obj = OBJECT + 512*len(self.results)
            self.results.append((obj, bits(height) if value else 0xa5a5a5a5))
            self.r[2] = obj if value else 0


def fixtures():
    return product((-1, 0, 1, 2), range(4), (0, 1, 2, 3), range(4), (0, 8), (0.5, 2))


def simulate(words, count, seed, hits, fails, radius, size, null=False):
    memory = dict(enumerate(CONSTANTS, 0x800a73e0))
    memory.update(enumerate(struct.pack(">3f", 12, -3, 8), ORIGIN))
    for i in range(10):
        memory.update(dict.fromkeys(range(OBJECT+512*i+368, OBJECT+512*i+372), 0xa5))
    args = (0 if null else ORIGIN, bits(radius), bits(size), count & 0xffffffff, 0xabcd, 255, 231)
    cpu = ScatterOracle(words, memory, phase=0, entry=ENTRY, arguments=args)
    cpu.memory.update(dict.fromkeys(range(cpu.r[29]-512, cpu.r[29]+16), 0xa5))
    cpu.expected_calls = reference(0 if null else count, seed, hits, fails, radius, size)
    cpu.samples, cpu.results = 0, []
    cpu.run()
    assert len(cpu.calls) == len(cpu.expected_calls)
    for obj, expected in cpu.results:
        assert cpu.get(obj+368, 4) == expected
    return cpu


class ScatterTests(unittest.TestCase):
    def test_scatter(self):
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

        self.assertEqual(read(0x800A73E0, 20), CONSTANTS)
        self.assertEqual(rom[0x24BEA0:0x24BEB4], CONSTANTS)
        # The second retail caller, func_150265CC, is still a separate stub.
        call = struct.pack(">I", 0x0D462CAA)
        self.assertEqual(rom[0x56DB4:0x56DB8], call)
        self.assertEqual(rom[0x1B8740:0x1B8744], call)
        self.assertEqual(read(0x1518B264, 68), rom[0x1B8714:0x1B8758])
        code = read(ENTRY, 1032)
        self.assertEqual(code, rom[0x1B8758:0x1B8B60])
        words = struct.unpack_from(">257I", code)
        visited = set(simulate(words, 2, 1, 3, 0, 8, 2, True).visits)
        for case in fixtures():
            with self.subTest(case=case):
                visited.update(simulate(words, *case).visits)
        self.assertEqual(visited, set(range(ENTRY, ENTRY+1028, 4)))
