"""Check sliding object movement, phase changes and sound calls."""
import struct
import unittest
from itertools import product
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

ENTRY, SP, ACTOR = 0x1511B07C, 0x220000, 0x180140
CHECK, ACTION, SOUND, STOP = 0x15022B08, 0x1511F990, 0x15114D24, 0x100111C8


def f32(value):
    return struct.unpack(">f", struct.pack(">f", value))[0]


def cases():
    for pattern, phase, mode, handle in product((*range(8), 1023), range(4), range(9), (0, 77)):
        origin = (20 if mode == 8 else -20, 30)
        target = [(-69, -120), (-69, 120), (100, 30), (0, 30),
                  (270, -1878), (origin[0], 140), (origin[0], -140), (-4100, 422)]
        x, z = target[pattern] if pattern < 8 and phase >= 2 else origin
        dx, dz = [(0, 0), (1, 0), (-50, 0), (0, 2), (0, -60), (43, 51),
                  (-33, -49), (0, 0), (0, 0)][mode]
        px, pz = (x+dx, z+dz) if mode not in (6, 8) else origin
        speed = [0, 3, 6.75, 15, 19, 0.5, 4, 3, 6][mode]
        initial = (px, pz, speed, phase, handle)
        calls = []
        if mode in (6, 7):
            calls.append((CHECK, 2, 0))
        if mode == 7:
            yield pattern, mode, initial, initial, calls
            continue
        if 4 <= pattern <= 6:
            calls.append((ACTION, ACTOR, 1))

        def sound(effect):
            calls.append((SOUND, ACTOR, effect, 32000, 100, 2500, 1))

        if phase == 2 and pattern == 5:
            sound(1217)
        elif (phase == 2 and pattern in (0, 2, 4, 7)) or (phase == 1 and pattern in (4, 7)):
            sound(78)
        if phase in (0, 3):
            px, pz, speed = x, z, 0
        limit = 15 if pattern in (4, 7) else 7
        if speed < limit:
            speed = f32(speed + f32((limit-speed)*f32(0.03)))
        first = pattern in (0, 1, 7) if phase >= 2 else pattern == 4
        if px != x and (first or z == pz):
            px += int(max(-speed, min(x-px, speed)))
            if px == x:
                speed = 0
                if pattern == 0:
                    sound(78)
        elif pz != z:
            pz += int(max(-speed, min(z-pz, speed)))
        elif phase in (1, 2):
            phase = 3 if phase == 2 else 0
            if handle:
                calls.append((STOP, handle))
                handle = 0
                sound(1224)
        yield pattern, mode, initial, (px, pz, speed, phase, handle), calls


class SlidingObjectTests(unittest.TestCase):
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

        retail = read(ENTRY, 1184)
        self.assertEqual(retail, rom[0x14852C:0x1489CC])
        self.assertEqual(rom[0x22D774:0x22D778], struct.pack(">I", ENTRY))
        table = read(0x800A3198, 36)
        self.assertEqual(table, rom[0x247C58:0x247C7C])
        u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0, 0x400000)
        u.mem_map(0x10000000, 0x30000)
        u.mem_map(0x15000000, 0x200000)
        u.mem_write(ENTRY, retail)
        u.mem_write(0xA3198, table)
        u.mem_write(0xDBEF4, struct.pack(">I", ACTOR-320))

        def helper(cpu, pc, size, data):
            n = {CHECK: 2, ACTION: 2, SOUND: 6, STOP: 1}[pc]
            args = [cpu.reg_read(UC_MIPS_REG_A0+i) for i in range(min(n, 4))]
            if n == 6:
                args.extend(struct.unpack(">II", cpu.mem_read(cpu.reg_read(UC_MIPS_REG_SP)+16, 8)))
            actual.append((pc, *args))
            cpu.reg_write(UC_MIPS_REG_V0, int(mode == 7))

        for pc in (CHECK, ACTION, SOUND, STOP):
            u.mem_write(pc, bytes.fromhex("03E0000800000000"))
            u.hook_add(UC_HOOK_CODE, helper, begin=pc, end=pc)

        for pattern, mode, initial, expected, calls in cases():
            actual = []
            u.mem_write(0xC35EA, bytes([int(mode in (6, 7))]))
            record = bytearray([0xA5]*160)
            struct.pack_into(">I", record, 60, pattern | 0x400)
            struct.pack_into(">ii", record, 124, *((0, 0) if mode >= 6 else (-20, 30)))

            def apply(values):
                x, z, speed, phase, handle = values
                struct.pack_into(">h", record, 16, x)
                struct.pack_into(">h", record, 20, z)
                struct.pack_into(">f", record, 132, speed)
                struct.pack_into(">BH", record, 115, 0xA4 | phase, handle)

            apply(initial)
            u.mem_write(ACTOR, bytes(record))
            u.reg_write(UC_MIPS_REG_SP, SP)
            u.reg_write(UC_MIPS_REG_A0, ACTOR)
            u.reg_write(UC_MIPS_REG_RA, ENTRY+2048)
            u.emu_start(ENTRY, ENTRY+2048, count=1000)
            self.assertEqual(u.reg_read(UC_MIPS_REG_PC), ENTRY+2048)
            self.assertEqual(u.reg_read(UC_MIPS_REG_SP), SP)
            self.assertEqual(actual, calls, (pattern, mode, initial))
            apply(expected)
            if mode in (6, 8):
                saved = -20 if mode == 6 else 20 - (1 << 31)
                struct.pack_into(">ii", record, 124, saved, 30)
            self.assertEqual(bytes(u.mem_read(ACTOR, 160)), bytes(record), (pattern, mode, initial))
