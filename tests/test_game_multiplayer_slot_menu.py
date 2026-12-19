"""Check multiplayer slot count, fading, menu transitions and drawing order."""

import itertools
import struct
import unittest
from pathlib import Path

P = struct.pack
ENTRY = 0x151E1214
A = 0x110000


def cases():
    return itertools.product(
        [(0, -1), (223, -1), (255, -1), (32, 4), (128, 4)],
        [(1, 0, 4), (2, 1, 4), (3, 0, 8), (4, 12, 16)],
        (0, 1, 2, 15),
        (0, 16, 32, 48),
        (-1, 2),
    )


def model(case):
    (alpha, pending), (players, extra, limit), direction, keys, route = case
    slots = [3, 1, -1, 0][:players] + [7] * (16 - players)
    attrs = [9] * 16
    events = []
    scene = 0
    callback = 0
    page = 0
    if pending != -1:
        keys &= ~32
        alpha = max(0, alpha - 32)
        if not alpha:
            return (
                (0, -1, extra, keys, pending, scene, page, callback),
                slots,
                attrs,
                events,
            )
    else:
        alpha = min(alpha + 32, 255)
    events.append((0x1504332C, 255, 255, 255, alpha))
    for player in slots[:players]:
        if player < 0:
            continue
        mask = direction if player == 3 else 0
        for flag, step in [(9, 1), (6, -1)]:
            if mask & flag:
                extra += step
                if (step > 0 and players + extra <= limit) or (step < 0 and extra >= 0):
                    events.append((0x10010F30, 1279, 18000, 64, 0, 0))
        extra = max(0, extra)
    count = max(2, min(limit, players + extra))
    extra = count - players
    slots[players:] = [-2] * extra + [-1] * (16 - count)
    attrs[players:count] = [0] * extra
    if alpha == 255 and keys & 16:
        scene, page = 7, 8
        callback = 0x151E2834 if route == -1 else 0x151E4314
        events.append((0x10010F30, 1280, 32000, 64, 0, 0))
    events.append((0x15042D94, 148, 85, 1, 0x800AB858, 26))
    x = 161 - 13 * players - 10 * extra
    for p in slots[:count]:
        events.append((0x150432FC, x & 0xFFFFFFFF, 130))
        events.append(
            (0x15042E3C, 0x800AB85C, p + 1) if p >= 0 else (0x15042E3C, 0x800AB860, 5)
        )
        x += 26 if p >= 0 else 20
    if alpha == 255 and keys & 32:
        pending = 4
    return (
        (alpha, pending, extra, keys & ~32, 0, scene, page, callback),
        slots,
        attrs,
        events,
    )


class SlotMenuTest(unittest.TestCase):
    def test_slots(self):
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
        off = elf_slot_offset(elf, ENTRY, 1328)
        code = elf[off : off + 1328]
        self.assertEqual(code, (root / "conker.us.bin").read_bytes()[0x20E6C4:0x20EBF4])
        c = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        c.mem_map(0, 0x200000)
        c.mem_map(0x15000000, 0x200000)
        c.mem_write(ENTRY, code)
        c.mem_map(0x10010000, 0x1000)
        arity = {
            0x1504332C: 4,
            0x10010F30: 5,
            0x15042D94: 5,
            0x150432FC: 2,
            0x15042E3C: 2,
        }

        def hook(cpu, pc, size, user):
            args = [cpu.reg_read(UC_MIPS_REG_A0 + i) for i in range(4)]
            args.append(
                int.from_bytes(
                    cpu.mem_read(cpu.reg_read(UC_MIPS_REG_SP) + 16, 4), "big"
                )
            )
            events.append((pc, *args[: arity[pc]]))
            cpu.reg_write(UC_MIPS_REG_PC, cpu.reg_read(UC_MIPS_REG_RA))

        for pc in arity:
            c.hook_add(UC_HOOK_CODE, hook, begin=pc, end=pc)

        def put(addr, fmt, *args):
            c.mem_write(addr, P(">" + fmt, *args))

        def get(addr, fmt):
            return struct.unpack(
                ">" + fmt, c.mem_read(addr, struct.calcsize(">" + fmt))
            )

        put(0x8FDD4, "I", A)
        put(0xBE9E4, "I", 1)
        put(0x8FEE3 + 2, "b", 1)
        for case in cases():
            (alpha, pending), (players, extra, limit), direction, keys, route = case
            state, slots, attrs, expected = model(case)
            events = []
            c.mem_write(A, bytes(96))
            put(A + 32, "H", keys)
            put(A + 40, "H", direction)
            put(A + 66, "b", 1)
            put(0xAB691 + 10, "bb", -2, route)
            put(0xAB74C + 4, "4b", *[limit if i == players else 1 for i in range(1, 5)])
            put(0xE0A95, "Bb", alpha, pending)
            put(0x8FE40, "b", players)
            put(0x8FDA0, "b", extra)
            put(0x8FE44, "16b", *([3, 1, -1, 0][:players] + [7] * (16 - players)))
            put(0xE0C00, "16b", *[9] * 16)
            put(0xE0B94, "b", 0)
            put(0x8FD74, "b", 0)
            put(0xE0A88, "I", 0)
            c.reg_write(UC_MIPS_REG_RA, 0x15000000)
            c.reg_write(UC_MIPS_REG_SP, 0x190000)
            c.emu_start(ENTRY, 0x15000000, count=3000)
            self.assertEqual(c.reg_read(UC_MIPS_REG_PC), 0x15000000)
            self.assertEqual(c.reg_read(UC_MIPS_REG_SP), 0x190000)
            actual = (
                *get(0xE0A95, "Bb"),
                *get(0x8FDA0, "b"),
                *get(A + 32, "H"),
                *get(A + 63, "b"),
                *get(0xE0B94, "b"),
                *get(0x8FD74, "b"),
                *get(0xE0A88, "I"),
            )
            self.assertEqual(actual, state, case)
            self.assertEqual(get(0x8FE44, "16b"), tuple(slots), case)
            self.assertEqual(get(0xE0C00, "16b"), tuple(attrs), case)
            self.assertEqual(events, expected, case)
