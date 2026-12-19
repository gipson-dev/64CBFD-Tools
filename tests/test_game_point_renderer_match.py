"""Run the handwritten point renderer on a big-endian MIPS64 guest."""
import random
import struct
import unittest
from pathlib import Path
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

class PointRendererTests(unittest.TestCase):

    def test_point_renderer(self):
        try:
            from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS64
            from unicorn.mips_const import UC_MIPS_REG_S0, UC_MIPS_REG_GP, UC_MIPS_REG_FP, UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_SP, UC_MIPS_REG_RA, UC_MIPS_REG_PC, UC_MIPS_REG_V0
        except ImportError:
            self.skipTest('Requires Unicorn with MIPS64 support')
        root = Path(__file__).resolve().parents[2] / 'conker'
        image = root / 'build/conker.us.elf'
        binary = root / 'conker.us.bin'
        if not image.exists() or not binary.exists():
            self.skipTest('Requires local production ELF and retail image')
        elf = image.read_bytes()
        offset = elf_slot_offset(elf, 0x150fb4c0, 1024)
        slot = elf[offset:offset + 1024]
        self.assertEqual(slot, binary.read_bytes()[0x128970:0x128d70])
        u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS64 | UC_MODE_BIG_ENDIAN)
        entry = 0x150fb4c0
        u.mem_map(0, 0x400000)
        u.mem_map(0x15000000, 0x200000)
        u.mem_write(entry, slot)

        def put(a, v):
            u.mem_write(a, struct.pack('>I', v))
        m = 0x160000
        sp = 0x220000
        out = 0x170000
        pts = 0x180000
        view = 0x190000
        put(0xdbe80, pts)
        put(0xbe628, view)
        put(0x82fa4, 0)
        u.mem_write(m, struct.pack('>16f', 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0))
        u.mem_write(view + 4, struct.pack('>4f', 320, 240, 160, 120))
        saved = [UC_MIPS_REG_S0 + i for i in range(8)] + [UC_MIPS_REG_GP, UC_MIPS_REG_FP]
        rng = random.Random(780)
        for case in range(64):
            start = out + 8 * (case % 2)
            dst = start + (start & 8)
            table = bytearray(64004)
            expected = bytearray()
            for index in [0, 1, 2, 3, 4, 5, 6, 7, 7999]:
                x, y, z = [(0, 0, 203), (0, 0, 204), (-256, 0, 256), (256, 0, 256), (0, 256, 256), (0, -256, 256), (1, 2, 256), (-5, -3, 256), (7, 9, 256)][min(index, 8)]
                if case >= 8:
                    x, y, z = (2 * rng.randrange(-150, 151), 2 * rng.randrange(-150, 151), 256)
                color = (case + index) % 5
                alpha = rng.randrange(256)
                for j, f in enumerate((x, y, z)):
                    raw = struct.pack('>f', f)
                    assert raw[2:] == bytes(2)
                    table[index * 8 + 2 * j:index * 8 + 2 * j + 2] = raw[:2]
                table[index * 8 + 6:index * 8 + 8] = bytes((color, alpha))
                if z <= 203:
                    continue
                sx = 160 + 160 * x / z
                sy = 120 - 120 * y / z
                if not (0 <= sx < 320 and 0 <= sy < 240):
                    continue
                ix, iy = (int(sx), int(sy))
                fx, fy = (sx - ix, sy - iy)
                rgb = [0xffcdcd00, 0xcdd3ff00, 0xdafbdc00, 0xffffff00, 0xffffff00][color]
                for dx, dy in [(0, 0), (1, 0), (1, 1), (0, 1)]:
                    weight = round(alpha * (fy if dy else 1 - fy) * (fx if dx else 1 - fx))
                    pos = (ix + dx << 14) + 4 * (iy + dy)
                    expected.extend(struct.pack('>4I', 0xfa000000, rgb | weight, 0xf6004004 + pos, pos))
            u.mem_write(pts, bytes(table))
            u.mem_write(out - 16, b'Z' * 1024)
            for r in saved:
                u.reg_write(r, 0x200000 + r)
            for r, v in [(UC_MIPS_REG_A0, 0xffffffff80000000 + start), (UC_MIPS_REG_A1, m), (UC_MIPS_REG_SP, sp), (UC_MIPS_REG_RA, entry + 1024)]:
                u.reg_write(r, v)
            u.emu_start(entry, entry + 1024, count=0x7a120)
            assert u.reg_read(UC_MIPS_REG_PC) == entry + 1024
            assert u.reg_read(UC_MIPS_REG_V0) == 0xffffffff80000000 + dst + len(expected)
            assert u.mem_read(start - 8, 16 + dst - start + len(expected)) == b'Z' * 8 + bytes(dst - start) + expected + b'Z' * 8
            assert u.reg_read(UC_MIPS_REG_SP) == sp and all((u.reg_read(r) == 0x200000 + r for r in saved))
