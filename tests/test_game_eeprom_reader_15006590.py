"""Run the EEPROM reader against a synthetic page without accessing real saves."""

import struct
import unittest
from pathlib import Path

ENTRY = 0x15006590


class EepromReaderTest(unittest.TestCase):
    def test_checksum_progress_and_packed_fields(self):
        try:
            from unicorn import (
                UC_HOOK_CODE, UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32, Uc,
            )
            from unicorn.mips_const import (
                UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2, UC_MIPS_REG_A3, UC_MIPS_REG_PC, UC_MIPS_REG_RA,
                UC_MIPS_REG_SP, UC_MIPS_REG_V0, UC_MIPS_REG_V1,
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
        pos = elf_slot_offset(elf, ENTRY, 1628)
        code = elf[pos : pos + 1628]
        self.assertEqual(code, rom.read_bytes()[0x33A40:0x3409C])
        u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        for address in (0, 0x10000000, 0x15000000):
            u.mem_map(address, 0x200000)
        u.mem_write(ENTRY, code)
        write = u.mem_write

        def word(value):
            return struct.pack(">I", value & 0xFFFFFFFF)

        def helper(cpu, address, size, context):
            high, low, _, shift = (cpu.reg_read(r) for r in (
                UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2, UC_MIPS_REG_A3,
            ))
            if address in (0x10026800, 0x100268A4):
                value = (high << 32) | low
                value = value >> shift if address == 0x10026800 else value << shift
                cpu.reg_write(UC_MIPS_REG_V0, (value >> 32) & 0xFFFFFFFF)
                cpu.reg_write(UC_MIPS_REG_V1, value & 0xFFFFFFFF)
            elif address == 0x151DD3A0:
                self.assertEqual((low, shift), (52, 128))
                write(0xBE358, bytes(page))
            elif address == 0x150064E0:
                write(0x100000, bytes(27))
            calls.add(address)

        # Keep all EEPROM and cache operations inside the emulated address space.
        for addr in (0x10026800, 0x100268A4, 0x151DD3A0, 0x150064E0,
                     0x10023D20, 0x10022D10, 0x15085710):
            write(addr, word(0x03E00008) + word(0))
            u.hook_add(UC_HOOK_CODE, helper, begin=addr, end=addr)
        page = bytearray(128)
        page[2] = 1
        page[6] = 7
        page[7:34] = bytes([0x81]) * 27
        page[51:120] = bytes(range(69))
        checksum = 204 + sum(page[i] << (i & 3) for i in range(2, 128))
        write(0xD2E4C, word(0x80100000))
        write(0xBE3F0, word(0x80110000))
        write(0x110000, bytes([8]) * 69)
        for corrupt in (False, True):
            calls = set()
            page[:2] = struct.pack(">H", (checksum + corrupt) & 0xFFFF)
            write(0x82BC0, bytes([1]))
            write(0x100000, bytes([9]) * 27)
            u.reg_write(UC_MIPS_REG_A0, 3)
            u.reg_write(UC_MIPS_REG_SP, 0x180000)
            u.reg_write(UC_MIPS_REG_RA, ENTRY + 4096)
            u.emu_start(ENTRY, ENTRY + 4096, count=40000)
            self.assertEqual(u.reg_read(UC_MIPS_REG_PC), ENTRY + 4096)
            self.assertIn(0x151DD3A0, calls)
            self.assertEqual(0x150064E0 in calls, corrupt)
            self.assertEqual(u.mem_read(0x82BC0, 1), bytes(1))
            if corrupt:
                self.assertEqual(u.mem_read(0x100000, 27), bytes([9]) * 27)
            else:
                self.assertEqual(u.mem_read(0xBE3DC, 2), bytes([0, 54]))
                self.assertEqual(u.mem_read(0xBE410, 4), word(7))
                self.assertEqual(u.mem_read(0xC3A60, 552), struct.pack(">69Q", *range(69)))
