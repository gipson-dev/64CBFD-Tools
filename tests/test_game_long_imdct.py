"""Verify long-block synthesis against the 18-coefficient IMDCT definition."""
import math
import random
import struct
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

ENTRY, SP = 0x151F8CF0, 0x220000
INPUT, OUTPUT, HISTORY = 0x180000, 0x180100, 0x180200


def f32(value):
    return struct.unpack(">f", struct.pack(">f", value))[0]


class LongBlockTests(unittest.TestCase):
    def test_long_blocks(self):
        try:
            from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32, UC_HOOK_CODE
            from unicorn.mips_const import (UC_MIPS_REG_A0, UC_MIPS_REG_RA, UC_MIPS_REG_SP,
                                            UC_MIPS_REG_PC)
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


        code = read(ENTRY, 3840)
        self.assertEqual(code, rom[0x2261A0:0x2270A0])
        constants = read(0x800B0C50, 268)
        self.assertEqual(constants, rom[0x255710:0x25581C])
        for pos in (0x225044, 0x2251AC):
            self.assertEqual(read(pos + 0x15000000 - 0x2D4B0, 4), rom[pos:pos+4])
            self.assertEqual(rom[pos:pos+4], struct.pack(">I", 0x0C000000 | ((ENTRY >> 2) & 0x3FFFFFF)))
        u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0, 0x400000)
        u.mem_map(0x15000000, 0x200000)
        u.mem_write(ENTRY, code)
        u.mem_write(0xB0C50, constants)
        rng = random.Random(ENTRY)
        covered = set()
        u.hook_add(UC_HOOK_CODE, lambda cpu, pc, size, data: covered.add(pc))
        basis = [[math.cos(math.pi / 72 * (2*i+19) * (2*k+1)) for k in range(18)] for i in range(36)]
        for case in range(512):
            band = case % 32
            samples = [float(i == case//2) if case < 38 else rng.randint(-256, 256)/256 for i in range(18)]
            history = [0.0 if case < 38 else rng.randint(-128, 128)/128 for _ in range(18)]
            window = [1.0 if case < 38 else rng.randint(-128, 128)/128 for _ in range(36)]
            guard = bytes([165])*16
            for addr, values in zip((INPUT, OUTPUT, HISTORY), (samples, [99.0]*18, history)):
                u.mem_write(addr-16, guard+struct.pack(">18f", *values)+guard)
            u.mem_write(SP-160, bytes([165])*176)
            u.mem_write(SP+16, struct.pack(">I", 0x180300))
            u.mem_write(0x180300, struct.pack(">36f", *window))
            u.reg_write(UC_MIPS_REG_SP, SP)
            for i, arg in enumerate((INPUT, band, OUTPUT, HISTORY)):
                u.reg_write(UC_MIPS_REG_A0+i, arg)
            u.reg_write(UC_MIPS_REG_RA, ENTRY+4096)
            u.emu_start(ENTRY, ENTRY+4096, count=2000)
            self.assertEqual(u.reg_read(UC_MIPS_REG_PC), ENTRY+4096)
            self.assertEqual(u.reg_read(UC_MIPS_REG_SP), SP)
            for addr in (SP-160, SP, INPUT-16, INPUT+72, OUTPUT-16, OUTPUT+72, HISTORY-16, HISTORY+72):
                self.assertEqual(bytes(u.mem_read(addr, 16)), guard)
            self.assertEqual(bytes(u.mem_read(0x180300, 144)), struct.pack(">36f", *window))
            work = [w * sum(x*c for x, c in zip(samples, row)) for w, row in zip(window, basis)]
            expected = [(v+h)*(-1 if band & i & 1 else 1) for i, (v, h) in enumerate(zip(work, history))]
            for i in range(17, 0, -1):
                samples[i] = f32(samples[i] + samples[i-1])
            for i in range(17, 2, -2):
                samples[i] = f32(samples[i] + samples[i-2])
            self.assertEqual(bytes(u.mem_read(INPUT, 72)), struct.pack(">18f", *samples))
            actual = [v for p in (OUTPUT, HISTORY) for v in struct.unpack(">18f", u.mem_read(p, 72))]
            for result, value in zip(actual, expected + work[18:]):
                self.assertAlmostEqual(result, value, delta=0.00001, msg=str(case))
        self.assertEqual(covered, set(range(ENTRY, ENTRY+3832, 4)))
