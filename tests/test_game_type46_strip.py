"""Check the type-46 strip callback against a rounded single-precision model."""
import math
import random
import struct
import unittest
from pathlib import Path
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.tests.game_quad_compiler import compiler_words

def f32(x):
    return struct.unpack('>f', struct.pack('>f', x))[0]

def strip(record, eye, offset, width):
    a = struct.unpack_from('>3f', record, 24)
    b = struct.unpack_from('>3f', record, 36)
    segment = [f32(x - y) for x, y in zip(b, a)]
    sight = [f32(x - y) for x, y in zip(b, eye)]
    cross = [f32(f32(segment[j] * sight[k]) - f32(segment[k] * sight[j])) for j, k in [(1, 2), (2, 0), (0, 1)]]
    x, y, z = [f32(v * v) for v in cross]
    squared = f32(f32(x + y) + z)
    scale = f32(width / f32(math.sqrt(squared))) if squared else 0
    side = [f32(v * scale) for v in cross]
    length = int(f32(struct.unpack_from('>f', record, 192)[0] * struct.unpack_from('>f', record, 52)[0]) * 64) & 0xffff
    for base, sign, u, v in [(b, 1, 0, 0), (b, -1, 960, 0), (a, -1, 960, length), (a, 1, 0, length)]:
        struct.pack_into('>hhh', record, offset, *[int(f32(coord + sign * delta)) for coord, delta in zip(base, side)])
        struct.pack_into('>HH', record, offset + 8, u, v)
        offset += 16

class StripTests(unittest.TestCase):

    def test_strip(self):
        try:
            import unicorn
        except ImportError:
            self.skipTest('Requires Unicorn')
        root = Path(__file__).resolve().parents[2] / 'conker'
        image = root / 'build/conker.us.elf'
        binary = root / 'conker.us.bin'
        if not image.exists() or not binary.exists():
            self.skipTest('Requires local ELF and retail image')
        rom = binary.read_bytes()
        elf = image.read_bytes()

        def read(addr, size):
            pos = elf_slot_offset(elf, addr, size)
            return elf[pos:pos + size]
        E = 0x150c56a4
        code = read(E, 0x4e4)
        self.assertEqual(code, rom[0xf2b54:0xf3038])
        self.assertEqual(read(0x8008b4a8 + 70 * 52 + 8, 4), struct.pack('>I', E))
        self.assertEqual(read(0x800a0400, 4), rom[0x244ec0:0x244ec4])
        symbols = {name: row[1] for _, name, row, _ in symbol_rows(elf) if name}
        raw = compiler_words(root, 'game/generated_F2820', 'func_150C56A4', symbols)
        self.assertEqual(raw[129], 0x8FA300A0)
        for label, program in (('compiler', struct.pack('>313I', *raw)), ('linked', code)):
            with self.subTest(image=label):
                self.exercise(program, E, rom)

    def exercise(self, code, E, rom):
        from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
        from unicorn.mips_const import (UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2, UC_MIPS_REG_PC,
                                         UC_MIPS_REG_RA, UC_MIPS_REG_SP, UC_MIPS_REG_V0)
        G, R, V, SP = (0x110000, 0x120000, 0x130000, 0x180000)

        def pack(*a):
            return struct.pack('>' + len(a) * 'I', *a)
        u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0, 0x200000)
        u.mem_map(0x15000000, 0x200000)
        u.mem_write(E, code)

        def mem(a, b):
            u.mem_write(a & 0x1fffffff, b)
        mem(0x800a0400, rom[0x244ec0:0x244ec4])
        mem(0x800dbff0, pack(V))
        mem(0x800a4ac8, pack(0, 0, 0x1234, 0xa500))
        mem(0x800d2c9c, pack(0x410000))
        mem(0x800d9b68, bytes(range(32)))

        def hook(u, addr, size, data):
            args = [u.reg_read(UC_MIPS_REG_A0 + i) for i in range(4)]
            args.extend(struct.unpack('>7I', u.mem_read(u.reg_read(UC_MIPS_REG_SP) + 16, 28)))
            args = args[:data]
            if data != 3 or addr != 0x15142b7c:
                n = 9 if data == 11 else data - 1
                ptr = args[n]
                args[n] = u.mem_read(ptr, 1)[0]
                u.mem_write(ptr, b'\x00')
            calls.append((addr, *args))
            u.reg_write(UC_MIPS_REG_V0, args[0] + 8)
        for a, n in [(0x15142b7c, 3), (0x15142e24, 11), (0x15142c10, 6), (0x15142cf0, 8), (0x1513f4e4, 3), (0x15142fbc, 4)]:
            mem(a, pack(0x3e00008, 0))
            u.hook_add(UC_HOOK_CODE, hook, n, a, a)
        rng = random.Random(794)
        for i in range(512):
            calls = []
            view = i % 4
            mem(0x800be9c0, bytes([i >> 2 & 1]))
            mem(V + view * 0x9a0 + 0x5f0, pack(i >> 3 & 1))
            pts = [rng.uniform(-500, 500) for j in range(9)]
            if i % 7 == 0:
                pts[:3] = pts[3:6]
            if i % 11 == 0:
                pts[6:] = pts[3:6]
            mem(V + view * 0x9a0 + 760, struct.pack('>3f', *pts[6:]))
            mem(R, b'U' * 208)
            mem(R + 16, pack(int(i % 13 != 0)))
            mem(R + 24, struct.pack('>6f', *pts[:6]))
            mem(R + 52, struct.pack('>f', rng.random()))
            mem(R + 192, struct.pack('>f', rng.uniform(0, 500)))
            mem(G, b'\xcc' * 128)
            record = bytearray(u.mem_read(R, 208))
            dl = bytearray(u.mem_read(G, 128))
            offset = 64 + 64 * (i >> 2 & 1)
            active = i % 13 != 0
            if active:
                strip(record, struct.unpack('>3f', u.mem_read(V + view * 0x9a0 + 760, 12)), offset,
                      struct.unpack_from('>f', rom, 0x244ec0)[0])
                dl[48:72] = pack(0x1004008, R + offset, 0x5000204, 0, 0x5000406, 0)
            for reg, val in [(UC_MIPS_REG_SP, SP), (UC_MIPS_REG_RA, E + 0x800),
                             (UC_MIPS_REG_A0, G), (UC_MIPS_REG_A1, R), (UC_MIPS_REG_A2, view)]:
                u.reg_write(reg, val)
            u.emu_start(E, E + 0x800, count=600)
            self.assertEqual(u.reg_read(UC_MIPS_REG_PC), E + 0x800)
            self.assertEqual(u.reg_read(UC_MIPS_REG_SP), SP)
            self.assertEqual(u.reg_read(UC_MIPS_REG_V0), G + (72 if active else 0))
            self.assertEqual(u.mem_read(R, 208), record, i)
            self.assertEqual(u.mem_read(G, 128), dl, i)
            expected = []
            if active:
                tinted = i >> 3 & 1
                env = [16 + view * 3 + j for j in range(3)] if tinted else [0] * 3
                prim = [view * 3 + j for j in range(3)] if tinted else [0] * 3
                alpha = 255 if tinted else 0
                expected = [
                    (0x15142b7c, G, 1, 0x600),
                    (0x15142e24, G + 8, 0x80090de8, 0, 0, 0, 0, 54, 0, 0, 1, 3),
                    (0x15142c10, G + 16, *env, alpha, 0),
                    (0x15142cf0, G + 24, 242 if tinted else 0, 0, *prim, alpha, 0),
                    (0x1513f4e4, G + 32, 30 if tinted else 19, 0),
                    (0x15142fbc, G + 40, 0x492ca0, 0xb734, 0),
                ]
            self.assertEqual(calls, expected, i)
