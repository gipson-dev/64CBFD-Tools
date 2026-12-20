"""Check MP3 granule dispatch, overlap clearing and output ordering."""

import struct
import unittest
from pathlib import Path

from tools.tests.test_game_region_emission import words

ENTRY = 0x151F78B4
READ, REGIONS, SCALE, STEREO, PREP, SHORT, LONG, COPY, ZERO = (
    0x151F7F60,
    0x151F63C4,
    0x151F42E8,
    0x151F6970,
    0x151F6B28,
    0x151F9BF0,
    0x151F8CF0,
    0x10023A10,
    0x100226F0,
)


class Mp3GranuleTest(unittest.TestCase):
    def test_decode(self):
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

        code = linked(ENTRY, 1708)
        self.assertEqual(code, rom.read_bytes()[0x224D64:0x225410])
        cpu = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        cpu.mem_map(0, 0x200000)
        cpu.mem_map(0x15000000, 0x200000)
        cpu.mem_map(0x10022000, 0x2000)
        cpu.mem_write(ENTRY, code)

        sp, base = 0x180000, 0x100000

        def hook(cpu, addr, size, data):
            a, b, c, d = [cpu.reg_read(UC_MIPS_REG_A0 + i) for i in range(4)]
            if addr == READ:
                cpu.reg_write(UC_MIPS_REG_V0, count)
                calls.append((addr, a))
            elif addr == STEREO:
                calls.append((addr, a, b))
            elif addr in (SHORT, LONG):
                channel = (a - base - 0x4F64) // 2304
                window = (
                    0
                    if addr == SHORT
                    else int.from_bytes(cpu.mem_read(sp - 2392 + 16, 4), "big")
                )
                calls.append((addr, a, b, d, window))
                cpu.mem_write(
                    c,
                    struct.pack(
                        ">18f",
                        *(
                            (channel * 2000 + b * 32 + i - 1023.5) / 2048
                            for i in range(18)
                        ),
                    ),
                )
            elif addr == COPY:
                calls.append((addr, a, c))
                cpu.mem_write(b, bytes(cpu.mem_read(a, c)))
            elif addr == ZERO:
                calls.append((addr, a, b))
                cpu.mem_write(a, bytes(b))
            else:
                calls.append((addr, a, b, c))

        for fn in (READ, REGIONS, SCALE, STEREO, PREP, SHORT, LONG, COPY, ZERO):
            cpu.mem_write(fn, words(0x03E00008, 0))
            cpu.hook_add(UC_HOOK_CODE, hook, begin=fn, end=fn)
        for index in range(90):
            calls = []
            count = 0 if index < 2 else 3 if index < 4 else 10
            slot = index % 6 if (index // 5) % 3 < 2 else index % 5
            channels = (index // 5) % 3
            active = (0, 18, 37, 300, 576)[index // 15 % 5]
            state = bytearray(0x9000)

            def put(offset, v, state=state):
                struct.pack_into(">I", state, offset, v)

            for offset, v in (
                (0x3BA0, slot),
                (0x3BF4, 5),
                (0x3F8C, channels),
                (0x465C, active),
                (0x2020, 99),
            ):
                put(offset, v)
            modes = [index % 5, (index + 2) % 5]
            for ch, mode in enumerate(modes):
                put(0x3C98 + 4 * ch, int(mode != 0))
                put(0x3CA0 + 4 * ch, min(mode, 3) if mode != 4 else 2)
                put(0x3CA8 + 4 * ch, int(mode == 4))
            struct.pack_into(">1152f", state, 0x6A64, *([1.5] * 1152))
            cpu.mem_write(base, bytes(state))
            for reg, val in (
                (UC_MIPS_REG_A0, base),
                (UC_MIPS_REG_SP, sp),
                (UC_MIPS_REG_RA, ENTRY + 2048),
            ):
                cpu.reg_write(reg, val)
            cpu.emu_start(ENTRY, ENTRY + 2048, count=60000)
            self.assertEqual(cpu.reg_read(UC_MIPS_REG_V0), int(bool(count)))
            self.assertEqual(cpu.reg_read(UC_MIPS_REG_SP), sp)
            expected = [(READ, base)]
            if count:
                put(0x2020, ((count - 5) * 8) & 0xFFFFFFFF)
            if count >= 5:
                for ch in range(channels):
                    expected.extend([(REGIONS, base, 0, ch), (SCALE, base, 0, ch)])
                expected.append((STEREO, base, 0))
                bands = 32 if modes[0] in (2, 4) else max(2, (active + 17) // 18)
                for ch in range(channels):
                    expected.append((PREP, base, 0, ch))
                    for band in range(32):
                        off = 2304 * ch + 72 * band
                        overlap = base + 0x6A64 + off
                        if band < bands:
                            mode = modes[ch]
                            if mode == 4:
                                mode = 0 if band < 2 else 2
                            expected.append(
                                (
                                    SHORT if mode == 2 else LONG,
                                    base + 0x4F64 + off,
                                    band,
                                    overlap,
                                    0 if mode == 2 else 0x800E0E38 + 144 * mode,
                                )
                            )
                        else:
                            expected.extend([(COPY, overlap, 72), (ZERO, overlap, 72)])
                            state[0x6A64 + off : 0x6A64 + off + 72] = bytes(72)
                    values = [
                        int(ch * 2000 + b * 32 + i - 1023.5) if b < bands else 3072
                        for i in range(18)
                        for b in range(32)
                    ]
                    struct.pack_into(
                        ">580h",
                        state,
                        0x2070 + 1160 * (slot + ch),
                        16,
                        0,
                        -16,
                        0,
                        *values,
                    )
            self.assertEqual(calls, expected, index)
            actual = cpu.mem_read(base, len(state))
            self.assertIsNone(
                next(
                    (
                        (index, i, x, y)
                        for i, (x, y) in enumerate(zip(actual, state))
                        if x != y
                    ),
                    None,
                )
            )
