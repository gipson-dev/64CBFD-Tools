"""Exercise the floor-impact callback with and without its scheduling guards."""
import struct
import unittest
from itertools import product
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

ENTRY = 0x1518AD20
RAND, UNIT, TRIG = 0x150ADA20, 0x150ADA68, 0x151423D8
SPAWN, RGB, SUBMIT = 0x15132A4C, 0x151429E0, 0x1518CA80
SOURCE, CHILD, STACK = 0x180000, 0x190000, 0x220000


class FloorImpactTests(unittest.TestCase):
    def test_fragments(self):
        try:
            from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32, UC_HOOK_CODE
            from unicorn.mips_const import (UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2,
                                            UC_MIPS_REG_A3, UC_MIPS_REG_RA, UC_MIPS_REG_SP,
                                            UC_MIPS_REG_V0, UC_MIPS_REG_PC)
        except ImportError:
            self.skipTest("Requires Unicorn")
        root = Path(__file__).resolve().parents[2] / "conker"
        image = root / "build/conker.us.elf"
        binary = root / "conker.us.bin"
        if not image.exists() or not binary.exists():
            self.skipTest("Requires local production ELF and retail image")
        elf, rom = image.read_bytes(), binary.read_bytes()

        def read(addr, size):
            pos = elf_slot_offset(elf, addr, size)
            return elf[pos:pos+size]

        retail = read(ENTRY, 1164)
        self.assertEqual(retail, rom[0x1B81D0:0x1B865C])
        self.assertEqual(rom[0x22E3DC:0x22E3E0], struct.pack(">I", ENTRY))
        data = struct.pack(">4f", .4, -1.3, .05, 511)
        self.assertEqual(read(0x800A73D0, 16), data)
        self.assertEqual(rom[0x24BE90:0x24BEA0], data)
        direct = list(struct.unpack(">291I", retail))
        direct[22:24] = [0x450000FD, 0x24030001]
        direct[24:27] = [direct[26], direct[24], direct[25]]
        direct[32:37] = direct[35:37] + direct[32:35]
        direct[274:277] = [0x10000001, 0x1825, 0x601025]
        u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0, 0x400000)
        u.mem_map(0x15000000, 0x200000)
        u.mem_write(0xA73D0, data)

        def helper(cpu, addr, length, unused):
            nonlocal spawned
            self.assertEqual(addr, order.pop(0))
            a, b, c, d = [cpu.reg_read(r) for r in (UC_MIPS_REG_A0, UC_MIPS_REG_A1,
                                                     UC_MIPS_REG_A2, UC_MIPS_REG_A3)]
            if addr == RAND:
                cpu.reg_write(UC_MIPS_REG_V0, integers.pop(0))
            elif addr in (UNIT, TRIG):
                if addr == TRIG:
                    self.assertEqual(a, angles.pop(0))
                    value = trig.pop(0)
                else:
                    value = samples.pop(0)
                cpu.reg_write(UC_MIPS_REG_V0, struct.unpack(">I", struct.pack(">f", value))[0])
            elif addr == SPAWN:
                self.assertEqual((b, c, d), (3, 255, 4))
                self.assertEqual(cpu.mem_read(cpu.reg_read(UC_MIPS_REG_SP)+16, 8), struct.pack(">II", 7, 12))
                p = cpu.mem_read(a, 124)
                self.assertEqual(p[:16], struct.pack(">4f", radius, .4, radius, radius))
                self.assertEqual(p[16:80], struct.pack(">16f", 90, 180, 270, 1, 1, 1,
                                                      3, 10, -5, 2.5, 5, -2.5, 12.5, -12.5, 0, -1.3))
                self.assertEqual(p[80:89], struct.pack(">IHHB", 0x9E8, 50, resource, 0))
                self.assertEqual(p[92:105], bytes(4)+bytes([255, 1, 2 if radius > .25 else 4])+bytes(6))
                self.assertEqual(p[106], 2)
                self.assertEqual(p[108:113], bytes(5))
                self.assertEqual(p[114:118], struct.pack(">HH", 1, 255))
                cpu.reg_write(UC_MIPS_REG_V0, CHILD+512*spawned if spawned % 2 == 0 else 0)
                spawned += 1
            elif addr == RGB:
                self.assertEqual(a, int(resource == 4))
                for ptr, v in zip((b, c, d), (7, 8, 9)):
                    cpu.mem_write(ptr, bytes([v]))
            else:
                self.assertEqual(b, 1)
                p = cpu.mem_read(a, 52)
                self.assertEqual(p[:12], struct.pack(">3f", 3, 10, -5))
                self.assertEqual(p[22:40], struct.pack(">9h", int(size*200), int(size*200),
                                                      int(25*size), int(25*size), 0, 0, 300+0xFFFFFFFF % 201, 0, 600))
                self.assertEqual(p[40:50], bytes([7, 8, 9]*2+[255, min(255, int(size*511)), 10, 0]))

        for addr in (RAND, UNIT, TRIG, SPAWN, RGB, SUBMIT):
            u.mem_write(addr, struct.pack(">II", 0x03E00008, 0x44820000 if addr in (UNIT, TRIG) else 0))
            u.hook_add(UC_HOOK_CODE, helper, begin=addr, end=addr)
        for code in (retail, struct.pack(">291I", *direct)):
            u.mem_write(ENTRY, code)
            u.ctl_remove_cache(ENTRY, ENTRY+1164)
            for y, size, resource, count in product((9, 10, 11), (.125, .5, 1, 2), (4, 5, 17), range(4, 8)):
                src = bytearray(0x174)
                src[1], src[12] = 12, 7
                struct.pack_into(">f", src, 16, size)
                struct.pack_into(">3f", src, 56, 3, y, -5)
                struct.pack_into(">H", src, 102, resource)
                struct.pack_into(">f", src, 368, 10)
                u.mem_write(SOURCE, bytes(src))
                u.mem_write(CHILD, bytes(4096))
                spawned = 0
                radius = size * .25 + .05
                order = ([RAND] + ([UNIT, RAND, RAND, UNIT]+[TRIG]*4+[UNIT]*5+[SPAWN])*count +
                         [UNIT, RAND, RGB, RGB, SUBMIT]) if y < 10 else []
                integers = [count-4] + [263, 33]*count + [0xFFFFFFFF]
                angles = [199, 7, 159, 223]*count
                trig = [.5, -.5, -.5, .5]*count
                samples = [.5, .5, .25, .5, .75, .25, .75]*count + [.5]
                u.reg_write(UC_MIPS_REG_SP, STACK)
                u.reg_write(UC_MIPS_REG_RA, ENTRY+1164)
                u.reg_write(UC_MIPS_REG_A0, SOURCE)
                u.emu_start(ENTRY, ENTRY+1164, count=3000)
                self.assertEqual(u.reg_read(UC_MIPS_REG_PC), ENTRY+1164)
                self.assertEqual(u.reg_read(UC_MIPS_REG_SP), STACK)
                self.assertEqual(u.reg_read(UC_MIPS_REG_V0), int(y >= 10))
                self.assertEqual(order, [])
                self.assertEqual(spawned, count if y < 10 else 0)
                for j in range(count):
                    self.assertEqual(u.mem_read(CHILD+512*j+368, 4),
                                     struct.pack(">f", 10 if j < spawned and j % 2 == 0 else 0))
