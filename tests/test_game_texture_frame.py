"""Check texture frame selection, render tiles and inline color palettes."""

import random
import struct
import unittest
from pathlib import Path

ENTRY = 0x150950D4
RESOLVE = 0x1510D0EC
TABLES = bytes.fromhex("03010000 02010000 01010202 02020203")


def cases():
    rng = random.Random(825)
    for i in range(768):
        fmt = i % 6
        size = i // 6 % 4
        image = [0x4123, 0xFFFFFFF, 0x10000000, 0x80000000, 0x80123456, 0x321][
            i // 24 % 6
        ]
        resolved = 0x80000000 if image == 0x321 else 0x80122200
        width, height = rng.choices([1, 2, 3, 4, 15, 16, 31, 64, 128, 256], k=2)
        desc = (image, width, height, fmt, size, rng.choice([0, 1, 128]))
        args = (
            rng.randrange(512),
            rng.randrange(8),
            rng.randrange(6),
            rng.randrange(4),
            rng.randrange(4),
            rng.randrange(1024),
            rng.randrange(1024),
            rng.randrange(8),
        )
        yield desc, args, resolved


def expected(desc, args, resolved):
    image, w, h, fmt, size, animated = desc
    tmem, tile, frame, fraction, wrap, s, t, _ = args
    pixels = w * h
    samples = pixels + (pixels // 4 if fmt == 5 else 0)
    group = [4, 2, 1, 1][size]
    count = (samples + group - 1) // group
    base = resolved if image < 0x10000000 else image
    if animated and base != 0x80000000:
        base += frame * count * 2
    mode = (0 if fmt == 5 else fmt) << 21
    load = mode | (max(size, 2) << 19)
    words = [
        0xE7000000,
        0,
        0xFD000000 | load,
        base,
        0xF5000000 | load | tmem,
        0x7000000,
        0xF3000000,
        0x7000000 | (min(count - 1, 2047) << 12),
    ]
    width = w // 2 if size == 0 else w
    stride = width * (2 if size >= 2 else 1)
    masks = (
        (wrap << 18)
        | (max(1, (h - 1).bit_length()) << 14)
        | (wrap << 8)
        | (max(1, (w - 1).bit_length()) << 4)
    )
    for plane in range(2 if fmt == 5 else 1):
        row = width // 2 if plane else stride
        address = tmem + (width * h // 4 if plane else 0)
        config = 0x800000 if plane else mode | (size << 19)
        index = ((tile + plane) & 7) << 24
        start = ((4 * s + fraction) & 4095) << 12 | ((t if plane else 4 * t) & 4095)
        end = ((4 * (s + w - 1) + fraction) & 4095) << 12 | ((4 * (t + h - 1)) & 4095)
        words.extend(
            [
                0xF5000000 | config | (((row + 7) // 8) << 9) | (address & 511),
                index | masks,
                0xF2000000 | start,
                index | end,
            ]
        )
    if fmt == 2:
        words.extend(
            [
                0xFD100000,
                base + (pixels if size else pixels // 2),
                0xE6000000,
                0,
                0xF0000000,
                0x6000000 | ((255 if size else 15) << 14),
            ]
        )
    return words, base, 0x8000 if fmt == 2 else 0


class TextureFrameTest(unittest.TestCase):
    def test_texture_frame(self):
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

        code = linked(ENTRY, 1384)
        self.assertEqual(code, rom.read_bytes()[0xC2584:0xC2AEC])
        self.assertEqual(linked(0x8009DEB0, 16), TABLES)
        cpu = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        cpu.mem_map(0, 0x200000)
        cpu.mem_map(0x15000000, 0x200000)
        cpu.mem_write(ENTRY, code)
        cpu.mem_write(0x9DEB0, TABLES)
        cpu.mem_write(RESOLVE, struct.pack(">II", 0x03E00008, 0))
        out, tex, sp = 0x100000, 0x110000, 0x180000

        def resolve(c, pc, size, data):
            calls.append(tuple(c.reg_read(UC_MIPS_REG_A0 + j) for j in range(4)))
            self.assertEqual(c.reg_read(UC_MIPS_REG_SP), sp - 144)
            self.assertEqual(c.mem_read(0xD2CA0, 4), struct.pack(">I", desc[0]))
            c.reg_write(UC_MIPS_REG_V0, resolved)

        cpu.hook_add(UC_HOOK_CODE, resolve, None, RESOLVE, RESOLVE)
        for desc, args, resolved in cases():
            calls = []
            words, base, lut = expected(desc, args, resolved)
            cpu.mem_write(tex, struct.pack(">IHHBBBx", *desc))
            cpu.mem_write(sp + 16, struct.pack(">6I", *args[2:]))
            cpu.mem_write(out, b"\xcc" * 80)
            cpu.mem_write(0xD2C9C, b"\xcc" * 8)
            for j, v in enumerate((out, tex, *args[:2])):
                cpu.reg_write(UC_MIPS_REG_A0 + j, v)
            cpu.reg_write(UC_MIPS_REG_SP, sp)
            cpu.reg_write(UC_MIPS_REG_RA, ENTRY + 2048)
            cpu.emu_start(ENTRY, ENTRY + 2048, count=1000)
            self.assertEqual(cpu.reg_read(UC_MIPS_REG_PC), ENTRY + 2048)
            self.assertEqual(cpu.reg_read(UC_MIPS_REG_SP), sp)
            self.assertEqual(
                calls, [(desc[0], 0, args[-1], 0)] if desc[0] < 0x10000000 else []
            )
            self.assertEqual(cpu.reg_read(UC_MIPS_REG_V0), out + len(words) * 4)
            self.assertEqual(cpu.mem_read(0xD2C9C, 8), struct.pack(">II", lut, base))
            self.assertEqual(
                cpu.mem_read(out, 80),
                struct.pack(">" + "I" * len(words), *words).ljust(80, b"\xcc"),
                (desc, args),
            )
