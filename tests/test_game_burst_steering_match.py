"""Exercise burst steering, heading wrap and camera-relative sprite selection."""
import struct
import unittest
from itertools import product
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

ENTRY, SP, CHILD, PARENT = 0x15178268, 0x220000, 0x180000, 0x190000
BEARING, RNG, SIN, COS = 0x150490A8, 0x150ADA20, 0x15048A40, 0x150489B0


def cases():
    for i, (speed, heading, target, delay, camera) in enumerate(product(
            (256, 257, 512, 513, 800, 801), (0, 63, 128, 255),
            (0, 127, 128, 255), (0, 1, 15), range(4))):
        pitch = (-1025, -1024, 1024, 1025, 0)[i % 5]
        y = (167, 168, 169)[i % 3]
        jitter = (0, 15, 31)[(i//5) % 3]
        actual = target if delay else target+jitter-15
        wait = delay-1 if delay else (2 if speed > 800 else 10)
        step = 14 if speed > 800 else 7
        if (heading >= actual) != (abs(actual-heading) >= 128):
            step = -step
        angle = (heading+step) % 256
        dx = (1, 0, -1, 0)[angle//64]*speed
        dz = (0, -1, 0, 1)[angle//64]*speed
        side = (-dz, dx, dz, -dx)[camera]
        forward = (dx, dz, -dx, -dz)[camera]
        frame = 6 if abs(side) > 512 else 7 if abs(side) > 256 else 8 if forward >= 0 else 9
        expected = ((actual % 256)*16+wait, angle, dx, dz, max(-1024, min(1024, pitch)),
                    -227 if y > 168 else 227, 4 if side < 0 else 0, frame)
        yield (speed, heading, target, delay, camera, pitch, y, jitter), expected


class BurstSteeringTests(unittest.TestCase):
    def test_steering(self):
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

        retail = read(ENTRY, 1256)
        self.assertEqual(retail, rom[0x1A5718:0x1A5C00])
        self.assertEqual(rom[0x2314A0:0x2314A4], struct.pack(">I", ENTRY))
        resources = read(0x8008CA4C, 40)
        self.assertEqual(resources, rom[0x23150C:0x231534])
        scalar = read(0x800A71E0, 4)
        self.assertEqual(scalar, rom[0x24BCA0:0x24BCA4])
        u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0, 0x400000)
        u.mem_map(0x15000000, 0x200000)
        u.mem_write(ENTRY, retail)
        u.mem_write(0x8CA4C, resources)
        u.mem_write(0xA71E0, scalar)
        def put(p, fmt, *values):
            u.mem_write(p, struct.pack(">"+fmt, *values))

        def get(p, fmt):
            return struct.unpack(">"+fmt, u.mem_read(p, struct.calcsize(">"+fmt)))

        def helper(cpu, pc, size, data):
            a = cpu.reg_read(UC_MIPS_REG_A0)
            calls.append(pc)
            if pc == BEARING:
                self.assertEqual(get(a, "f4xf"), (18, -29))
                result = target
            elif pc == RNG:
                result = next(randoms)
            else:
                angles.append(a)
                value = ((1, 0, -1, 0) if pc == SIN else (0, 1, 0, -1))[a//64]
                result = struct.unpack(">I", struct.pack(">f", value))[0]
            cpu.reg_write(UC_MIPS_REG_V0, result)

        for pc in (BEARING, RNG, SIN, COS):
            put(pc, "II", 0x03E00008, 0x44820000 if pc in (SIN, COS) else 0)
            u.hook_add(UC_HOOK_CODE, helper, begin=pc, end=pc)
        put(0xDBFF0, "I", 0x1A0000)
        for inputs, expected in cases():
            speed, heading, target, delay, camera, pitch, y, jitter = inputs
            packed, angle, dx, dz, vertical, lift, flip, frame = expected
            calls, angles = [], []
            randoms = iter(([jitter] if not delay else [])+[127, 13])
            put(0x1A0380, "f", camera*90)
            put(PARENT+24, "iii", 20, 100, -30)
            put(PARENT+48, "hh", 5, speed)
            child = bytearray([0x55]*76)
            struct.pack_into(">II", child, 20, PARENT, target*16+delay)
            struct.pack_into(">hhh", child, 32, 2, y, -1)
            struct.pack_into(">h", child, 42, heading)
            struct.pack_into(">h", child, 48, pitch)
            child[59] = 7
            u.mem_write(CHILD, bytes(child))
            u.reg_write(UC_MIPS_REG_SP, SP)
            u.reg_write(UC_MIPS_REG_A0, CHILD)
            u.reg_write(UC_MIPS_REG_RA, ENTRY+2048)
            u.emu_start(ENTRY, ENTRY+2048, count=1200)
            self.assertEqual(u.reg_read(UC_MIPS_REG_PC), ENTRY+2048)
            self.assertEqual(u.reg_read(UC_MIPS_REG_SP), SP)
            self.assertEqual(calls, ([] if delay else [BEARING, RNG])+[SIN, COS, RNG, RNG, SIN, COS])
            self.assertEqual(angles, [angle, angle, camera*64, camera*64], inputs)
            child[16:20] = resources[frame*4:frame*4+4]
            struct.pack_into(">IH", child, 24, packed, 0x5455)
            struct.pack_into(">hhh", child, 38, dx, dz, angle)
            struct.pack_into(">hh", child, 48, vertical, lift)
            struct.pack_into(">h", child, 68, flip)
            self.assertEqual(bytes(u.mem_read(CHILD, 76)), bytes(child), inputs)
