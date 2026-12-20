"""Exercise the player animation selector and its linked jump table."""

import struct
import unittest
from pathlib import Path

ENTRY = 0x1507F640


class PlayerAnimationSelectorTest(unittest.TestCase):
    def test_player_animation_selector(self):
        try:
            from unicorn import (
                UC_HOOK_CODE, UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32, Uc,
            )
            from unicorn.mips_const import (
                UC_MIPS_REG_A0, UC_MIPS_REG_PC, UC_MIPS_REG_RA,
                UC_MIPS_REG_SP, UC_MIPS_REG_V0,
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
        pos = elf_slot_offset(elf, ENTRY, 1516)
        code = elf[pos : pos + 1516]
        self.assertEqual(code, rom.read_bytes()[0xACAF0:0xAD0DC])
        u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        for address in (0, 0x15000000):
            u.mem_map(address, 0x200000)
        u.mem_write(ENTRY, code)
        offset = elf_slot_offset(elf, 0x8009BBFC, 264)
        u.mem_write(0x9BBFC, elf[offset : offset + 264])
        u.mem_write(0xD154C, struct.pack(">I", 0x80100000))
        u.mem_write(0x8FD8C, b"\x01")
        u.mem_write(0x86BA0, struct.pack(">I", 0x80102000))
        u.mem_write(0x102000, b"\x01")
        u.mem_write(0x9B8B8, struct.pack(">HBBB", 777, 100, 40, 7))
        animations = {
            2: 62, 12: 189, 18: 266, 19: 62, 20: 249, 21: 226, 24: 197,
            25: 271, 33: 290, 34: 346, 36: 339, 37: 216, 38: 375, 45: 431,
            46: 431, 55: 499, 56: 479, 57: 490, 58: 506, 59: 545, 63: 249,
            64: 271, 65: 197,
        }
        calls = []

        def callback(cpu, pc, size, data):
            if pc == 0x1505E650:
                calls.append(tuple(cpu.reg_read(UC_MIPS_REG_A0 + i) for i in range(4)))
            cpu.reg_write(UC_MIPS_REG_V0, 0)

        for pc in (0x1505E650, 0x1507F454):
            u.mem_write(pc, struct.pack(">II", 0x03E00008, 0))
            u.hook_add(UC_HOOK_CODE, callback, begin=pc, end=pc)
        for kind in range(256):
            for override in (False, True):
                calls.clear()
                actor = bytearray(812)
                actor[458] = 2
                actor[796:800] = struct.pack(">I", 0x80101000)
                extra = bytearray(512)
                extra[120] = kind
                if override:
                    extra[9] = extra[26] = 1
                    extra[51] = 3
                u.mem_write(0x100000, bytes(actor))
                u.mem_write(0x101000, bytes(extra))
                u.reg_write(UC_MIPS_REG_RA, ENTRY + 4096)
                u.reg_write(UC_MIPS_REG_SP, 0x180000)
                u.emu_start(ENTRY, ENTRY + 4096, count=2000)
                self.assertEqual(u.reg_read(UC_MIPS_REG_PC), ENTRY + 4096)
                self.assertEqual(u.reg_read(UC_MIPS_REG_SP), 0x180000)
                anim = 107 if override else animations.get(kind, 777)
                args = struct.pack(">ff", 1.5 if override else 1.0, 8.0 if override else 4.0)
                self.assertEqual(calls, [(0x80100000, anim, *struct.unpack(">II", args))])
                self.assertEqual(u.mem_read(0x101058, 2), bytes([1, 7 if anim == 777 else 0]))
