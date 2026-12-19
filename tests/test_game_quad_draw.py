"""Exercise the quad renderer with controlled texture and render-state helpers."""
import math
import random
import struct
import unittest
from pathlib import Path

ENTRY, TEXTURE, STATE = 0x150E28DC, 0x15094F70, 0x15142FBC
DL, NODE, CAMERA, SP = 0x110000, 0x120000, 0x140000, 0x210000


def words(*values):
    return struct.pack('>' + 'I'*len(values), *values)


def fp(v):
    return struct.unpack('>f', struct.pack('>f', v))[0]


def cases():
    rng = random.Random(798)
    for i in range(512):
        view, bank = (i >> 1) % 4, i % 2
        count = [-1, 0, 1, 4, 2, 1, 1, 1][(i >> 3) % 8]
        xyz, eye, direction = [[rng.randint(-40, 40) for _ in range(3)] for _ in range(3)]
        width, radius = rng.randint(-30, 30), rng.randint(-5, 5)
        if i % 13 == 0:
            eye = xyz[:]
        if i % 17 == 0:
            direction = [0]*3
        vertices = []
        if count > 0:
            for step in [radius, 0]:
                end = [x + step*d for x, d in zip(xyz, direction)]
                delta = [x-y for x, y in zip(end, eye)]
                normal = [delta[j]*direction[k]-delta[k]*direction[j]
                          for j, k in [(1, 2), (2, 0), (0, 1)]]
                length = fp(math.sqrt(sum(v*v for v in normal)))
                if not length:
                    vertices = []
                    break
                scale = fp(width/length)
                for sign in (1, -1):
                    vertices.append([int(fp(x+sign*fp(v*scale))) for x, v in zip(end, normal)])
        yield view, bank, count, xyz, eye, direction, width, radius, vertices


class QuadTests(unittest.TestCase):
    def test_draw(self):
        try:
            from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
            from unicorn.mips_const import UC_MIPS_REG_A0, UC_MIPS_REG_SP, UC_MIPS_REG_RA
            from unicorn.mips_const import UC_MIPS_REG_V0, UC_MIPS_REG_PC
        except ImportError:
            self.skipTest("Requires Unicorn")
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
        root = Path(__file__).resolve().parents[2] / 'conker'
        image, binary = root/'build/conker.us.elf', root/'conker.us.bin'
        if not image.exists() or not binary.exists():
            self.skipTest("Requires local build and retail image")
        elf, rom = image.read_bytes(), binary.read_bytes()
        slot = elf_slot_offset(elf, 0x8008B4A8 + 11*0x34 + 8, 4)
        self.assertEqual(elf[slot:slot+4], words(ENTRY))
        start = elf_slot_offset(elf, ENTRY, 1224)
        code = elf[start:start+1224]
        self.assertEqual(code, rom[0x10FD8C:0x110254])
        cpu = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        cpu.mem_map(0, 0x220000)
        cpu.mem_map(0x15000000, 0x200000)
        cpu.mem_write(ENTRY, code)
        cpu.mem_write(0xDBFF0, words(CAMERA))
        cpu.mem_write(0x8CA4C+12, words(0x123000))
        cpu.mem_write(0xD2C9C, words(0x110111))

        def observe(u, pc, size, data):
            args = [u.reg_read(UC_MIPS_REG_A0+j) for j in range(4)]
            sp = u.reg_read(UC_MIPS_REG_SP)
            self.assertEqual(sp, SP-296)
            if pc == TEXTURE:
                self.assertEqual(args, [DL, 0x123000, 0, sp+136])
                self.assertEqual(u.mem_read(sp+16, 20), words(0, 0, 0, 2, 3))
                u.mem_write(sp+136, b'T'*24)
            else:
                self.assertEqual(args, [DL+8, 0x110111 | 0x82CA0, 0x504A50, sp+135])
                self.assertEqual(u.mem_read(sp+135, 1), bytes(1))
            events.append(pc)

        for addr in [TEXTURE, STATE]:
            cpu.mem_write(addr, words(0x03E00008, 0x24820008))
            cpu.hook_add(UC_HOOK_CODE, observe, None, addr, addr)
        for view, bank, count, xyz, eye, direction, width, radius, vertices in cases():
            events = []
            node = bytearray(b'Z'*256)
            struct.pack_into('>3f', node, 0x94, *xyz)
            struct.pack_into('>5f', node, 0xBC, width, radius, *direction)
            struct.pack_into('>hh', node, 0xD6, count, 3)
            cpu.mem_write(NODE, bytes(node))
            cpu.mem_write(DL, b'X'*48)
            cpu.mem_write(CAMERA+view*0x9A0+0x2F8, struct.pack('>3f', *eye))
            cpu.mem_write(0xBE9C0, bytes([bank]))
            for j, v in enumerate([DL, NODE, view | 0xABCD0000, 99]):
                cpu.reg_write(UC_MIPS_REG_A0+j, v)
            cpu.reg_write(UC_MIPS_REG_SP, SP)
            cpu.reg_write(UC_MIPS_REG_RA, ENTRY+2048)
            cpu.emu_start(ENTRY, ENTRY+2048, count=700)
            self.assertEqual(cpu.reg_read(UC_MIPS_REG_PC), ENTRY+2048)
            self.assertEqual(cpu.reg_read(UC_MIPS_REG_SP), SP)
            self.assertEqual(events, [TEXTURE, STATE] if vertices else [])
            self.assertEqual(cpu.reg_read(UC_MIPS_REG_V0), DL+40 if vertices else DL)
            expected = bytearray(b'X'*48)
            if vertices:
                base = 16+bank*64
                for j, vertex in enumerate(vertices):
                    struct.pack_into('>3h', node, base+16*j, *vertex)
                expected[16:40] = words(0x01004008, NODE+base, 0x05000206, 0, 0x05000604, 0)
            if vertices or count <= 0:
                node[0xDB] = 1
            self.assertEqual(cpu.mem_read(NODE, 256), node)
            self.assertEqual(cpu.mem_read(DL, 48), expected)
