"""Check commanded angle limits, oscillation and transition effects."""
import struct
import unittest
from itertools import product
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

ENTRY, SP, ACTOR = 0x1511E780, 0x220000, 0x180140
SIN, RNG, SOUND = 0x15047D60, 0x150ADA20, 0x15114D24


def f32(value):
    return struct.unpack(">f", struct.pack(">f", value))[0]


def cases():
    for mode, phase, cmd, i in product(range(-1, 15), range(4), (0, 1, 2), range(8)):
        ticks, rng = i % 3, i & 4
        init = i % 2
        y, z = [300, 257, 260, 380, 190, 224, 270, 382][i], -106-i
        origin = (12.55 if i >= 4 else 0) if mode >= 10 else (-100 if mode == 0 else 300)
        origin = f32(origin)
        ids = (33, 44) if i % 3 else (0, -1)
        record = bytearray([165]*136)
        struct.pack_into(">i", record, 60, mode*65536+1)

        def state():
            struct.pack_into(">ff", record, 4, y, z)
            record[115] = 164 | phase
            struct.pack_into(">iif", record, 124, init, cmd, origin)
            return bytes(record)

        initial = state()
        calls = []

        def sound(effect):
            calls.append((SOUND, ACTOR, effect, 24000, 200, 2500, 0))

        if cmd < 2 and phase//2 != cmd:
            phase = 1+cmd
            if ids[1-cmd] > 0:
                sound(ids[1-cmd])
        step = (-1, 1, 90)[cmd]*ticks
        if mode in (0, 2, 3, 4, 6, 7, 8):
            angle = z if mode == 0 else y
            if not init:
                origin = angle
            sign = 1 if mode in (2, 8) else -1
            limit = {0: origin+110, 3: origin-260, 2: 80, 4: 80, 6: 82}.get(mode, 70)
            delta = sign*(angle-origin)+step*(3 if mode in (3, 6) else 6)
            if delta < 0:
                delta, phase = 0, 0
            if delta > limit:
                delta, phase = limit, 3
            if mode == 3 and limit < 0:
                delta, phase = 0, 0
            if mode == 0:
                z = origin-delta
            else:
                y = origin+sign*delta
        elif 10 <= mode <= 13:
            if mode % 2 == 0:
                origin = f32(origin+f32(.01))
            origin = f32(origin+f32(f32(.04)*ticks))
            calls.append((SIN+4, struct.unpack(">I", struct.pack(">f", origin))[0]))
            z = 5 if mode < 12 else 175
            period = f32(12.566370614359172)
            if mode < 12 and origin > period:
                calls.extend([(RNG,), (SOUND, ACTOR, 1283, 8000, 150, 600, 0)])
                origin = f32(origin-f32(period*(1+rng)))
        init = 1
        yield ticks, rng, ids, initial, state(), calls


class AngleMotionTests(unittest.TestCase):
    def test_motion(self):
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

        retail = read(ENTRY, 1232)
        self.assertEqual(retail, rom[0x14BC30:0x14C100])
        self.assertEqual(rom[0x22DA8C:0x22DA90], struct.pack(">I", ENTRY))
        table = read(0x800A331C, 92)
        self.assertEqual(table, rom[0x247DDC:0x247E38])
        u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0, 0x400000)
        u.mem_map(0x10000000, 0x30000)
        u.mem_map(0x15000000, 0x200000)
        u.mem_write(ENTRY, retail)
        u.mem_write(0xA331C, table)

        def helper(cpu, pc, size, data):
            n = {SIN+4: 1, RNG: 0, SOUND: 6}[pc]
            args = [cpu.reg_read(UC_MIPS_REG_A0+i) for i in range(min(n, 4))]
            if n == 6:
                args.extend(struct.unpack(">II", cpu.mem_read(cpu.reg_read(UC_MIPS_REG_SP)+16, 8)))
            actual.append((pc, *args))
            cpu.reg_write(UC_MIPS_REG_V0, rng if pc == RNG else 0x3F000000)

        u.mem_write(SIN, bytes.fromhex("4404600003E0000844820000"))
        for pc in (SIN+4, RNG, SOUND):
            if pc != SIN+4:
                u.mem_write(pc, bytes.fromhex("03E0000800000000"))
            u.hook_add(UC_HOOK_CODE, helper, begin=pc, end=pc)

        for ticks, rng, ids, initial, expected, calls in cases():
            actual = []
            u.mem_write(0x8926C, struct.pack(">hh", *ids))
            u.mem_write(0xBE9E4, struct.pack(">i", ticks))
            u.mem_write(ACTOR, initial)
            u.reg_write(UC_MIPS_REG_SP, SP)
            u.reg_write(UC_MIPS_REG_A0, ACTOR)
            u.reg_write(UC_MIPS_REG_RA, ENTRY+2048)
            u.emu_start(ENTRY, ENTRY+2048, count=1000)
            self.assertEqual(u.reg_read(UC_MIPS_REG_PC), ENTRY+2048)
            self.assertEqual(u.reg_read(UC_MIPS_REG_SP), SP)
            self.assertEqual(actual, calls)
            self.assertEqual(bytes(u.mem_read(ACTOR, 136)), expected, initial)
