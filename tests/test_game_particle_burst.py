"""Exercise the linked flare, spark scatter and terminal effect sequence."""

import random
import struct
import unittest
from pathlib import Path

from tools.tests.test_game_region_emission import bits, fp, words

ENTRY, IR, FR, ANGLE, FLARE, SPARK, END = (
    0x150E9890,
    0x150ADA20,
    0x150ADA68,
    0x15143794,
    0x15130374,
    0x15132A4C,
    0x151602C0,
)
RANGES = ((0, 89), (92, 105), (106, 107), (108, 113), (114, 118))


def cases(order=">"):
    rng = random.Random(826)

    def pack(fmt, *v):
        return struct.pack(order + fmt, *v)

    for seed in range(128):
        events = []

        def integer(events=events):
            n = rng.getrandbits(32)
            events.append((IR, n))
            return n

        def draw(mult, add, factor=1, events=events):
            value = fp(rng.random())
            events.append((FR, bits(value)))
            return fp(fp(fp(value * mult) + add) * fp(factor))

        pos = [fp(rng.uniform(-1000, 1000)) for _ in range(3)]
        vel = [fp(rng.uniform(-25, 25)) for _ in range(3)]
        scale = fp(rng.uniform(0, 3))
        mode, identity = seed * 17 & 255, rng.getrandbits(32)
        life = integer() % 31 + 20
        size = fp(draw(608, 808) * scale)
        rate = draw(18, 1016, 0.001)
        flags = 0x800E05 | ((integer() & 1) << 6) | ((integer() & 1) << 7)
        flare = pack(
            "IIhhII10B3h13fI",
            0x200005,
            0,
            0x2001,
            life,
            0,
            0,
            47,
            0,
            0,
            255,
            255,
            142,
            19,
            255,
            255,
            22,
            life,
            255 // life,
            life,
            rate,
            size,
            size,
            *pos,
            0,
            0,
            0,
            *vel,
            0,
            flags,
        )
        events.append((FLARE, flare + bytes([3, 3, 255, 255])))
        for _ in range((integer() & 7) + 5):
            duration = integer() % 41 + 29
            alpha = integer() % 76 + 180
            yaw = integer() & 255
            pitch = -(integer() % 65)
            speed = draw(2031, 1641, 0.01)
            events.append((ANGLE, (yaw, pitch, bits(speed))))
            size = fp(draw(3047, 1016, 0.0001) * scale)
            gravity = draw(99, -206, 0.01)
            spin = [draw(101, -49), 0, draw(101, -49)]
            spark = pack(
                "20fIhhB",
                0,
                0.2,
                size,
                size,
                0,
                0,
                0,
                1,
                1,
                1,
                *pos,
                1,
                -2,
                3,
                *spin,
                gravity,
                0x21E8,
                duration,
                27,
                0,
            )
            events.append(
                (
                    SPARK,
                    spark
                    + pack(
                        "I10BIBhh", 0, alpha, 1, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 20, 12
                    ),
                )
            )
        header = pack("bbhB", 3, -1, integer() % 13 + 8, 0)
        point = pack("3i", *map(int, pos))
        events.append((END, (header, point, integer() % 31 + 70)))
        yield pos, vel, scale, mode, identity, events


class ParticleBurstTest(unittest.TestCase):
    def test_burst(self):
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
                UC_MIPS_REG_PC,
                UC_MIPS_REG_RA,
                UC_MIPS_REG_SP,
                UC_MIPS_REG_V0,
            )
        except ImportError:
            self.skipTest("Requires Unicorn")
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

        root = Path(__file__).resolve().parents[2] / "conker"
        path = root / "build/conker.us.elf"
        rom = root / "conker.us.bin"
        if not path.exists() or not rom.exists():
            self.skipTest("Requires local build and retail image")
        elf = path.read_bytes()

        def linked(addr, n):
            p = elf_slot_offset(elf, addr, n)
            return elf[p : p + n]

        code = linked(ENTRY, 1444)
        self.assertEqual(code, rom.read_bytes()[0x116D40:0x1172E4])
        cpu = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        cpu.mem_map(0, 0x200000)
        cpu.mem_map(0x15000000, 0x200000)
        cpu.mem_write(ENTRY, code)
        cpu.mem_write(0xA13F0, linked(0x800A13F0, 28))
        sp = 0x180000

        def observe(c, pc, size, data):
            addr, value = next(expected)
            self.assertEqual(pc, addr)
            self.assertEqual(c.reg_read(UC_MIPS_REG_SP), sp - 424)
            a, b, d, e = [c.reg_read(UC_MIPS_REG_A0 + j) for j in range(4)]
            stack = struct.unpack(">7I", c.mem_read(sp - 424 + 16, 28))
            if pc in (IR, FR):
                c.reg_write(UC_MIPS_REG_V0 if pc == IR else UC_MIPS_REG_F0, value)
            elif pc == ANGLE:
                self.assertEqual((a, b, d), (value[0], value[1] & 0xFFFFFFFF, value[2]))
                c.mem_write(e, struct.pack(">3f", 1, -2, 3))
            elif pc == FLARE:
                self.assertEqual((b, d, e, stack[0]), (0, 0, mode, identity))
                self.assertEqual(c.mem_read(a, 92) + c.mem_read(a + 96, 4), value)
            elif pc == SPARK:
                self.assertEqual((b, d, e, *stack[:2]), (3, 255, 0, mode, identity))
                self.assertEqual(
                    b"".join(c.mem_read(a + i, j - i) for i, j in RANGES), value
                )
            else:
                self.assertEqual((c.mem_read(a, 5), c.mem_read(b, 12), d), value)
                self.assertEqual(
                    (e, *stack), (255, 255, 255, 255, 0, 0, mode, identity)
                )
                c.reg_write(UC_MIPS_REG_V0, 0x80112340)

        for addr in (IR, FR, ANGLE, FLARE, SPARK, END):
            cpu.mem_write(addr, words(0x03E00008, 0))
            cpu.hook_add(UC_HOOK_CODE, observe, None, addr, addr)
        counts = set()
        for pos, vel, scale, mode, identity, events in cases():
            counts.add(sum(pc == SPARK for pc, _ in events))
            expected = iter(events)
            cpu.mem_write(0x100000, struct.pack(">6f", *pos, *vel))
            cpu.mem_write(sp + 16, words(identity))
            for j, v in enumerate((0x100000, 0x10000C, bits(scale), mode)):
                cpu.reg_write(UC_MIPS_REG_A0 + j, v)
            cpu.reg_write(UC_MIPS_REG_SP, sp)
            cpu.reg_write(UC_MIPS_REG_RA, ENTRY + 2048)
            cpu.emu_start(ENTRY, ENTRY + 2048, count=3000)
            self.assertEqual(cpu.reg_read(UC_MIPS_REG_PC), ENTRY + 2048)
            self.assertEqual(cpu.reg_read(UC_MIPS_REG_SP), sp)
            self.assertEqual(cpu.reg_read(UC_MIPS_REG_V0), 0x80112340)
            self.assertIsNone(next(expected, None))
        self.assertEqual(counts, set(range(5, 13)))
