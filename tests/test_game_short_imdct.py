"""Compare the handwritten short-block transform with a rounded float model."""
import math
import random
import struct
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

ENTRY, SP = 0x151F9BF0, 0x220000
INPUT, OUTPUT, HISTORY = 0x180000, 0x180100, 0x180200


def f32(value):
    return struct.unpack(">f", struct.pack(">f", value))[0]


def transform(samples, parity, history, k):
    """Transform three windows, overlap at six-sample intervals and invert odd bands."""
    work = [0.0]*36
    for start in range(0, 18, 6):
        x = samples[start:start+6]
        for j in range(5, 0, -1):
            x[j] = f32(x[j] + x[j-1])
        x[5] = f32(x[5]+x[3])
        x[3] = f32(x[3]+x[1])
        samples[start:start+6] = x
        t = []
        for i in (0, 1):
            a = f32(x[i]+f32(x[i+4]*0.5))
            b = f32(x[i+2]*k[i])
            triple = [f32(a+b), f32(x[i]-x[i+4]), f32(a-b)]
            t.extend(triple if not i else triple[::-1])
        for i in range(3):
            odd = f32(t[5-i]*k[4-i])
            t[i], t[5-i] = f32(t[i]+odd), f32(t[i]-odd)
        t = [f32(v*k[i+5]) for i, v in enumerate(t)]
        window = [t[3], f32(t[4]*k[17]), f32(t[5]*k[18]), f32(t[5]*k[19]),
                  f32(t[4]*k[20]), f32(t[3]*k[21])]
        window[0] = f32(window[0]*k[22])
        window.extend(f32(t[j]*k[i]) for j, i in
                      [(2, 15), (1, 13), (0, 11), (0, 12), (1, 14), (2, 16)])
        for i, value in enumerate(window, start+6):
            work[i] = f32(work[i]+value)
    out = [f32(-v-h if parity & i & 1 else v+h)
           for i, (v, h) in enumerate(zip(work, history))]
    return samples, out, work[18:]


class ShortBlockTests(unittest.TestCase):
    def test_short_blocks(self):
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


        code = read(ENTRY, 1344)
        self.assertEqual(code, rom[0x2270A0:0x2275E0])
        constants = read(0x800B0D5C, 92)
        self.assertEqual(constants, rom[0x25581C:0x255878])
        k = struct.unpack(">23f", constants)
        # Check each basis vector against the direct windowed IMDCT formula.
        for j in range(6):
            basis = [float(i == j) for i in range(18)]
            _, first, tail = transform(basis, 0, [0.0]*18, k)
            for i, value in enumerate((first+tail)[6:18]):
                angle = math.pi/6*(i+3.5)*(j+0.5)
                self.assertAlmostEqual(value, math.cos(angle)*math.sin(math.pi/12*(i+0.5)), delta=3e-7)
        for pos in (0x224FC0, 0x225110):
            self.assertEqual(rom[pos:pos+4], struct.pack(">I", 0x0C000000 | ((ENTRY >> 2) & 0x3FFFFFF)))
        u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0, 0x400000)
        u.mem_map(0x15000000, 0x200000)
        u.mem_write(ENTRY, code)
        u.mem_write(0xB0D5C, constants)
        rng = random.Random(ENTRY)
        covered = set()
        u.hook_add(UC_HOOK_CODE, lambda cpu, pc, size, data: covered.add(pc))
        for case in range(512):
            band = case % 32
            samples = [float(i == case//2) if case < 38 else rng.randint(-32768, 32767)/256 for i in range(18)]
            history = [0.0 if case < 38 else rng.randint(-8192, 8191)/128 for _ in range(18)]
            guard = bytes([165])*16
            for addr, values in zip((INPUT, OUTPUT, HISTORY), (samples, [99.0]*18, history)):
                u.mem_write(addr-16, guard+struct.pack(">18f", *values)+guard)
            expected = transform(samples, band, history, k)
            u.mem_write(SP-224, bytes([165])*240)
            u.reg_write(UC_MIPS_REG_SP, SP)
            for i, arg in enumerate((INPUT, band, OUTPUT, HISTORY)):
                u.reg_write(UC_MIPS_REG_A0+i, arg)
            u.reg_write(UC_MIPS_REG_RA, ENTRY+2048)
            u.emu_start(ENTRY, ENTRY+2048, count=3000)
            self.assertEqual(u.reg_read(UC_MIPS_REG_PC), ENTRY+2048)
            self.assertEqual(u.reg_read(UC_MIPS_REG_SP), SP)
            for addr in (SP-224, SP):
                self.assertEqual(bytes(u.mem_read(addr, 16)), guard)
            for addr, values in zip((INPUT, OUTPUT, HISTORY), expected):
                self.assertEqual(bytes(u.mem_read(addr-16, 104)), guard+struct.pack(">18f", *values)+guard,
                                 (case, addr))
        self.assertEqual(covered, set(range(ENTRY, ENTRY+1332, 4)))
