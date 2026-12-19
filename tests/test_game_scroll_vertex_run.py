"""Check the paired texture-scroll display-list scanner against generated runs."""

import itertools
import random
import struct
import unittest
from pathlib import Path

P = struct.pack
U = struct.unpack
entry = 0x1510BF60


class ScrollRunTest(unittest.TestCase):
    def test_vertex_run(self):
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
        if (
            not (root / "build/conker.us.elf").exists()
            or not (root / "conker.us.bin").exists()
        ):
            self.skipTest("Requires local build and retail image")
        elf = (root / "build/conker.us.elf").read_bytes()
        off = elf_slot_offset(elf, entry, 1356)
        code = elf[off : off + 1356]
        self.assertEqual(code, (root / "conker.us.bin").read_bytes()[0x139410:0x13995C])
        c = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        c.mem_map(0, 0x220000)
        c.mem_map(0x15000000, 0x200000)
        c.mem_write(entry, code)
        dl, out, base, sp = 0x100000, 0x101000, 0x110000, 0x190000
        tex = 0x12340000

        def hook(c, pc, size, user):
            a, b, d, e = [c.reg_read(UC_MIPS_REG_A0 + i) for i in range(4)]
            self.assertEqual((a, d, e), (7, 3, 0))
            c.mem_write(b, P(">I", 88))
            c.mem_write(0xB0E58 + 28, P(">I", tex))
            calls.append(1)
            c.reg_write(UC_MIPS_REG_PC, c.reg_read(UC_MIPS_REG_RA))

        c.hook_add(UC_HOOK_CODE, hook, begin=0x1510D0EC, end=0x1510D0EC)
        rng = random.Random(141)

        def cmd(op, w=0):
            return P(">II", op << 24, w)

        for mode, skip, form, stop, seed in itertools.product(
            range(7), [0, 1, 2], range(3), [0, 1], range(48)
        ):
            calls = []
            c.mem_write(0xB0E58 + 28, bytes(4))
            c.mem_write(out, b"\xcc" * 4)
            c.mem_write(sp - 256, b"\xaa" * 256)
            fd = cmd(253, tex)
            vertices = cmd(1, base)
            more = cmd(1, base + 512)
            prefix = cmd(253, 11) + fd * skip
            indices = rng.choices(range(3, 32), k=[3, 6, 12][form])
            if form < 2:
                tri = bytes(
                    [5 + form]
                    + [i * 2 for i in indices[:3]]
                    + [0]
                    + [i * 2 for i in indices[3:]]
                    + [0] * (3 if not form else 0)
                )
            else:
                w = sum(i << (25 - 5 * j) for j, i in enumerate(indices[:6])) | (
                    (indices[11] & 3) << 30
                )
                u = (
                    (1 << 28)
                    | (indices[6] << 10)
                    | (indices[7] << 5)
                    | indices[8]
                    | (indices[9] << 23)
                    | (indices[10] << 18)
                    | ((indices[11] >> 2) << 15)
                )
                tri = P(">II", u, w)
            end = cmd(223) if stop else cmd(253, 1)
            if mode == 0:
                data = prefix + cmd(223)
                expect = (0, 0)
            elif mode == 1:
                data = prefix + fd + cmd(0) + vertices + tri + end
                expect = (max(indices) + 1, base)
            elif mode == 2:
                data = prefix + cmd(0) + vertices + fd + tri + end
                expect = (max(indices) - min(indices) + 1, base + 16 * min(indices))
            elif mode == 3:
                data = prefix + fd + cmd(0) + vertices + tri + more + tri + end
                expect = (max(indices) + 33, base)
            elif mode == 4:
                data = (
                    prefix
                    + cmd(0)
                    + vertices
                    + cmd(253, 13)
                    + cmd(253, 14)
                    + fd
                    + tri
                    + end
                )
                expect = (max(indices) - min(indices) + 1, base + 16 * min(indices))
            elif mode == 5:
                data = (
                    prefix
                    + cmd(0)
                    + vertices
                    + fd
                    + tri
                    + bytes([5, 0, 62, 4, 0, 0, 0, 0])
                    + end
                )
                expect = (32 - min(indices), base + 16 * min(indices))
            else:
                data = (
                    prefix
                    + fd
                    + cmd(0)
                    + vertices
                    + tri
                    + cmd(0)
                    + bytes([6, 2, 4, 6, 0, 8, 10, 62])
                    + end
                )
                expect = (32, base)
            c.mem_write(dl, data)
            for i, v in enumerate((dl, 7, out, skip)):
                c.reg_write(UC_MIPS_REG_A0 + i, v)
            c.reg_write(UC_MIPS_REG_SP, sp)
            c.reg_write(UC_MIPS_REG_RA, 0x15000000)
            c.emu_start(entry, 0x15000000, count=4000)
            self.assertEqual((c.reg_read(UC_MIPS_REG_PC), calls), (0x15000000, [1]))
            got = (c.reg_read(UC_MIPS_REG_V0), U(">I", c.mem_read(out, 4))[0])
            self.assertEqual(got, expect, (mode, skip, form, stop, seed, indices))
            self.assertEqual(c.reg_read(UC_MIPS_REG_SP), sp)
            self.assertEqual(bytes(c.mem_read(dl, len(data))), data)
