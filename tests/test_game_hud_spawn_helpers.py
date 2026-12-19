"""Run the retail HUD sprite update with the original RNG and wave routines."""
from pathlib import Path
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests.test_game_actor_triangle_transform_match import TriangleOracle
from tools.tests.test_game_random_selector_outputs_match import next_seed

HUD, RANDOM, WAVE, SINE = 0x1508F9F4, 0x150ADA20, 0x15048A40, 0x150489B0
TABLE, SEED, ROWS = 0x8009A220, 0x800885B0, 0x800D2460
MASK64 = (1 << 64) - 1


class HudMachine(TriangleOracle):
    def record_call(self, target):
        self.calls.append((target, None if target == RANDOM else self.r[4]))

    def hook(self, target):
        raise AssertionError(f"Unexpected external call {target:#x}")

    def execute(self, word):
        op, rs, rt = word >> 26, word >> 21 & 31, word >> 16 & 31
        rd, shift, fn = word >> 11 & 31, word >> 6 & 31, word & 63
        x, y = self.r[rs], self.r[rt]
        # The parent interpreter narrows registers to 32 bits. Keep the
        # full seed through the RNG's doubleword operations and final SD.
        if op in (55, 63):
            address = (x + ((word & 65535) ^ 32768) - 32768) & 0xFFFFFFFF
            assert address == SEED
            if op == 55:
                self.r[rt] = self.get(address, 8)
            else:
                self.put(address, y, 8)
        elif op == 0 and fn in (56, 58, 60, 62, 63):
            v = y & MASK64
            if fn in (56, 60):
                v <<= shift + (32 if fn == 60 else 0)
            elif fn in (58, 62):
                v >>= shift + (32 if fn == 62 else 0)
            else:
                v = (v if v < 1 << 63 else v - (1 << 64)) >> (shift + 32)
            self.r[rd] = v & (0xFFFFFFFF if fn == 63 else MASK64)
        elif word in (0x00C53025, 0x00C43026, 0x00862026):
            self.r[rd] = x | y if fn == 37 else x ^ y
        elif word == 0x3C018009:
            self.r[1] = 0x80090000
        elif word == 0x30840FFF:
            self.r[rt] = x & 4095
        elif op == 17 and rs == 16 and fn == 7:
            self.f[shift] = self.f[rd] ^ 0x80000000
        elif op == 0 and fn in (25, 26):
            # The only DIV here has an unsigned timer and positive divisor.
            self.lo = (x * y if fn == 25 else x // y) & 0xFFFFFFFF
        elif op == 0 and fn == 18:
            self.r[rd] = self.lo
        else:
            super().execute(word)
        self.r[0] = 0


class HudHelperTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[2] / 'conker'
        rom = (root / 'conker.us.bin').read_bytes()
        elf = (root / 'build/conker.us.elf').read_bytes()
        offset = elf_slot_offset(elf, TABLE, 260)
        cls.table = elf[offset:offset + 260]
        assert cls.table in rom
        cls.helpers = {}
        for addr, count in ((RANDOM, 18), (WAVE, 12), (SINE, 36), (HUD, 209)):
            start = addr - 0x15000000 + 0x2D4B0
            data = rom[start:start + 4 * count]
            words = struct.unpack(f'>{count}I', data)
            if addr == HUD:
                cls.retail = words
                offset = elf_slot_offset(elf, HUD, len(data))
                cls.installed = struct.unpack('>209I', elf[offset:offset + len(data)])
            else:
                offset = elf_slot_offset(elf, addr, len(data))
                assert elf[offset:offset + len(data)] == data
                cls.helpers.update({addr + i * 4: w for i, w in enumerate(words)})

    def simulate(self, words, seed, flag, phase=0, rows=None):
        memory = dict(enumerate(self.table, TABLE))
        memory.update(dict(enumerate(seed.to_bytes(8, 'big'), SEED)))
        memory.update(dict.fromkeys(range(ROWS, ROWS + 100), 0))
        memory.update(dict(enumerate(struct.pack('>I', 1), 0x800BE9E4)))
        memory[0x800CC37D] = 1
        memory.update(dict(enumerate(struct.pack('>H', 240), 0x800CC382)))
        if rows is not None:
            memory.update(dict(enumerate(rows, ROWS)))
        machine = HudMachine(words, memory, phase=phase, entry=HUD, arguments=(),
                             connected=self.helpers)
        sp = machine.r[29]
        machine.memory.update(dict.fromkeys(range(sp - 256, sp), 0))
        machine.memory.update(dict(enumerate(flag.to_bytes(4, 'big'), sp - 12)))
        return machine.run()

    def test_installed_update(self):
        self.assertEqual(self.installed, self.retail)
        # Idle, growing, rising, expired, cleanup and unknown state.
        rows = b''.join(struct.pack('>6h4B', 252, 96, 250, 1600, 1280, timer,
                                    31, kind, 253, 250)
                        for kind, timer in ((0, 0), (1, 10), (2, 5), (2, 1),
                                            (3, 0), (4, 0)))
        for flag in (0, 1, 0x800BE9D0, 0xFFFFFFFF):
            for phase in (0, 8):
                m = self.simulate(self.installed, 1, flag, phase, rows)
                self.assertEqual([m.get(ROWS + i * 16 + 13, 1) for i in range(6)],
                                 [int(bool(flag)), 2, 2, 3, 0, 4])
                self.assertEqual(m.get(ROWS + 16 + 6, 2), 0x666)
                self.assertEqual(m.get(ROWS + 32 + 2, 2), 94)
                self.assertEqual(m.get(ROWS + 32 + 6, 2), 1625)
                self.assertEqual(m.get(ROWS + 32 + 14, 2), 0x0204)
                self.assertEqual(m.get(ROWS + 48 + 10, 2), 6)
                self.assertEqual(m.get(SEED, 8), next_seed(1) if flag else 1)

    def test_one_spawn_per_frame(self):
        # Bits 1..8 of these seeds drive every possible low-byte phase.
        angles = set()
        for n in range(256):
            seed = 0xFEDCBA9800000001 | (n << 1)
            expected = next_seed(seed)
            angle = expected & 255
            angles.add(angle)
            m = self.simulate(self.retail, seed, 0x800BE9D0, (n & 1) * 8)
            self.assertEqual(m.calls, [(RANDOM, None), (WAVE, angle),
                                       (SINE, (angle - 64) & 255)])
            self.assertEqual(m.get(SEED, 8), expected)
            index = (angle - 64) & 255
            distance = min(index, 256 - index)
            sample = struct.unpack_from('>f', self.table, 4 * min(distance, 128 - distance))[0]
            wave = -sample if 65 <= index <= 192 else sample
            scaled = struct.unpack('>f', struct.pack('>f', wave * 1280))[0]
            self.assertEqual(m.get(ROWS + 4, 2), 252 - (int(scaled) >> 8))
            self.assertEqual(m.get(ROWS + 96, 4), 10)
            self.assertEqual(m.get(ROWS + 10, 2), 45)
            self.assertEqual(m.get(ROWS + 13, 1), 1)
            self.assertEqual(m.get(ROWS + 14, 1), angle)
            self.assertEqual(m.get(ROWS + 16, 80), 0)
        self.assertEqual(len(angles), 256)

    def test_zero_flag_preserves_seed(self):
        seed = 0xFFFF0000FFFF0001
        m = self.simulate(self.retail, seed, 0)
        self.assertEqual(m.calls, [])
        self.assertEqual(m.get(SEED, 8), seed)
        self.assertEqual(m.get(ROWS, 100), 0)
