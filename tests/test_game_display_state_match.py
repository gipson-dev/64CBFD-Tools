"""Test the five display states and timer transitions with modeled helpers."""
import unittest
from itertools import product
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

ENTRY, SP, SLOTS = 0x15179008, 0x220000, 0x180000
RNG, ALLOC, SOUND, SET = 0x150ADA20, 0x10003C40, 0x10010F30, 0x1000F85C
SPAWN, MARK, STOP, FREE = 0x15179600, 0x15179AB8, 0x100111C8, 0x10004074
UPDATE, DRAW = 0x151794C8, 0x15179B14
ARGS = {RNG: 0, ALLOC: 4, SOUND: 5, SET: 3, SPAWN: 2, MARK: 0,
        STOP: 1, FREE: 1, UPDATE: 0, DRAW: 1}


def fixtures():
    for index, (state, mode, pop, paused) in enumerate(product(
            (0, 1, 2, 3, 4, 5, 255), range(5), (0, 1, 29, 30, 297, 300), range(2))):
        elapsed = (0, 10, 11, 119, 120, 599, 600)[(index//2) % 7]
        timer = (0, 3, 4, 255)[index % 4]
        shade = (20, 39, 40, 180)[(index//4) % 4]
        yield state, mode, pop, paused, elapsed, timer, shade


def model(state, mode, pop, paused, elapsed, timer, shade):
    calls = []
    sound, slots = 0x1234, SLOTS
    timer -= 3
    if timer <= 0:
        calls.extend([(RNG,), (RNG,)])
        timer, shade = (20+0xFFFFFFFF % 31, 181) if shade < 40 else (60+0xFFFFFFFF % 63, 31)
    if state == 0 and mode:
        if mode == 4 or elapsed >= 600:
            calls.extend([(ALLOC, 1200, 1, 0, 0), (SOUND, 111, 200, 64, 0, 128)])
            state, elapsed, sound = 1, 0, 0xABCD
        elif not paused:
            elapsed += 3
    elif state == 1:
        if pop == 300:
            state, elapsed = 2, 0
        else:
            added = min(4, 300-pop)
            calls.extend([(SPAWN, 1, 1)]*added)
            pop += added
            if elapsed >= 11 and pop < 300:
                calls.extend([(SET, sound, 8, pop*16384//300), (SET, sound, 8192, 0)])
            elapsed += 3
    elif state == 2:
        if mode == 1:
            state, elapsed = 4, pop
        elif not mode or elapsed >= 120:
            state, elapsed = 3, pop
        elif mode == 3 and not paused:
            elapsed += 3
    elif state == 3:
        if not pop:
            calls.extend([(STOP, sound), (FREE, SLOTS)])
            state, elapsed, slots = 0, 0, 0
        else:
            calls.extend([(MARK,)]*4)
            if elapsed:
                calls.append((SET, sound, 8, pop*8192//elapsed))
    elif state == 4:
        calls.extend([(MARK,)]*pop)
        state, mode = 3, 0
    if pop:
        calls.extend([(UPDATE,), (DRAW, pop//30)])
    return calls, (state, mode, pop, elapsed, timer, shade, sound, slots)


class DisplayStateTests(unittest.TestCase):
    def test_display_states(self):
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

        retail = read(ENTRY, 1216)
        self.assertEqual(retail, rom[0x1A64B8:0x1A6978])
        table = read(0x800A71F0, 20)
        self.assertEqual(table, rom[0x24BCB0:0x24BCC4])
        self.assertEqual(table, bytes.fromhex("151790EC 151791D0 151792C4 1517936C 15179430"))
        for pos in (0xDD510, 0x10C14C, 0x122B48, 0x137EDC):
            self.assertEqual(rom[pos:pos+4], bytes.fromhex("0D45E402"))
        direct = bytearray(retail)
        self.assertEqual(direct[248:252], bytes.fromhex("12230006"))
        direct[248:252] = bytes.fromhex("10710006")
        u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0, 0x400000)
        u.mem_map(0x10000000, 0x30000)
        u.mem_map(0x15000000, 0x200000)
        u.mem_write(0xA71F0, table)

        def get(a, size):
            return int.from_bytes(u.mem_read(a, size), "big")

        def put(a, v, size):
            u.mem_write(a, v.to_bytes(size, "big"))

        def hook(cpu, address, size, unused):
            args = [cpu.reg_read(UC_MIPS_REG_A0+i) for i in range(min(4, ARGS[address]))]
            if address == SOUND:
                args.append(get(cpu.reg_read(UC_MIPS_REG_SP)+16, 4))
                self.assertEqual(cpu.mem_read(SLOTS, 1200), bytes(1200))
                cpu.reg_write(UC_MIPS_REG_V0, 0xABCD)
            elif address == ALLOC:
                cpu.reg_write(UC_MIPS_REG_V0, SLOTS)
            elif address == SPAWN:
                put(0xDD436, get(0xDD436, 2)+1, 2)
            elif address == RNG:
                cpu.reg_write(UC_MIPS_REG_V0, 11 if actual else 0xFFFFFFFF)
            actual.append((address, *args))

        for addr in ARGS:
            u.mem_write(addr, bytes.fromhex("03E0000800000000"))
            u.hook_add(UC_HOOK_CODE, hook, begin=addr, end=addr)
        fields = [(0xDD446, 1), (0xDD434, 1), (0xDD436, 2), (0xDD444, 2),
                  (0xDD432, 1), (0xDD433, 1), (0xDD430, 2), (0xDD440, 4)]
        for code in (retail, bytes(direct)):
            u.mem_write(ENTRY, code)
            u.ctl_remove_cache(ENTRY, ENTRY+1216)
            for case in fixtures():
                actual = []
                state, mode, pop, paused, elapsed, timer, shade = case
                calls, expected = model(*case)
                for (a, n), v in zip(fields, (state, mode, pop, elapsed, timer, shade, 0x1234, SLOTS)):
                    put(a, v, n)
                put(0xBE9E4, 3, 4)
                player = mode & 1
                u.mem_write(0xC35EA, bytes([paused ^ player, paused ^ (1-player)]))
                u.mem_write(SLOTS-4, bytes([55])*1208)
                u.reg_write(UC_MIPS_REG_SP, SP)
                u.reg_write(UC_MIPS_REG_RA, ENTRY+2048)
                u.reg_write(UC_MIPS_REG_A0, player)
                u.emu_start(ENTRY, ENTRY+2048, count=8000)
                self.assertEqual(u.reg_read(UC_MIPS_REG_PC), ENTRY+2048)
                self.assertEqual(u.reg_read(UC_MIPS_REG_SP), SP)
                self.assertEqual(actual, calls, case)
                self.assertEqual(tuple(get(a, n) for a, n in fields), expected, case)
                for addr in (SLOTS-4, SLOTS+1200):
                    self.assertEqual(u.mem_read(addr, 4), bytes([55])*4)
