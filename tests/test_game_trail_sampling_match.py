"""Check two-point trail sampling and lifetime with deterministic callbacks."""
import struct
import unittest
from itertools import product
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

ENTRY, SP, TRAIL, ACTOR = 0x15134E48, 0x220000, 0x180000, 0x190000
TRANSFORM, FREE = 0x15135424, 0x1516972C
POINTS = (4, -8, 12, -16, 20, -24)


class TrailTests(unittest.TestCase):
    def test_trail(self):
        try:
            from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32, UC_HOOK_CODE
            from unicorn.mips_const import (UC_MIPS_REG_A0, UC_MIPS_REG_RA, UC_MIPS_REG_SP,
                                            UC_MIPS_REG_V0, UC_MIPS_REG_PC)
        except ImportError:
            self.skipTest("Requires Unicorn")
        root = Path(__file__).resolve().parents[2] / "conker"
        image, binary = root / "build/conker.us.elf", root / "conker.us.bin"
        if not image.exists() or not binary.exists():
            self.skipTest("Requires local production ELF and retail image")
        elf, rom = image.read_bytes(), binary.read_bytes()

        def read(addr, size):
            pos = elf_slot_offset(elf, addr, size)
            return elf[pos:pos+size]

        retail = read(ENTRY, 1188)
        self.assertEqual(retail, rom[0x1622F8:0x16279C])
        self.assertEqual(rom[0x2307BC:0x2307C0], struct.pack(">I", ENTRY))
        table = read(0x80089B1C, 84)
        self.assertEqual(table, rom[0x22E5DC:0x22E630])
        begin, emit, sample, update = (struct.unpack_from(">I", table, i)[0] for i in (0, 28, 64, 80))
        u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0, 0x400000)
        u.mem_map(0x15000000, 0x200000)
        u.mem_write(ENTRY, retail)
        u.mem_write(0x89B1C, table)
        def put(p, fmt, *values):
            u.mem_write(p, struct.pack(">"+fmt, *values))

        def get(p, fmt):
            return struct.unpack(">"+fmt, u.mem_read(p, struct.calcsize(">"+fmt)))

        def helper(cpu, pc, size, data):
            a, b, c, d = (cpu.reg_read(UC_MIPS_REG_A0+i) for i in range(4))
            stack = cpu.reg_read(UC_MIPS_REG_SP)+16
            if pc == TRANSFORM:
                self.assertEqual((a, b, c), (0x1A0080, TRAIL+36, TRAIL+48))
                put(d, "3f", *POINTS[:3])
                put(get(stack, "I")[0], "3f", *POINTS[3:])
            elif pc == emit:
                self.assertEqual(get(stack+4, "I"), (TRAIL,))
                events.append((get(a, "3f")+get(b, "3f"), get(c, "3f")+get(d, "3f"), get(stack, "f")[0]))
            else:
                self.assertEqual(a, TRAIL)
            calls.append(pc)
            result = 0x40200000 if pc == sample else int(callbacks != 2)
            cpu.reg_write(UC_MIPS_REG_V0, result)

        for pc in (TRANSFORM, FREE, begin, emit, sample, update):
            put(pc, "II", 0x03E00008, 0x44820000 if pc == sample else 0)
            u.hook_add(UC_HOOK_CODE, helper, begin=pc, end=pc)
        put(0xBE9A4, "ff", 2, 0.5)
        put(0xBE9E4, "I", 2)
        for mode, timer, amount, callbacks, life in product(
                range(6), (-2, -1, 2, 4), (1, 2, 4), range(3), (1, 2)):
            calls, events, expected, samples = [], [], [], []
            put(ACTOR, "I", int(mode != 1))
            put(ACTOR+59, "B", int(mode != 2))
            put(ACTOR+116, "B", 15 if mode == 3 else 0)
            put(ACTOR+468, "I", 0 if mode == 4 else 0x1A0000)
            u.mem_write(TRAIL, bytes(128))
            put(TRAIL+16, "I", int(mode != 5))
            put(TRAIL+24, "BxxxIB", 1, ACTOR, 2)
            put(TRAIL+60, "Bxhhh", 2, 8, 3, life)
            cb = 0 if callbacks else -1
            put(TRAIL+70, "bbb", cb, cb, cb)
            put(TRAIL+76, "f", 0.5)
            put(TRAIL+81, "b", cb)
            put(TRAIL+84, "h", timer)
            put(TRAIL+112, "fff", amount-1, 0, 2)
            expired = mode in (1, 2)
            points, accumulated, value, elapsed = (0,)*6, amount-1, 0, 2
            if mode == 0:
                timer -= 2
                if timer < -3:
                    timer, points = 8, POINTS
                    expected.append(TRANSFORM)
                    if callbacks:
                        expected.append(begin)
                        if callbacks == 2:
                            expired, timer = True, -1
                if timer > 0:
                    if callbacks:
                        expected.append(sample)
                        value = 2.5
                    accumulated = amount
                    if amount > 1:
                        expected.append(TRANSFORM)
                        change = tuple(x-y for x, y in zip(POINTS, points))
                        elapsed = 4
                        for _ in range(amount-1):
                            if callbacks:
                                expected.append(emit)
                                samples.append((points, tuple(x/2 for x in change), elapsed))
                            points = tuple(x+y/amount for x, y in zip(points, change))
                            elapsed -= 4/amount
                            accumulated -= 1
            if mode != 5:
                if callbacks:
                    expected.append(update)
                    expired |= callbacks == 2
                life -= 2
                expired |= life < 0
            if expired:
                expected.append(FREE)
            u.reg_write(UC_MIPS_REG_SP, SP)
            u.reg_write(UC_MIPS_REG_A0, TRAIL)
            u.reg_write(UC_MIPS_REG_RA, ENTRY+2048)
            u.emu_start(ENTRY, ENTRY+2048, count=3000)
            self.assertEqual(u.reg_read(UC_MIPS_REG_PC), ENTRY+2048)
            self.assertEqual(u.reg_read(UC_MIPS_REG_SP), SP)
            self.assertEqual(calls, expected)
            self.assertEqual(events, samples)
            self.assertEqual(get(TRAIL+66, "h"), (life,))
            self.assertEqual(get(TRAIL+84, "h"), (timer,))
            self.assertEqual(get(TRAIL+88, "9f"), (*points, accumulated, value, elapsed))
