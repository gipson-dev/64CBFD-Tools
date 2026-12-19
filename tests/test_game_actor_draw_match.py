"""Verify actor opacity gates, command bytes and overflow rollback."""
import struct
import unittest
from itertools import product
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset


ENTRY, SP, ACTOR = 0x151137D4, 0x220000, 0x180140
BASE, MATRIX, LIST = 0x190000, 0x1A0000, 0x12345678
ROTATE, OFFSET = 0x1511FC2C, 0x1511FC44
COLOR, SETUP, EXTRA, SUBMIT = 0x1510CDB8, 0x1510D8C0, 0x150CF5E8, 0x150A50C0
ARITY = {ROTATE: 6, OFFSET: 5, COLOR: 4, SETUP: 2, EXTRA: 1, SUBMIT: 6}


def bits(value):
    return struct.unpack(">I", struct.pack(">f", value))[0]


def cases():
    opacity = [(255, 255), (0, 255), (1, 1), (255, 127), (230, 241)]
    for pair, mode, flags, draw_pass, variant in product(
            opacity, (0, 1, 16, 32, 0x200, 0x231), (0, 2, 16, 18), (0, 1, 16), range(6)):
        view, buffer = variant % 4, variant % 2
        indirect = variant >= 3
        actor = bytearray(160)
        actor[0x8A], actor[0x8B+view] = pair
        actor[0x4F], actor[0x70] = flags, 2 if indirect else 0
        struct.pack_into(">H", actor, 0x6C, mode)
        struct.pack_into(">f", actor, 4, 8.25)
        struct.pack_into(">hhh2xfIII", actor, 16, -10, 12, 7, -2.5, LIST, 0x2300000, 0x2400000)
        struct.pack_into(">i", actor, 0x7C, -27)
        vertex = 0x2300000 + buffer*0x100000
        alpha = pair[0]*pair[1]//255
        calls, commands = [], []

        def cursor():
            return BASE + len(commands)*8

        def call(pc, *args):
            calls.append((pc, *args))
            if pc not in (ROTATE, OFFSET):
                commands.append((0, 0))

        if alpha and (draw_pass != (flags & 16) if alpha == 255 else not draw_pass):
            pos = (bits(-10), bits(9.5), bits(7))
            if mode & 17:
                call(ROTATE, cursor(), *pos, bits(8.25 if mode & 1 else -27), view)
            elif mode & 32:
                call(OFFSET, cursor(), *pos, view)
            commands.extend([(0xE7000000, 0), (0xDB060020, 0x80083D40 if alpha < 255 else 0x80083EC0),
                             (0xD9FFFFFF, 0x400000) if flags & 2 else (0xD9BFFFFF, 0),
                             (0xD9FFFFFF, 0x20000)])
            call(COLOR, cursor(), 255, alpha, view)
            call(SETUP, cursor(), ACTOR)
            if not draw_pass:
                commands.append((0xD9FFFFFF, 0x110000))
            commands.extend([(0xDB060004, vertex), (0xDA380003, MATRIX), (0xD9F7FFFF, 0)])
            if mode & 512:
                call(EXTRA, cursor())
            if indirect:
                call(SUBMIT, LIST, cursor(), 0x800D9C10+view*64, 0, 0, vertex-0x1000000)
            else:
                commands.append((0xDE000000, LIST))
            commands.extend([(0xD9EEFFFF, 0), (0xE7000000, 0)])
        limit = len(commands) + variant % 3 - 1
        result = BASE if limit < len(commands) else cursor()
        data = b"".join(struct.pack(">II", *cmd) for cmd in commands)
        yield bytes(actor), buffer, view, draw_pass, limit, result, data.ljust(160, b"\0"), calls


class ActorDrawTests(unittest.TestCase):
    def test_draw(self):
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


        retail = read(ENTRY, 1204)
        self.assertEqual(retail, rom[0x140C84:0x141138])
        u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0, 0x400000)
        u.mem_map(0x15000000, 0x200000)
        u.mem_write(ENTRY, retail)

        def helper(cpu, pc, size, data):
            n = ARITY[pc]
            args = [cpu.reg_read(UC_MIPS_REG_A0+i) for i in range(min(n, 4))]
            if n > 4:
                stack = cpu.reg_read(UC_MIPS_REG_SP)+16
                args.extend(struct.unpack(">"+"I"*(n-4), cpu.mem_read(stack, 4*(n-4))))
            actual.append((pc, *args))
            if pc not in (ROTATE, OFFSET):
                cpu.reg_write(UC_MIPS_REG_V0, args[int(pc == SUBMIT)]+8)

        for pc in ARITY:
            if pc in (ROTATE, OFFSET):
                start = 0x14D0DC + pc - ROTATE
                self.assertEqual(read(pc, 24), rom[start:start+24])
                u.mem_write(pc, read(pc, 24))
            else:
                u.mem_write(pc, bytes.fromhex("03E0000800000000"))
            u.hook_add(UC_HOOK_CODE, helper, begin=pc, end=pc)
        for actor, buffer, view, draw_pass, limit, result, commands, calls in cases():
            actual = []
            u.mem_write(ACTOR, actor)
            u.mem_write(BASE, bytes(160))
            u.mem_write(0xBE9C0, bytes([buffer]))
            roots = (BASE+256, BASE) if buffer else (BASE, BASE+256)
            u.mem_write(0xBE9C8, struct.pack(">II", *roots))
            u.mem_write(0xBEBA4, struct.pack(">i", limit))
            u.mem_write(SP+16, struct.pack(">II", 37, draw_pass))
            u.reg_write(UC_MIPS_REG_SP, SP)
            for i, arg in enumerate((BASE, ACTOR, MATRIX, view)):
                u.reg_write(UC_MIPS_REG_A0+i, arg)
            u.reg_write(UC_MIPS_REG_RA, ENTRY+2048)
            u.emu_start(ENTRY, ENTRY+2048, count=1000)
            self.assertEqual(u.reg_read(UC_MIPS_REG_PC), ENTRY+2048)
            self.assertEqual(u.reg_read(UC_MIPS_REG_SP), SP)
            self.assertEqual(actual, calls)
            self.assertEqual(u.reg_read(UC_MIPS_REG_V0), result)
            self.assertEqual(bytes(u.mem_read(BASE, 160)), commands)
            self.assertEqual(bytes(u.mem_read(ACTOR, 160)), actor)
