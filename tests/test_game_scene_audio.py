"""Check scene audio selection against the linked three-track query."""

import struct
import unittest
from pathlib import Path

ENTRY = 0x150000B0


class SceneAudioTest(unittest.TestCase):
    def test_scene_audio(self):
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
        pos = elf_slot_offset(elf, ENTRY, 1584)
        code = elf[pos : pos + 1584]
        self.assertEqual(code, rom.read_bytes()[0x2D560:0x2DB90])
        u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        for base in (0, 0x10000000, 0x15000000):
            u.mem_map(base, 0x200000)
        u.mem_write(ENTRY, code)

        image = rom.read_bytes()
        u.mem_write(0x91A30, image[0x2364F0:0x236504])
        query = elf_slot_offset(elf, 0x1000B548, 240)
        self.assertEqual(elf[query:query + 240], image[0xB548:0xB638])
        u.mem_write(0x1000B548, elf[query:query + 240])
        calls = []
        counts = []

        def record(cpu, address, size, data):
            if address == ENTRY + 90 * 4:
                counts.append(cpu.reg_read(UC_MIPS_REG_V0))
            else:
                calls.append((address, cpu.reg_read(UC_MIPS_REG_A0)))

        for address in (0x1000DEC4, 0x1000E2F4, 0x1000E46C, 0x1000E40C,
                        0x1000DF68, 0x1000DE1C, 0x1000D96C, 0x10017944):
            u.mem_write(address, bytes.fromhex("03e0000800000000"))
            u.hook_add(UC_HOOK_CODE, record, begin=address, end=address)
        resume = ENTRY + 90 * 4
        u.hook_add(UC_HOOK_CODE, record, begin=resume, end=resume)
        u.mem_write(0xB0DF0, struct.pack(">I", 0x80110000))
        u.mem_write(0xD2E4C, struct.pack(">I", 0x80120000))
        u.mem_write(0xBE9B4, b"\x02")

        for active in range(13):
            for flag in (0, 128):
                calls.clear()
                u.mem_write(0x120004, bytes([flag]))
                u.mem_write(0x11002C, struct.pack(">hHHhHHBB", 1, 50, 3, -1, 0, 0, 0, 2))
                u.mem_write(0x419A8, b"\xff" * 1200)
                for i in range(active):
                    u.mem_write(0x419A8 + i * 100, struct.pack(">ii", i, i + 1))
                u.reg_write(UC_MIPS_REG_SP, 0x80190000)
                u.reg_write(UC_MIPS_REG_RA, 0x151FF000)
                u.emu_start(ENTRY, 0x151FF000, count=1500)
                self.assertEqual(u.reg_read(UC_MIPS_REG_PC), 0x151FF000)
                self.assertEqual(u.reg_read(UC_MIPS_REG_SP), 0x80190000)
                self.assertEqual(counts.pop(), min(active, 3))
                self.assertEqual(calls[-1], (0x10017944, 1))
                starts = [track for addr, track in calls if addr == 0x1000D96C]
                self.assertEqual(starts, [70] if flag else ([] if active else [1]))
                self.assertEqual(u.mem_read(0x41F04, 12), bytes(12))
