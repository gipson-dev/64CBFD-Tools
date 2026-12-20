"""Check multiplayer results, replay roster compaction and forced exit."""

import unittest
from pathlib import Path

ENTRY = 0x151E43DC


class MatchResultsTest(unittest.TestCase):
    def test_results(self):
        try:
            from unicorn import (
                UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32, Uc,
            )
            from unicorn.mips_const import (
                UC_MIPS_REG_PC, UC_MIPS_REG_RA,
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
        pos = elf_slot_offset(elf, ENTRY, 2044)
        code = elf[pos : pos + 2044]
        self.assertEqual(code, rom.read_bytes()[0x21188C:0x212088])
        u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        for base in (0, 0x10000000, 0x15000000):
            u.mem_map(base, 0x200000)
        u.mem_write(ENTRY, code)

        # Stub drawing, background updates, sound and the controller reset.
        for helper in (0x151E530C, 0x1504332C, 0x15042D94, 0x15042E3C,
                       0x150432FC, 0x10010F30, 0x151E557C):
            u.mem_write(helper, bytes.fromhex("03e0000800000000"))

        def put(address, value, width=1):
            u.mem_write(address, value.to_bytes(width, "big"))

        def get(address, width=1):
            return int.from_bytes(u.mem_read(address, width), "big")

        put(0x8FDD4, 0x80110000, 4)
        put(0x110042, 5)
        put(0xAB691 + 5 * 10, 255)
        put(0xBE9E4, 1, 4)
        for prefix in range(17):
            for previous, axis, elapsed, choice in (
                (0, 30, 2400, 0), (0, 31, 2400, 1),
                (31, 31, 2400, 0), (0, -31, 2400, 1),
                (0, 0, 2401, 1),
            ):
                put(0x8FD70, prefix)
                put(0x8FD80, 2)
                put(0x8FDCC, 253, 2)
                put(0x8FE2C, 0)
                put(0x8FF3C, previous)
                put(0xBE91A, axis & 255)
                put(0xE0B9A, 0 if elapsed > 2400 else 0x8000, 2)
                put(0xE0A90, elapsed, 4)
                put(0xE0A88, 0, 4)
                put(0x110020, 0xFFFF, 2)
                put(0x11003F, 0)
                expected = {}
                for base, start in ((0x8FE44, 1), (0xE0C00, 33)):
                    data = bytes(range(start, start + 16))
                    u.mem_write(base, data)
                    result = bytearray(data)
                    if not choice and 0 < prefix < 8:
                        result[prefix:16-prefix] = data[2*prefix:]
                    expected[base] = result

                u.reg_write(UC_MIPS_REG_SP, 0x80180000)
                u.reg_write(UC_MIPS_REG_RA, 0x151FF000)
                u.emu_start(ENTRY, 0x151FF000, count=3000)
                self.assertEqual(u.reg_read(UC_MIPS_REG_PC), 0x151FF000)
                self.assertEqual(get(0x8FE2C), choice)
                self.assertEqual(get(0x8FDCC, 2), 255)
                self.assertEqual(get(0x110020, 2), 0xFFDF)
                self.assertEqual(get(0x11003F), 4 if choice else 0)
                self.assertEqual(get(0xE0A88, 4), 0x151E4E00 if choice else 0x151E2834)
                self.assertEqual(get(0x8FD70), prefix if choice else 0)
                for base, result in expected.items():
                    self.assertEqual(u.mem_read(base, 16), result)
