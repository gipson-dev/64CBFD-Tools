"""Packed angle spring state and channel output with controlled helper returns."""

import itertools
import struct
import unittest
from pathlib import Path

ENTRY = 0x151189AC
A = 0x110000
P = struct.pack
U = struct.unpack


def F(x):
    return U(">f", P(">f", x))[0]


def bits(x):
    return U(">I", P(">f", x))[0]


def cases():
    return itertools.product(
        range(8),
        (-90, 90),
        [
            (0, 0, 60),
            (15, 0, -60),
            (179, 5, 2),
            (-179, -5, 1),
            (45, 2, 0),
            (30, -2, 45),
            (15, 5, 35),
            (1, -5, -31),
        ],
        [(0, 0, 0), (1, 1, 1), (2, 3, 0), (1, 1, 2), (0, 3, 1)],
    )


def model(case):
    flags, x, (old, v, d), (mode, ch, block) = case
    state = flags & 3
    goal = x if state >= 2 else 0
    angle = old
    damp = rate = 0
    events = [(A, 3 if flags & 4 else 0)]
    if state in (0, 3):
        angle, v = goal, 0
    if angle != goal or v:
        damp, rate = F(0.3), F(0.075)
        sound = 0 if v else 11 if goal else 12
        angle += v
        events.append((bits(angle), bits(goal)))
        if abs(v) > abs(d):
            v = F(-v * damp)
            if abs(v) >= 1:
                rate *= 0.5
            else:
                angle, v = goal, 0
                flags = (flags & 4) | (3 if goal else 0)
                sound = 13 if goal else 14
        else:
            v = min(5, F(v + rate)) if d > 0 else max(-5, F(v - rate))
        if abs(d) > 30 and v * d < 0:
            v = 0
        angle = (angle + 180) % 360 - 180
        if sound:
            events.append((A, sound, 24000, 2500, 4500, 0))
    if angle != old or block:
        if block:
            events.append((2, 0))
            if block == 2:
                angle = old
        if mode == 2:
            events.append((int(F(255 - abs(F((angle - x) * 255 / x)))),))
        elif ch:
            weight = F(1 - abs(F((abs(angle) - abs(x)) / x)))
            value = int(F(weight * 255))
            events.extend([(ch - 1, bits(weight)), (value, ch - 1)])
            if mode == 1 and ch == 1:
                events.append((value, 0, 248))
    return (
        flags,
        [angle, damp, rate, v],
        [tuple(a & 0xFFFFFFFF for a in event) for event in events],
    )


class AngleSpringTest(unittest.TestCase):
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
        off = elf_slot_offset(elf, ENTRY, 1400)
        code = elf[off : off + 1400]
        self.assertEqual(code, (root / "conker.us.bin").read_bytes()[0x145E5C:0x1463D4])
        c = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        c.mem_map(0, 0x200000)
        c.mem_map(0x15000000, 0x200000)
        c.mem_write(ENTRY, code)
        from unicorn.mips_const import UC_MIPS_REG_V0

        c.mem_map(0x1000E000, 4096)
        off = elf_slot_offset(elf, 0x800A3138, 16)
        c.mem_write(0xA3138, elf[off : off + 16])
        c.mem_write(0xDBEF4, P(">I", A - 320))
        c.mem_write(0x89260 + 24, P(">4h", 11, 12, 13, 14))
        arity = {
            0x1511F990: 2,
            0x15048A70: 2,
            0x15114D24: 6,
            0x15022B08: 2,
            0x1000E75C: 1,
            0x1518804C: 2,
            0x15173C60: 2,
            0x15173C90: 3,
        }

        def hook(cpu, pc, size, user):
            args = [cpu.reg_read(UC_MIPS_REG_A0 + i) for i in range(4)]
            if pc == 0x15048A70:
                args = [cpu.reg_read(UC_MIPS_REG_F12 + i) & 0xFFFFFFFF for i in (0, 2)]
                cpu.reg_write(UC_MIPS_REG_F0, bits(d))
            if pc == 0x15022B08:
                cpu.reg_write(UC_MIPS_REG_V0, int(block == 2))
            if pc == 0x15114D24:
                args.extend(
                    U(">2I", cpu.mem_read(cpu.reg_read(UC_MIPS_REG_SP) + 16, 8))
                )
            events.append(tuple(args[: arity[pc]]))
            cpu.reg_write(UC_MIPS_REG_PC, cpu.reg_read(UC_MIPS_REG_RA))

        for pc in arity:
            c.hook_add(UC_HOOK_CODE, hook, begin=pc, end=pc)
        for case in cases():
            flags, x, (old, v, d), (mode, ch, block) = case
            state, values, expected = model(case)
            events = []
            actor = bytearray(160)
            actor[115] = flags
            struct.pack_into(">f", actor, 4, old)
            struct.pack_into(">I", actor, 60, ch << 24 | 2 << 10 | (x & 1023))
            struct.pack_into(">f", actor, 132, v)
            c.mem_write(A, bytes(actor))
            c.mem_write(0xBE9F0, P(">I", mode))
            c.mem_write(0xBE9B4, bytes([bool(block)]))
            c.mem_write(0xC35EA, bytes([bool(block)]))
            c.reg_write(UC_MIPS_REG_A0 + 1, 3 if flags & 4 else 0)
            for reg, x in [
                (UC_MIPS_REG_A0, A),
                (UC_MIPS_REG_RA, 0x15000000),
                (UC_MIPS_REG_SP, 0x190000),
            ]:
                c.reg_write(reg, x)
            c.emu_start(ENTRY, 0x15000000, count=2000)
            self.assertEqual(c.reg_read(UC_MIPS_REG_PC), 0x15000000)
            self.assertEqual(c.reg_read(UC_MIPS_REG_SP), 0x190000)
            actor[115] = state
            struct.pack_into(">f", actor, 4, values[0])
            struct.pack_into(">3f", actor, 124, *values[1:])
            self.assertEqual(events, expected, case)
            self.assertEqual(c.mem_read(A, 160), actor, case)
