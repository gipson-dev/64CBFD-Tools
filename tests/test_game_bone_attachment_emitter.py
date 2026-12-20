"""Exercise the attachment emitter with a single reusable bone anchor."""

import struct
import unittest
from pathlib import Path

ENTRY = 0x15190898


class AttachmentEmitterTest(unittest.TestCase):
    def test_spawn_detach_and_expiry(self):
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
        pos = elf_slot_offset(elf, ENTRY, 1796)
        code = elf[pos : pos + 1796]
        self.assertEqual(code, rom.read_bytes()[0x1BDD48:0x1BE44C])
        u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        for address in (0, 0x10000000, 0x15000000):
            u.mem_map(address, 0x200000)
        u.mem_write(ENTRY, code)
        write = u.mem_write

        def word(address, value):
            write(address, struct.pack(">I", value))

        calls = []

        def dispatch(cpu, pc, size, data):
            calls.append(pc)
            result = 0
            if pc == 0x1513D524:
                result = 0x80120000 if succeed else 0
            elif pc == 0x15143134:
                dest = cpu.reg_read(UC_MIPS_REG_A0 + 1)
                write(dest & 0x1FFFFFFF, struct.pack(">fff", 3, 12, 5))
            elif pc == 0x10022EC0:
                dest, src, length = [cpu.reg_read(UC_MIPS_REG_A0 + i) for i in range(3)]
                write(dest & 0x1FFFFFFF, bytes(cpu.mem_read(src & 0x1FFFFFFF, length)))
                result = dest
            cpu.reg_write(UC_MIPS_REG_V0, result)

        for pc in (0x1513D524, 0x15143134, 0x1513F680, 0x150ADA20, 0x1504715C,
                   0x1516972C, 0x10022EC0, 0x151491F4):
            write(pc, struct.pack(">II", 0x03E00008, 0))
            u.hook_add(UC_HOOK_CODE, dispatch, begin=pc, end=pc)

        def tick():
            calls.clear()
            u.reg_write(UC_MIPS_REG_A0, 0x80100000)
            u.reg_write(UC_MIPS_REG_RA, ENTRY + 4096)
            u.reg_write(UC_MIPS_REG_SP, 0x180000)
            u.emu_start(ENTRY, ENTRY + 4096, count=10000)
            self.assertEqual(u.reg_read(UC_MIPS_REG_PC), ENTRY + 4096)
            self.assertEqual(u.reg_read(UC_MIPS_REG_SP), 0x180000)

        word(0xBE9E4, 1)
        write(0xBE9A4, struct.pack(">ff", 1, 0.5))
        write(0x8FA70, struct.pack(">IIIfIhh", 0, 1, 0x80103000, 1, 1, 0, 0))
        word(0x100010, 0x80101000)
        word(0x100024, 0x80102000)
        word(0x101000, 1)
        word(0x1011D4, 0x80110000)
        for succeed in (False, True):
            write(0x10001C, struct.pack(">f", 1))
            tick()
            self.assertEqual(calls.count(0x1513D524), 1)
            self.assertEqual(u.mem_read(0x100020, 4), struct.pack(">I", int(succeed)))
            self.assertEqual(u.mem_read(0x102000, 4), struct.pack(">I", 0x80120000 if succeed else 0))
        self.assertEqual(u.mem_read(0x120124, 4), struct.pack(">hh", 15, 17))

        # Disable replenishment so the expired child stays detached.
        word(0x8FA7C, 0)
        tick()
        self.assertIn(0x1513F680, calls)
        self.assertEqual(u.mem_read(0x102000, 4), bytes(4))
        self.assertEqual(u.mem_read(0x100020, 4), bytes(4))
        self.assertEqual(u.mem_read(0x120058, 4), struct.pack(">I", 1))
        word(0x101000, 0)
        tick()
        self.assertEqual(calls, [0x1516972C])
