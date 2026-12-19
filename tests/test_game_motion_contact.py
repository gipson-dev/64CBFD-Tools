"""Check motion integration, contact flags and callback short circuits."""

import itertools
import struct
import unittest
from pathlib import Path

ENTRY = 0x15132DDC
ACTOR = 0x80110000
COPY = 0x10022EC0
SURFACE = 0x15046C80
WALL = 0x15044380
ANGLE = 0x150484A0
FLOOR_CB = 0x15001000
TYPE3_CB = 0x15001010
WALL_CB = 0x15001020


def cases():
    for mask, kind, wall, fast, policy in itertools.product(
        range(0, 128, 4), range(6), (0, 1), (0, 1), range(4)
    ):
        yield mask | (kind % 4), kind, wall, fast, policy


def bits(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(flags, kind, wall, fast, policy):
    data = bytearray(336)
    struct.pack_into(">f", data, 16, 6.5)
    struct.pack_into(">3f", data, 32, 10, 20, 30)
    struct.pack_into(
        ">10fI",
        data,
        56,
        1,
        2,
        3,
        3 if fast else 0,
        4 if fast else 1,
        0,
        2,
        4,
        -2,
        -2,
        flags,
    )
    data[115:118] = bytes([int(policy != 0)]) * 3
    data[276:294] = bytes(range(18))
    return data


def model(flags, kind, wall, fast, policy):
    data = setup(flags, kind, wall, fast, policy)
    calls = []
    v = [3 if fast else 0, 4 if fast else 1, 0]
    pos = [1, 2, 3]
    if flags & 8:
        v[1] -= 1
    if flags & 32:
        pos = [p + d / 2 for p, d in zip(pos, v)]
    if flags & 64:
        struct.pack_into(">3f", data, 32, 11, 22, 29)
    struct.pack_into(">6f", data, 56, *pos, *v)
    if not flags & 7:
        return data, calls, 1
    calls.append(SURFACE)
    data[301] = 2 if kind == 5 else min(kind, 3)
    data[300] = 3 if kind == 2 else 0 if kind == 4 else 2
    struct.pack_into(">f", data, 272, 17)

    def measure(bit):
        if flags & 16 and fast:
            speed = struct.unpack(
                ">f", struct.pack(">f", sum(x * x for x in v) ** 0.5)
            )[0]
            data[328] |= bit
            struct.pack_into(">ff", data, 320, speed, 1 / speed)

    if kind in [1, 2, 3]:
        if kind == 3:
            data[328] |= 2
        else:
            data[328] |= 1
            measure(8)
        if policy:
            calls.append(TYPE3_CB if kind == 3 else FLOOR_CB)
            if policy == 2:
                return data, calls, 0
        if kind != 3 and flags & 16:
            struct.pack_into(">3f", data, 308, *pos)
    if flags & 4:
        calls.append(WALL)
        if wall:
            data[328] |= 4
            measure(16)
            if flags & 16 and fast:
                calls.append(ANGLE)
                data[330] = 40
            if policy:
                calls.append(WALL_CB)
                if policy == 3:
                    return data, calls, 0
            if flags & 16:
                struct.pack_into(">3f", data, 308, *pos)
    return data, calls, 1


class MotionTests(unittest.TestCase):
    def test_contact(self):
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
                UC_MIPS_REG_F14,
                UC_MIPS_REG_PC,
                UC_MIPS_REG_RA,
                UC_MIPS_REG_SP,
                UC_MIPS_REG_V0,
            )
        except ImportError:
            self.skipTest("Requires Unicorn")
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

        root = Path(__file__).resolve().parents[2] / "conker"
        if (
            not (root / "build/conker.us.elf").exists()
            or not (root / "conker.us.bin").exists()
        ):
            self.skipTest("Requires local build and retail image")
        elf = (root / "build/conker.us.elf").read_bytes()
        offset = elf_slot_offset(elf, ENTRY, 1280)
        code = elf[offset : offset + 1280]
        self.assertEqual(code, (root / "conker.us.bin").read_bytes()[0x16028C:0x16078C])
        c = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        c.mem_map(0, 0x220000)
        c.mem_map(0x15000000, 0x200000)
        c.mem_map(0x10022000, 4096)
        c.mem_write(ENTRY, code)
        off = elf_slot_offset(elf, 0x800A386C, 8)
        c.mem_write(0xA386C, elf[off : off + 8])
        c.mem_write(0xBE9A4, struct.pack(">f", 0.5))
        for slot, fn in [(0x89938, FLOOR_CB), (0x89974, TYPE3_CB), (0x89978, WALL_CB)]:
            c.mem_write(slot, struct.pack(">I", fn))

        def read(addr, n):
            return bytes(c.mem_read(addr & 0x1FFFFFFF, n))

        def hook(cpu, pc, size, user):
            a, b, d, e = [cpu.reg_read(UC_MIPS_REG_A0 + j) for j in range(4)]
            sp = cpu.reg_read(UC_MIPS_REG_SP)
            if pc == COPY:
                self.assertEqual(d, 12)
                cpu.mem_write(a & 0x1FFFFFFF, read(b, 12))
                cpu.reg_write(UC_MIPS_REG_V0, a)
                return
            events.append(pc)
            pos = struct.unpack(">3f", read(ACTOR + 56, 12))
            result = 1
            if pc == SURFACE:
                self.assertEqual(struct.unpack(">3f", read(a, 12)), (pos[0], 2, pos[2]))
                self.assertEqual((b, d, e), (0, bits(pos[1] - 6.5), ACTOR + 272))
                cpu.mem_write(0x110110, struct.pack(">f", 17))
                cpu.mem_write(
                    0x11012C,
                    bytes(
                        [
                            3 if kind == 2 else 0 if kind == 4 else 2,
                            2 if kind == 5 else min(kind, 3),
                        ]
                    ),
                )
                result = int(kind != 4)
            elif pc == WALL:
                self.assertEqual(
                    (cpu.reg_read(UC_MIPS_REG_F12), cpu.reg_read(UC_MIPS_REG_F14), d),
                    (bits(1), bits(2), bits(3)),
                )
                self.assertEqual(read(sp + 16, 8), bytes(8))
                self.assertEqual(read(e, 4), struct.pack(">I", 4))
                self.assertEqual(read(e + 20, 12), read(ACTOR + 56, 12))
                self.assertEqual(read(e + 396, 18), bytes(range(18)))
                self.assertEqual(read(e + 228, 4), struct.pack(">hh", 6, 6))
                self.assertEqual(
                    read(e + 384, 4), struct.pack(">f", -10000 if kind == 4 else 17)
                )
                cpu.mem_write(
                    e + 20, struct.pack(">3f", pos[0] + 3, pos[1], pos[2] - 4)
                )
                result = wall
            elif pc == ANGLE:
                self.assertEqual(
                    (cpu.reg_read(UC_MIPS_REG_F12), cpu.reg_read(UC_MIPS_REG_F14)),
                    (bits(3), bits(-4)),
                )
                cpu.reg_write(UC_MIPS_REG_F0, bits(1))
            else:
                self.assertEqual(a, ACTOR)
                if pc == WALL_CB:
                    self.assertEqual((d, e), (bits(1), bits(2)))
                    self.assertEqual(read(sp + 16, 4), struct.pack(">f", 3))
                    result = int(policy != 3)
                else:
                    self.assertEqual((b, d, e), (bits(1), bits(2), bits(3)))
                    self.assertEqual(read(sp + 16, 4), struct.pack(">f", 17))
                    if pc == FLOOR_CB:
                        self.assertEqual(
                            read(sp + 20, 4), struct.pack(">I", ACTOR + 276)
                        )
                    result = int(policy != 2)
            cpu.reg_write(UC_MIPS_REG_V0, result)

        for pc in (COPY, SURFACE, WALL, ANGLE, FLOOR_CB, TYPE3_CB, WALL_CB):
            c.mem_write(pc, bytes.fromhex("03e0000800000000"))
            c.hook_add(UC_HOOK_CODE, hook, None, pc, pc)
        for case in cases():
            _flags, kind, wall, _fast, policy = case
            events = []
            c.mem_write(0x110000, bytes(setup(*case)))
            c.reg_write(UC_MIPS_REG_A0, ACTOR)
            c.reg_write(UC_MIPS_REG_RA, ENTRY + 2048)
            c.reg_write(UC_MIPS_REG_SP, 0x210000)
            c.emu_start(ENTRY, ENTRY + 2048, count=700)
            self.assertEqual(c.reg_read(UC_MIPS_REG_PC), ENTRY + 2048)
            self.assertEqual(c.reg_read(UC_MIPS_REG_SP), 0x210000)
            data, expected, result = model(*case)
            self.assertEqual(events, expected, case)
            self.assertEqual(c.reg_read(UC_MIPS_REG_V0), result, case)
            self.assertEqual(read(ACTOR, len(data)), data, case)
