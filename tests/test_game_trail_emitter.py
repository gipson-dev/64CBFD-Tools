"""Verify child chain updates, emission and expiry with controlled effect helpers."""

import itertools
import struct
import unittest
from pathlib import Path

ENTRY = 0x150C0C38
A, S, V, T, B = 0x110000, 0x111000, 0x112000, 0x113000, 0x114000
P = struct.pack


def bits(x):
    return struct.unpack(">I", P(">f", x))[0]


def cases():
    return itertools.product(range(8), range(6), range(4), range(4))


def model(case):
    flags, mode, level, success = case
    bad = not flags & 2 and mode in (1, 2)
    y = 5 if flags & 2 else 9
    timer = (0 if level & 1 else 3) - (2 if flags & 1 else 0)
    remove = bad or timer < 0
    count = 0.5
    head = 0
    free = -1 if level == 0 else 1
    links = [-1, 2, -1]
    actors = [B, 0, 0]
    draws = []
    if not bad and mode not in (3, 4) and (not flags & 4 or mode != 5):
        count += [4, 0.5, 1.75, 3.5][level]
        while count > 1:
            if free != -1:
                j = len(draws)
                draws.append(j)
                if success >> j & 1:
                    actors[free] = B + 256 * (j + 1)
                    prev = free
                    free = links[prev]
                    links[prev] = head
                    head = prev
            count -= 1
    return bad, y, timer, remove, count, head, free, links, actors, len(draws)


def randoms(j):
    return [0xFFFFFFC1 + j, 0xFFFFFFF1 + j, j & 1, 1 - (j & 1), 0xFFFFFFFA + j]


class TrailEmitterTest(unittest.TestCase):
    def test_emission(self):
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

        try:
            from unicorn import (
                UC_ARCH_MIPS,
                UC_HOOK_CODE,
                UC_MODE_BIG_ENDIAN,
                UC_MODE_MIPS32,
                Uc,
            )
            from unicorn.mips_const import (
                UC_MIPS_REG_A0,
                UC_MIPS_REG_F0,
                UC_MIPS_REG_PC,
                UC_MIPS_REG_RA,
                UC_MIPS_REG_SP,
            )
        except ImportError:
            self.skipTest("Requires Unicorn")
        root = Path(__file__).resolve().parents[2] / "conker"
        if (
            not (root / "build/conker.us.elf").exists()
            or not (root / "conker.us.bin").exists()
        ):
            self.skipTest("Requires local build and retail image")
        elf = (root / "build/conker.us.elf").read_bytes()
        off = elf_slot_offset(elf, ENTRY, 1376)
        code = elf[off : off + 1376]
        self.assertEqual(code, (root / "conker.us.bin").read_bytes()[0xEE0E8:0xEE648])
        c = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        c.mem_map(0, 0x200000)
        c.mem_map(0x15000000, 0x200000)
        c.mem_write(ENTRY, code)
        from unicorn.mips_const import UC_MIPS_REG_V0

        c.mem_map(0x10022000, 4096)

        def put(addr, fmt, *args):
            c.mem_write(addr, P(">" + fmt, *args))

        def hook(cpu, pc, size, user):
            a, b, d, e = [cpu.reg_read(UC_MIPS_REG_A0 + i) for i in range(4)]
            calls.append(pc)
            if pc == 0x10022EC0:
                copies.append(
                    (a, b if d == 12 else int.from_bytes(cpu.mem_read(b, 4), "big"), d)
                )
                cpu.mem_write(a, bytes(cpu.mem_read(b, d)))
            elif pc == 0x150ADA20:
                cpu.reg_write(UC_MIPS_REG_V0, next(draw))
            elif pc == 0x150ADA68:
                cpu.reg_write(UC_MIPS_REG_F0, bits(next(samples)))
            elif pc == 0x151423D8:
                angles.append(a)
                cpu.reg_write(UC_MIPS_REG_F0, bits(0.5 if len(angles) % 2 else -0.25))
            elif pc == 0x15130280:
                self.assertEqual((b, d, e), (1, 0, 4))
                self.assertEqual(
                    cpu.mem_read(cpu.reg_read(UC_MIPS_REG_SP) + 16, 8), P(">II", 17, 23)
                )
                data = bytes(cpu.mem_read(a, 112))
                j = len(descs)
                descs.append(data[:92] + data[96:102])
                cpu.reg_write(
                    UC_MIPS_REG_V0, B + 256 * (j + 1) if success >> j & 1 else 0
                )
            else:
                self.assertEqual(a, A)
            cpu.reg_write(UC_MIPS_REG_PC, cpu.reg_read(UC_MIPS_REG_RA))

        for pc in (
            0x10022EC0,
            0x150ADA20,
            0x150ADA68,
            0x151423D8,
            0x15130280,
            0x1516972C,
        ):
            c.hook_add(UC_HOOK_CODE, hook, begin=pc, end=pc)
        put(0xBE9A4, "f", 1)
        put(0xBE9E4, "i", 2)
        put(0xA01C0, "f", 0.75)
        put(V, "3f", 10, 70, -6)
        for case in cases():
            flags, mode, level, success = case
            bad, y, timer, remove, count, head, free, links, actors, n = model(case)
            calls = []
            angles = []
            copies = []
            descs = []
            draw = itertools.chain.from_iterable(randoms(j) for j in range(3))
            samples = iter([0.5, 0.25] * 3)
            c.mem_write(A, bytes(72))
            c.mem_write(B, bytes(1024))
            put(A + 1, "B", 23)
            put(A + 12, "B", 17)
            put(
                A + 24,
                "I4xIB3xfhhB",
                V,
                S,
                7,
                [4, 0.5, 1.75, 3.5][level],
                3,
                0 if level & 1 else 3,
                flags,
            )
            put(
                A + 52,
                "3fIhh",
                10 if mode == 4 else 0,
                -6,
                0.5,
                T,
                0,
                1 if level else -1,
            )
            put(S, "I", int(mode != 1))
            put(S + 20, "3f", 10, 0, -6)
            put(S + 384, "f", 9)
            put(S + 59, "Bf", 8 if mode == 2 else 7, 2 if mode == 3 else 3)
            put(S + 132, "H", 28 if mode == 5 else 29 + (mode & 1))
            for j, l in enumerate([-1, 2, -1]):
                put(T + 8 * j, "Ih", B if j == 0 else 0, l)
            c.reg_write(UC_MIPS_REG_A0, A)
            c.reg_write(UC_MIPS_REG_RA, 0x15000000)
            c.reg_write(UC_MIPS_REG_SP, 0x190000)
            c.emu_start(ENTRY, 0x15000000, count=3000)
            self.assertEqual(c.reg_read(UC_MIPS_REG_PC), 0x15000000)
            self.assertEqual(c.reg_read(UC_MIPS_REG_SP), 0x190000)
            self.assertEqual(c.mem_read(A + 46, 2), P(">h", timer))
            self.assertEqual(
                c.mem_read(A + 52, 20),
                P(">3fIhh", 0 if bad else 10, -6, count, T, head, free),
                case,
            )
            self.assertEqual(
                c.mem_read(B + 64, 12), bytes(12) if bad else P(">3f", 10, y, -6)
            )
            for j in range(3):
                self.assertEqual(
                    c.mem_read(T + j * 8, 6), P(">Ih", actors[j], links[j])
                )
            expected = [0x10022EC0] if flags & 2 else []
            copied = [(V, 12)] if flags & 2 else []
            self.assertEqual(len(descs), n, case)
            for j in range(n):
                expected.extend(
                    [
                        0x150ADA20,
                        0x151423D8,
                        0x151423D8,
                        0x150ADA68,
                        0x150ADA20,
                        0x150ADA68,
                    ]
                    + [0x150ADA20] * 3
                    + [0x15130280]
                )
                if success >> j & 1:
                    expected.append(0x10022EC0)
                    copied.append((A, 4))
                    self.assertEqual(c.mem_read(B + 256 * (j + 1) + 168, 4), P(">I", A))
                r = randoms(j)
                life = r[4] % 22 + 70
                self.assertEqual(
                    angles[2 * j : 2 * j + 2], [(r[0] - 64) & 255, r[0] & 255]
                )
                descriptor = P(
                    ">IIhhII10B3h13fI6b",
                    0x200005,
                    0x1F0600,
                    0x5103,
                    life,
                    0,
                    0,
                    135,
                    107,
                    151,
                    255,
                    82,
                    107,
                    151,
                    r[1] % 121 + 80,
                    255,
                    108,
                    30,
                    8,
                    life,
                    0.75,
                    71.25,
                    71.25,
                    10,
                    y,
                    -6,
                    28.25,
                    0,
                    -14.125,
                    0,
                    0,
                    0,
                    0,
                    0x80DE01 | (128 if j & 1 else 64),
                    8,
                    6,
                    -1,
                    0,
                    -1,
                    0,
                )
                self.assertEqual(descs[j], descriptor)
            if remove:
                expected.append(0x1516972C)
            self.assertEqual(calls, expected)
            self.assertEqual([(b, d) for a, b, d in copies], copied)
