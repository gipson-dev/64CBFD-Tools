"""Lift motion, sound events and vertex buffer selection."""

import itertools
import struct
import unittest
from pathlib import Path

ENTRY = 0x150BF21C
A = 0x110000
SRC = 0x120000
DST = 0x130000
P = struct.pack
U = struct.unpack


def F(x):
    return U(">f", P(">f", x))[0]


def bits(x):
    return U(">I", P(">f", x))[0]


def cases():
    return itertools.product(
        [(0, 1), (1, 1), (1, 0)],
        range(2),
        (-2000, -100, -5, 0, 1, 100),
        (-60, -21, -5, 0, 5.5, 6),
        range(2),
        range(2),
        (0, 3),
    )


def model(case):
    (gate, mode), snap, target, v, sound, _buf, _n = case
    y = float(target if snap else 0)
    phase = 2.0
    angles = [1.0, 2.0, 3.0]
    state, flags, offset = 7, 0xAD, 9.0
    events = []
    if not gate or mode == 1:
        strength = 0.0
        if y == target:
            rate = F(0.05)
            phase = F(phase + rate)
            strength = max(0, F(F(F(y / 1500) + 1) * 0.5))
            v = 0.0
            events.append((-1, 32000, 500, 2000, 0))
        else:
            rate = F(0.2)
            phase = 0.0
            if target < y:
                v -= 5 if v > -60 else 0
            else:
                v += 0.5 if v < 6 else 0
                events.append((185, 32000, 500, 2000, 1))
            if abs(target - y) > abs(v):
                y += v * 0.5
                offset = -10.0 if v < -25 else F(v * F(0.4))
                flags, state = 0xAE, 32000
                if not sound:
                    events.append((185, 16000, 1000, 4000, 0))
                events.append((16000, int(v * 500)))
            else:
                y = float(target)
                if v < 0:
                    state = 128
                offset, flags = 0.0, 0xAF
                events.append((-1, 0, 0, 0, 0))
        angles = [
            F(x + F(F(F(strength * m) * trig - x) * rate))
            for x, m, trig in zip(angles, (3, 4, 3), (0.25, 0.25, -0.5))
        ]
    return (
        [*angles, y, phase, v, offset],
        state,
        flags,
        events,
        0.0 if gate and mode != 1 else y,
    )


class LiftTest(unittest.TestCase):
    def test_motion(self):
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
                UC_MIPS_REG_F12,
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
        off = elf_slot_offset(elf, ENTRY, 1348)
        code = elf[off : off + 1348]
        self.assertEqual(code, (root / "conker.us.bin").read_bytes()[0xEC6CC:0xECC10])
        c = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        c.mem_map(0, 0x200000)
        c.mem_map(0x15000000, 0x200000)
        c.mem_write(ENTRY, code)
        off = elf_slot_offset(elf, 0x800A0110, 20)
        c.mem_write(0xA0110, elf[off : off + 20])
        c.mem_write(0xBE9A4, P(">f", 0.5))

        def hook(cpu, pc, size, user):
            a, b, d, e = [cpu.reg_read(UC_MIPS_REG_A0 + i) for i in range(4)]
            stack = U(">6I", cpu.mem_read(cpu.reg_read(UC_MIPS_REG_SP) + 16, 24))
            if pc in (0x15114D24, 0x15114F04):
                self.assertEqual(a, A)
                events.append(
                    (b if b < 2**31 else b - 2**32, d, e, *stack[:2])
                    if pc == 0x15114D24
                    else (b, d if d < 2**31 else d - 2**32)
                )
            elif pc in (0x15047D60, 0x15047C00):
                trig.append(cpu.reg_read(UC_MIPS_REG_F12) & 0xFFFFFFFF)
                cpu.reg_write(UC_MIPS_REG_F0, bits(0.25 if pc == 0x15047D60 else -0.5))
            elif pc == 0x150A7DA0:
                self.assertEqual((b, d, e), (0, bits(height), 0))
                matrices.append(a)
            elif pc == 0x15043F6C:
                self.assertEqual(
                    (b, d, e, *stack),
                    tuple(map(bits, values[:3] + [4, 5, 6, -7, 8, -9])),
                )
                matrices.append(a)
            elif pc == 0x150A7A48:
                self.assertEqual((a, b, d), (matrices[0], matrices[1], matrices[0]))
                matrices.append(d)
            else:
                self.assertEqual(a, matrices[2])
                j = len(points)
                self.assertEqual((b, d, e), tuple(map(bits, [j, -3, 5])))
                points.append(j)
                for adr, value in zip(stack, [j + 0.75, -3.5, 5.25]):
                    cpu.mem_write(adr, P(">f", value))
            cpu.reg_write(UC_MIPS_REG_PC, cpu.reg_read(UC_MIPS_REG_RA))

        for pc in (
            0x15114D24,
            0x15114F04,
            0x15047D60,
            0x15047C00,
            0x150A7DA0,
            0x15043F6C,
            0x150A7A48,
            0x150A7960,
        ):
            c.hook_add(UC_HOOK_CODE, hook, begin=pc, end=pc)
        for case in cases():
            (gate, mode), snap, target, v, sound, buf, n = case
            values, state, flags, expected, height = model(case)
            events = []
            matrices = []
            points = []
            trig = []
            for addr, x in [
                (0xC35EA, gate),
                (0xC35E8, mode),
                (0xBE9B4, snap),
                (0xBE9C0, buf),
            ]:
                c.mem_write(addr, bytes([x]))
            actor = bytearray(320)

            def put(at, fmt, *xs, actor=actor):
                struct.pack_into(">" + fmt, actor, at, *xs)

            put(0, "3f", 1, 2, 3)
            put(16, "3hH", -7, 8, -9, n)
            put(32, "3I3f", DST, DST + 64, SRC, 4, 5, 6)
            put(60, "i", target)
            put(115, "BH", 0xAD, sound)
            put(124, "3f", 0, 2, v)
            put(220, "i", 7)
            put(292, "f", 9)
            c.mem_write(A, bytes(actor))
            out = bytearray(b"\xcd" * 128)
            c.mem_write(DST, bytes(out))
            for j in range(n):
                xyz = P(">3h", j, -3, 5)
                c.mem_write(SRC + j * 16, xyz)
                loc = buf * 64 + j * 16
                out[loc : loc + 6] = xyz
            for reg, x in [
                (UC_MIPS_REG_A0, A),
                (UC_MIPS_REG_RA, 0x15000000),
                (UC_MIPS_REG_SP, 0x190000),
            ]:
                c.reg_write(reg, x)
            c.emu_start(ENTRY, 0x15000000, count=2000)
            self.assertEqual(c.reg_read(UC_MIPS_REG_PC), 0x15000000)
            self.assertEqual(c.reg_read(UC_MIPS_REG_SP), 0x190000)
            put(0, "3f", *values[:3])
            put(124, "3f", *values[3:6])
            put(292, "f", values[6])
            put(220, "i", state)
            put(115, "B", flags)
            self.assertEqual(events, expected, case)
            self.assertEqual(
                trig,
                []
                if gate and mode != 1
                else list(map(bits, [values[4], values[4] * F(1.1), values[4]])),
            )
            self.assertEqual((len(matrices), len(points)), (3, n))
            self.assertEqual(c.mem_read(A, 320), actor, case)
            self.assertEqual(c.mem_read(DST, 128), out, case)
