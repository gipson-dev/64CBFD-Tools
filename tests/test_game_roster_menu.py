"""Check multiplayer roster changes, character masks and preview cleanup."""

import struct
import unittest
from pathlib import Path

from tools.tests.test_game_region_emission import words

ENTRY = 0x151E0B70


class RosterMenuTest(unittest.TestCase):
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

        code = linked(ENTRY, 1700)
        self.assertEqual(code, rom.read_bytes()[0x20E020:0x20E6C4])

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
            0x15060F28: 2,
            0x151E7F60: 2,
            0x10010F30: 5,
            0x1504332C: 4,
            0x15042D94: 5,
        }
        for addr in sizes:
            u.mem_write(addr, words(0x03E00008, 0))
            u.hook_add(UC_HOOK_CODE, hook, begin=addr, end=addr)

        for i in range(2048):
            trace = []
            entry = (0, 3, 4, 5, 6, 7, 11, 3)[i // 64 % 8]
            page = 7 if i % 11 == 0 else 4
            row = linked(0x800AB68C + entry * 10, 10)
            key = 255 - row[5] if row[5] >= 128 else None
            mask = (
                0
                if key is None
                else int.from_bytes(linked(0x8008FEA4 + 4 * key, 4), "big")
            )
            flags = (i * 7919) & 0x3FFFF
            for flag, unlock in [
                (32, 0x8000),
                (16, 0x10000),
                (64, 0x30),
                (128, 0x43C0),
                (256, 0xE0800),
                (65536, 10),
                (131072, 0x300000),
            ]:
                if flags & flag:
                    mask |= unlock
            roster = [0] + [p for p in range(1, 4) if i & (1 << (p - 1))]
            chars = [(i + 5 * p) % 22 for p in roster]
            starts = [0] + [4096 if i & (4 << p) else 0 for p in range(1, 4)]
            inputs = [(0, 4, 8, 12)[(i // 8 + p) % 4] for p in range(4)]
            buttons = (i // 16 % 4) * 16
            menu = bytearray(100)
            menu[44] = page
            menu[66] = entry
            menu[33] = buttons
            struct.pack_into(">4H", menu, 34, *inputs)
            actors = [0x120000 + 32 * p if (i // 3) & (1 << p) else 0 for p in range(4)]
            fade, dest = [(255, 255), (223, 255), (8, 255), (15, 5)][i // 512]
            u.mem_write(0x8FDD4, words(0x100000))
            u.mem_write(0x100000, bytes(menu))
            u.mem_write(0x8FE40, bytes([len(roster)]))
            u.mem_write(0x8FE44, bytes(roster + [255] * (16 - len(roster))))
            u.mem_write(0xE0B90, bytes(chars + [0] * (4 - len(chars))))
            u.mem_write(0xE0BA0, words(*actors))
            u.mem_write(0xE0A95, bytes([fade, dest]))
            u.mem_write(0xE9D00, words(flags))
            u.mem_write(0xBE930, struct.pack(">4H", *starts))
            u.mem_write(0xBE9E4, words(1))
            u.reg_write(UC_MIPS_REG_SP, 0x180000)
            u.reg_write(UC_MIPS_REG_RA, base + 2048)
            u.emu_start(base, base + 2048, count=6000)
            self.assertEqual(u.reg_read(UC_MIPS_REG_SP), 0x180000)
            menu[33] &= ~32
            if dest == 5:
                self.assertEqual(trace, [(0x15060F28, p, 1) for p in actors if p])
                self.assertEqual(u.mem_read(0xE0BA0, 16), bytes(16))
                menu[63] = 5
                fade, dest = 0, 255
            else:
                fade = min(255, fade + 32)
                expected = [(0x1504332C, 255, 255, 255, fade)]
                enabled = key is not None and row[8] != 8
                if enabled:
                    if not actors[0]:
                        expected.append((0x151E7F60, 0, chars[0]))
                    expected.append((0x15042D94, 148, 155, 1, 0x800AB854, 26))
                selections = dict(zip(roster, chars))
                refresh = False
                if fade == 255:
                    for p in range(1, 2 if page == 7 else 4):
                        if starts[p]:
                            if p in selections:
                                del selections[p]
                            else:
                                selections[p] = (
                                    linked(0x8008FEC4 + 4 * key + p, 1)[0]
                                    if key is not None
                                    else p
                                )
                                refresh |= bool(actors[p])
                roster = sorted(selections)
                chars = []
                for p in roster:
                    old = value = selections[p]
                    if enabled:
                        value = (old + bool(inputs[p] & 8) - bool(inputs[p] & 4)) % 22
                        while not mask & (1 << value):
                            value = (value + (-1 if inputs[p] & 4 else 1)) % 22
                        if old != value or refresh:
                            expected.append((0x151E7F60, p, value))
                    chars.append(value)
                if fade == 255:
                    if buttons & 16:
                        expected.append((0x10010F30, 1280, 32000, 64, 0, 0))
                        dest = 5 if key is not None else 1
                    if buttons & 32:
                        dest = 0
                self.assertEqual(trace, expected, i)
                self.assertEqual(
                    u.mem_read(0xE0C00, len(roster)), bytes(range(len(roster)))
                )
            self.assertEqual(u.mem_read(0x100000, 100), menu)
            self.assertEqual(u.mem_read(0xE0A95, 2), bytes([fade, dest]))
            self.assertEqual(u.mem_read(0x8FE40, 1), bytes([len(roster)]))
            self.assertEqual(
                u.mem_read(0x8FE44, 16), bytes(roster + [255] * (16 - len(roster)))
            )
            self.assertEqual(u.mem_read(0xE0B90, len(chars)), bytes(chars))
