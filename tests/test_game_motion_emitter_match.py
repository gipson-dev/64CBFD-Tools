"""Exercise emitter timing and spawn arguments with deterministic MIPS helpers."""
import struct
import unittest
from itertools import product
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

ENTRY, SP, SOURCE = 0x15189A00, 0x220000, 0x180000
GATE, RNG, UNIT, TRIG, CREATE, COPY = (
    0x151464B8, 0x150ADA20, 0x150ADA68, 0x151423D8, 0x15147DA0, 0x10022EC0)


class MotionEmitterTests(unittest.TestCase):
    def test_emitter(self):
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

        retail = read(ENTRY, 1212)
        self.assertEqual(retail, rom[0x1B6EB0:0x1B736C])
        self.assertEqual(rom[0x2304B0:0x2304B4], struct.pack(">I", ENTRY))
        constants = read(0x800A73A0, 8)
        self.assertEqual(constants, struct.pack(">ff", 2500000, -10000))
        u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0, 0x400000)
        u.mem_map(0x10000000, 0x30000)
        u.mem_map(0x15000000, 0x200000)
        u.mem_write(ENTRY, retail)
        u.mem_write(0xA73A0, constants)

        def put(p, fmt, *values):
            u.mem_write(p, struct.pack(">"+fmt, *values))

        def get(p, fmt):
            return struct.unpack(">"+fmt, u.mem_read(p, struct.calcsize(">"+fmt)))

        def helper(cpu, pc, size, data):
            calls.append(pc)
            a, b, c, d = (cpu.reg_read(UC_MIPS_REG_A0+i) for i in range(4))
            result = 0
            if pc == GATE:
                self.assertEqual(a, 0x170000)
                result = int(gate == 2)
            elif pc == RNG:
                result = 7
            elif pc in (UNIT, TRIG):
                result = 0x3F000000
                if pc == TRIG:
                    angles.append(a)
            elif pc == CREATE:
                args = get(cpu.reg_read(UC_MIPS_REG_SP)+16, "11I")
                self.assertEqual((c, d, *args[:7], *args[8:]),
                                 (8, 1, enabled*10, 0, 0, 0, 0, 0, 0, 0, 11, 17))
                self.assertEqual(get(args[7], "7I2B"), (0, 1, 0x160600, 3, 34, 128, 32, 0, 7))
                self.assertEqual(get(a, "3f2hIxB"), (12, 23, 34, 13, 5, 1, 6))
                self.assertEqual(get(b, "6f4B2h"), (4, 2, -4, 2, 9, -10000, 72, 3, 255, 23, 16, 15))
                result = 0x190000 if child else 0
            elif pc == COPY:
                self.assertEqual((a, c), (0x1A0048, 4))
                cpu.mem_write(a, bytes(cpu.mem_read(b, c)))
            cpu.reg_write(UC_MIPS_REG_V0, result)

        for pc in (GATE, RNG, UNIT, TRIG, CREATE, COPY):
            put(pc, "II", 0x03E00008, 0x44820000 if pc in (UNIT, TRIG) else 0)
            u.hook_add(UC_HOOK_CODE, helper, begin=pc, end=pc)
        put(0x190098, "I", 0x1A0000)
        put(0xDBFF0, "I", 0x1B0000)
        put(0xBE630, "BB", 2, 1)
        put(0xBE9E4, "I", 2)
        put(0xBE9A4, "f", 1)
        put(0x1B0000+2*0x9A0+0x2F8, "3f", 1510, 520, 30)
        for gate, age, last, amount, enabled, child in product(
                range(3), (1, 2), (-1, 0, 1), (0, 0.25, 2.5), range(2), range(2)):
            calls, angles = [], []
            put(0x82FA0, "i", last)
            put(0x1B0000+0x9A0+0x2F8, "3f", 10, 20, 30)
            put(0x1A0048, "f", 55)
            put(SOURCE+1, "B", 17)
            put(SOURCE+12, "B", 11)
            put(SOURCE+16, "4h12f2h2f2h2i", 30, 2, 40, 3, 10, 20, 30, 4, 6, 8,
                6, 4, 0.5, 1, 3, 2, 20, 3, 7, 4, 10, 3, 3, 3)
            put(SOURCE+96, "hxxffIB", age, amount, -5, 0x170000 if gate else 0, enabled)
            expected = [GATE] if gate else []
            count = 0
            if gate != 2:
                age -= 2
                if age >= 0 or last == 1:
                    expected.append(UNIT)
                    amount += 1
                    while amount > 1:
                        expected.extend([RNG, UNIT, UNIT, RNG, RNG, UNIT, TRIG, TRIG,
                                         TRIG, TRIG, UNIT, RNG, RNG, CREATE])
                        if child:
                            expected.append(COPY)
                        count += 1
                        amount -= 1
                if age < 0:
                    age += 50
            u.reg_write(UC_MIPS_REG_SP, SP)
            u.reg_write(UC_MIPS_REG_RA, ENTRY+2048)
            u.reg_write(UC_MIPS_REG_A0, SOURCE)
            u.emu_start(ENTRY, ENTRY+2048, count=5000)
            self.assertEqual(u.reg_read(UC_MIPS_REG_PC), ENTRY+2048)
            self.assertEqual(u.reg_read(UC_MIPS_REG_SP), SP)
            self.assertEqual(calls, expected)
            self.assertEqual(angles, [30, 222, 43, 235]*count)
            self.assertEqual(get(SOURCE+96, "hxxf"), (age, amount))
            self.assertEqual(get(0x1A0048, "f"), (-5 if child and count else 55,))
