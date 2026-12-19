"""Check sequence selection with retail filtering and history maintenance."""
import struct
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

ENTRY, SP, PLAYER, STATE = 0x1507EFD0, 0x220000, 0x180000, 0x190058
GROUP, RESET, BUSY, DELAY, TICK, FIND, NEAR, RNG = (
    0x1507EBB8, 0x1507FF94, 0x1515942C, 0x1507F4C0,
    0x1507EEF4, 0x1503195C, 0x1507FFD8, 0x150ADA20)


def cases():
    # Negative results encode explicit sequence bytes as -1-value.
    yield -33, dict(force=32, flags=2)
    yield -1, dict(force=33)
    yield -18, dict(force=17)
    yield -4, dict(flags=3)
    yield -12, dict(pending=1, timer=120)
    yield -13, dict(pending=1, timer=121)
    yield -1, dict(health=1)
    yield -1, dict(busy=1)
    yield -1, dict(timer=19)
    yield 2, dict(mask=512, action=9)
    for action, group in [(9, 5), (35, 9), (22, 10)]:
        yield group, dict(action=action, pending=1)
    yield 6, dict(found=1, level=49)
    yield 7, dict(level=49)
    yield 8, dict(level=49, flags=4)
    yield 2, dict(kind=150)
    for level in (16, 27, 30, 38, 47, 14, 40, 35, 28, 54, 58):
        yield 2, dict(level=level, flags=1)
    yield 4, dict(flags=1)
    yield 0, dict(mode=1, flags=4)
    yield 1, dict(mode=0)
    yield 1, dict(mode=2, repeats=3, near=1)
    yield 1, dict(mode=2, repeats=4)
    yield 3, dict(mode=2, repeats=4, near=1)


class SequenceSelectionTests(unittest.TestCase):
    def test_sequences(self):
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

        self.assertEqual(read(ENTRY, 1156), rom[0xAC480:0xAC904])
        self.assertEqual(rom[0xACF58:0xACF5C], bytes.fromhex("0D41FBF4"))
        u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0, 0x400000)
        u.mem_map(0x15000000, 0x200000)
        u.mem_write(0x1507EB80, read(0x1507EB80, 0x1507F454-0x1507EB80))

        def put(p, fmt, *values):
            u.mem_write(p, struct.pack(">"+fmt, *values))

        def get(p, fmt):
            return struct.unpack(">"+fmt, u.mem_read(p, struct.calcsize(">"+fmt)))

        def helper(cpu, pc, size, data):
            calls.append(pc)
            a, b, c, d = (cpu.reg_read(UC_MIPS_REG_A0+i) for i in range(4))
            if pc == GROUP:
                groups.append(c)
                n, = get(b, "I")
                put(a+n, "BB", 40+c, 60+c)
                put(b, "I", n+2)
            elif pc == BUSY:
                self.assertEqual((a, b, c, d), (0x800CC2D0+0x658, 0, 0, 0xFFFFFFFF))
                self.assertEqual(get(cpu.reg_read(UC_MIPS_REG_SP)+16, "ii"), (-1, -1))
            elif pc == FIND:
                self.assertEqual((a, b, c), (PLAYER, 23, 0))
            elif pc in (RESET, NEAR):
                self.assertEqual(a, PLAYER)
            elif pc == DELAY:
                self.assertEqual(a, mode)
            cpu.reg_write(UC_MIPS_REG_V0, results.get(pc, 0))

        for pc in (GROUP, RESET, BUSY, DELAY, TICK, FIND, NEAR, RNG):
            put(pc, "II", 0x03E00008, 0)
            u.hook_add(UC_HOOK_CODE, helper, begin=pc, end=pc)
        put(0xD154C, "I", PLAYER)
        put(PLAYER+0x31C, "I", STATE-0x58)
        put(0xC3E78, "B", 2)
        for outcome, params in cases():
            for recent in (False, True):
                for random in (0, 0xFFFFFFFF):
                    calls, groups = [], []
                    p = params.get
                    mode, timer, flags = p("mode", 2), p("timer", 20), p("flags", 0)
                    results = {BUSY: p("busy", 0), DELAY: 20, FIND: p("found", 0),
                               NEAR: p("near", 0), RNG: random}
                    put(PLAYER+4, "B", p("kind", 0))
                    put(PLAYER+0x139, "BB", p("force", 0), int("force" in params))
                    put(PLAYER+0x1CA, "B", p("health", 2))
                    put(PLAYER+0x2F8, "H", p("mask", 0))
                    put(0xBE9F0, "I", p("level", 0))
                    put(0xD18C0, "B", flags)
                    put(STATE+32, "B", p("action", 0))
                    expected_groups = [] if outcome < 0 else [1, 3] if outcome == 3 else [outcome]
                    options = [v for g in expected_groups for v in (40+g, 60+g)] or [-1-outcome]
                    history = [options[0] if recent else 99, 98, 97, 96, 95]
                    put(STATE+2, "HBBx7BH", timer, 88, 9, *history, mode,
                        p("repeats", 255), p("pending", 0))
                    u.reg_write(UC_MIPS_REG_SP, SP)
                    u.reg_write(UC_MIPS_REG_RA, ENTRY+2048)
                    u.emu_start(ENTRY, ENTRY+2048, count=8000)
                    self.assertEqual(u.reg_read(UC_MIPS_REG_PC), ENTRY+2048)
                    self.assertEqual(u.reg_read(UC_MIPS_REG_SP), SP)
                    self.assertEqual(groups, expected_groups, params)
                    if recent and len(options) > 1:
                        options = options[1:]
                    elif recent and options[0]:
                        history[0] = 0
                    choice = options[random % len(options)]
                    history.insert(0, choice)
                    if choice == 17:
                        history.insert(0, 18)
                    self.assertEqual(calls.count(RNG), int(len(options) > 1))
                    self.assertEqual(calls.count(RESET), int(outcome == -13))
                    self.assertEqual(calls.count(TICK), int(outcome >= 0))
                    self.assertEqual(get(STATE+2, "HBBx7BH"), (
                        0 if mode else timer, choice, 0, *history[:5],
                        0 if outcome == -13 else mode, (p("repeats", 255)+1) % 256,
                        0 if outcome == -13 else p("pending", 0)), params)
                    self.assertEqual(get(0xD18C0, "B"), (0 if outcome in (-4, 4, 0) else flags,))
