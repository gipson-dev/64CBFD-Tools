"""Check chapter selection, row rendering, fade and input handling."""

import unittest
from pathlib import Path

from tools.tests.test_game_region_emission import words

ENTRY = 0x151E0424


class ChapterMenuTest(unittest.TestCase):
    def test_dispatch(self):
        try:
            from unicorn import (
                UC_ARCH_MIPS,
                UC_HOOK_CODE,
                UC_MODE_BIG_ENDIAN,
                UC_MODE_MIPS32,
                Uc,
            )
            from unicorn.mips_const import (
                UC_MIPS_REG_A0,
                UC_MIPS_REG_RA,
                UC_MIPS_REG_SP,
                UC_MIPS_REG_V0,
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

        def linked(addr, n):
            p = elf_slot_offset(elf, addr, n)
            return elf[p : p + n]

        code = linked(ENTRY, 1464)
        self.assertEqual(code, rom.read_bytes()[0x20D8D4:0x20DE8C])

        base = ENTRY
        u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        u.mem_map(0, 0x200000)
        u.mem_map(0x15000000, 0x200000)
        u.mem_map(0x10010000, 0x2000)
        u.mem_write(base, code)
        for a, n in [(0x8008FE9B, 80), (0x800AB68C, 256), (0x800AB990, 4)]:
            p = elf_slot_offset(elf, a, n)
            u.mem_write(a & 0xFFFFFF, elf[p : p + n])

        def hook(uc, addr, size, user):
            args = [uc.reg_read(UC_MIPS_REG_A0 + i) for i in range(4)]
            args.append(
                int.from_bytes(uc.mem_read(uc.reg_read(UC_MIPS_REG_SP) + 16, 4), "big")
            )
            trace.append((addr, *args[: sizes[addr]]))
            uc.reg_write(UC_MIPS_REG_V0, 0)

        sizes = {
            0x151E22BC: 0,
            0x10010F30: 5,
            0x1504332C: 4,
            0x15042D94: 5,
            0x150432FC: 2,
            0x15042E3C: 2,
        }
        for addr in sizes:
            u.mem_write(addr, words(0x03E00008, 0))
            u.hook_add(UC_HOOK_CODE, hook, begin=addr, end=addr)

        counts = [1, 1, 1, 5, 1, 2, 2]
        for page in range(8):
            for i in range(256):
                trace = []
                menu = bytearray(100)
                menu[44] = page
                count = counts[page - 1] if page else 1
                choice = i // 16 % count
                menu[65] = choice
                buttons = i % 64
                menu[33] = buttons
                u.mem_write(0x100000, bytes(menu))
                u.mem_write(0x8FDD4, words(0x100000))
                u.mem_write(0x8FDE8, bytes(4))
                back = i // 32 % 2
                u.mem_write(0x8FE2C, bytes([back]))
                u.mem_write(0xBE9E4, words(1))
                dest = (255, 255, 2, 4)[i // 64]
                fade = (255, 100, 16, 180)[i // 64]
                u.mem_write(0xE0A94, bytes([255, fade, dest]))
                u.reg_write(UC_MIPS_REG_SP, 0x180000)
                u.reg_write(UC_MIPS_REG_RA, base + 2048)
                u.emu_start(base, base + 2048, count=3000)
                self.assertEqual(u.reg_read(UC_MIPS_REG_SP), 0x180000)
                if not page:
                    self.assertFalse(trace)
                elif dest == 2:
                    menu[33] &= ~32
                    menu[63] = 2
                    fade = 0
                    dest = 255
                    self.assertEqual(trace, [(0x151E22BC,)])
                else:
                    fade = min(255, fade + 32) if dest == 255 else fade - 32
                    opacity = (
                        (255 if fade == 255 else fade - 1) if dest == 255 else fade
                    )
                    if dest != 255:
                        menu[33] &= ~32
                    sounds = int(bool(buttons & 12))
                    back ^= sounds
                    if not back and opacity == 255 and buttons & 3:
                        sounds += 1
                        choice = (choice + (-1 if buttons & 1 else 1)) % count
                        if count == 5:
                            menu[33] &= ~16
                    menu[65] = choice
                    offset = sum(counts[: page - 1])
                    menu[66] = offset + choice
                    if opacity == 255 and menu[33] & 16:
                        menu[33] &= ~32
                        dest = 2 if back else 4
                    self.assertEqual(
                        [t[-1] for t in trace if t[0] == 0x1504332C],
                        [255 if i < 128 else fade, opacity],
                    )
                    self.assertEqual(
                        trace.count((0x10010F30, 1581, 18000, 64, 0, 0)), sounds
                    )
                    labels = (
                        []
                        if count == 5
                        else [
                            int.from_bytes(
                                linked(0x800AB68C + 10 * (offset + j), 2), "big"
                            )
                            + int(not back and j == choice)
                            for j in range(count)
                        ]
                    )
                    self.assertEqual(
                        [t[-1] for t in trace if t[0] == 0x15042E3C], labels
                    )
                    self.assertEqual(
                        [t[-1] for t in trace if t[0] == 0x150432FC],
                        [140 - 14 * count + 28 * j for j in range(len(labels))],
                    )
                self.assertEqual(u.mem_read(0x100000, 100), menu, (page, i))
                self.assertEqual(u.mem_read(0xE0A95, 2), bytes([fade, dest]))
