"""Check the scene settings table, selection gate and actor scan."""

import struct
import unittest
from pathlib import Path

ENTRY = 0x15007B3C


class SceneInitializationTest(unittest.TestCase):
    def test_scene_initialization(self):
        self.replay()

    def replay(self, candidate=None):
        try:
            from unicorn import (
                UC_HOOK_CODE, UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32, Uc,
            )
            from unicorn.mips_const import (
                UC_MIPS_REG_A0, UC_MIPS_REG_PC, UC_MIPS_REG_V0, UC_MIPS_REG_RA,
                UC_MIPS_REG_SP,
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
        pos = elf_slot_offset(elf, ENTRY, 1704)
        code = elf[pos : pos + 1704]
        self.assertEqual(code, rom.read_bytes()[0x34FEC:0x35694])
        if candidate is not None:
            self.assertEqual(len(candidate), len(code))
            code = candidate
        traces = []
        u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        for base in (0, 0x10000000, 0x15000000):
            u.mem_map(base, 0x200000)
        u.mem_write(ENTRY, code)

        u.mem_write(0x95A50, rom.read_bytes()[0x23A510:0x23A5C4])
        calls = []

        def word(address, value):
            u.mem_write(address, struct.pack(">I", value & 0xFFFFFFFF))

        def helper(cpu, address, size, data):
            calls.append((address, cpu.reg_read(UC_MIPS_REG_A0)))
            cpu.reg_write(UC_MIPS_REG_V0, save if address == 0x1509C2A4 else 0)

        targets = {0x10000000 | ((w & 0x3FFFFFF) << 2)
                   for w in struct.unpack(">426I", code) if w >> 26 == 3}
        self.assertEqual(len(targets), 87)
        for address in targets:
            u.mem_write(address, bytes.fromhex("03e0000800000000"))
            u.hook_add(UC_HOOK_CODE, helper, begin=address, end=address)

        word(0xD2E4C, 0x80110000)
        word(0xB0DF0, 0x80120000)
        word(0x82FA0, -1)
        u.mem_write(0x120011, b"\xfd")
        u.mem_write(0xDD2C0, b"\x06")
        for i in (0, 1, 24, 25):
            word(0xCC2D0 + 812 * i, 1)
        u.mem_write(0xCC2D0 + 812 + 295, b"\xff")

        settings = {26: 259, 36: 243, 43: 259, 45: 259, 48: 259, 51: 251, 52: 267, 63: 251}
        for scene in range(66):
            for save in (0, 1):
                calls.clear()
                word(0xBE9F4, scene)
                u.mem_write(0x110011, bytes([save * 4]))
                u.mem_write(0xBE3E0, b"\x09")
                u.mem_write(0xD2E43, b"\x00")
                u.reg_write(UC_MIPS_REG_RA, 0x151FF000)
                u.reg_write(UC_MIPS_REG_SP, 0x80190000)
                u.emu_start(ENTRY, 0x151FF000, count=2000)
                self.assertEqual(u.reg_read(UC_MIPS_REG_PC), 0x151FF000)
                self.assertEqual(u.reg_read(UC_MIPS_REG_SP), 0x80190000)
                setting = 235 if scene == 19 and save else settings.get(scene, 232)
                self.assertEqual([x for a, x in calls if a == 0x100014C4], [setting])
                self.assertEqual([x for a, x in calls if a == 0x150A11C4],
                                 [0x800CC2D0, 0x800CC2D0 + 24 * 812])
                self.assertEqual(u.mem_read(0xBE3E0, 1), bytes([6 if save else 9]))
                self.assertEqual(u.mem_read(0xD2E43, 1), b"\x01")
                self.assertEqual(sum(a == 0x151E81EC for a, _ in calls), int(scene == 29))
                traces.append(tuple(pc for pc, _ in calls))
        return traces
