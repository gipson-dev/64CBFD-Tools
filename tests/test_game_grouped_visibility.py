"""Exercise the grouped visibility loop with controlled distance callbacks."""

import struct
import unittest
from pathlib import Path

ENTRY = 0x15112A80


class GroupedVisibilityTest(unittest.TestCase):
    def test_group_submission_and_distance_fade(self):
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
        pos = elf_slot_offset(elf, ENTRY, 1792)
        code = elf[pos : pos + 1792]
        self.assertEqual(code, rom.read_bytes()[0x13FF30:0x140630])
        u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        for address in (0, 0x15000000):
            u.mem_map(address, 0x200000)
        u.mem_write(ENTRY, code)
        write = u.mem_write

        def word(address, value):
            write(address, struct.pack(">I", value))

        word(0xBE628, 0x80100000)
        word(0xDBFF0, 0x80110000)
        word(0x110000 + 980, 0x80130000)
        word(0xDBEF4, 0x80120000)
        word(0x89240, 0x80140000)
        word(0x140000, 0x80150000)
        word(0xBE9E4, 1)
        write(0xD9B1C, struct.pack(">f", 800.0))

        def project(cpu, pc, size, data):
            cpu.reg_write(UC_MIPS_REG_V0, distance & 0xFFFFFFFF)

        write(0x150859AC, struct.pack(">II", 0x03E00008, 0x24020001))
        write(0x150A6360, struct.pack(">II", 0x03E00008, 0))
        u.hook_add(UC_HOOK_CODE, project, begin=0x150A6360, end=0x150A6360)
        for count in range(1, 17):
            word(0xDBEF0, count)
            for distance in (0, -40, 599, 600, 700, 800, 801):
                records = bytearray(160 * count)
                records[79] = records[138] = 1
                records[112] = (count - 1) << 4
                write(0x120000, bytes(records))
                write(0x150000, bytes(64))
                write(0x17FF10, b"\xA5" * 240)
                u.reg_write(UC_MIPS_REG_A0, 0)
                u.reg_write(UC_MIPS_REG_RA, ENTRY + 4096)
                u.reg_write(UC_MIPS_REG_SP, 0x180000)
                u.emu_start(ENTRY, ENTRY + 4096, count=10000)
                self.assertEqual(u.reg_read(UC_MIPS_REG_PC), ENTRY + 4096)
                self.assertEqual(u.reg_read(UC_MIPS_REG_SP), 0x180000)
                d = abs(distance)
                visible = 0 < d <= 800
                alpha = min(255, (800 - d) * 255 // 200) if visible else 0
                self.assertEqual(u.mem_read(0x120000 + 139, 1)[0], alpha)
                self.assertEqual(u.mem_read(0xDBEE8, 2), struct.pack(">H", count if visible else 0))
                for index in range(count):
                    bit = u.mem_read(0x120000 + index * 160 + 111, 1)[0]
                    self.assertEqual(bit, int(visible))
                    if visible:
                        # Skipped members inherit the previous scratch word in the retail guest.
                        expected = struct.pack(">HH", index, 0xA5A5 if index else d)
                        self.assertEqual(u.mem_read(0x150000 + 4 * index, 4), expected)
