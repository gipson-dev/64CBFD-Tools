"""Exercise play, erase and cancel on all three save slots with mocked helpers."""

import itertools
import struct
import unittest
from pathlib import Path

ENTRY = 0x151DFF38


def expected(i, choice, buttons, progress, cash, seconds):
    sound = 0
    if buttons & 12:
        choice = (1 if choice < 2 else 5) - choice
        sound = 1581
    if progress == -1:
        choice = 0
    calls = []

    def call(pc, *args):
        calls.append((pc, list(args)))

    def label(x, y, token, *values):
        call(0x15042D94, x, y, int(y >= 100), 0x800AB800 + token, *values)

    call(0x150432FC, 148, 70)
    call(0x1504332C, *((32, 85, 255), (120, 255, 22), (255, 55, 55))[i], 136)
    if progress != -1:
        rich = cash == 32000
        if rich:
            call(0x150432BC, 0x3F400000)
        label(112, 53 if rich else 51, 20, 1000000 if rich else cash)
        call(0x150432BC, 0x3F800000)
        hours, rem = divmod(seconds, 3600)
        label(164, 51, 24, hours, *divmod(rem, 60))
    call(0x1504332C, 255, 255, 255, 136)
    if progress >= 0:
        label(148, 175, 40, 26)
        call(0x150432FC, 88, 175)
        if choice < 2:
            call(0x15042E3C, 0x800AB82C, 23 - choice)
        else:
            label(148, 145, 48, 25)
    else:
        label(148, 110, 52, 49)
    call(0x150432FC, 208, 175)
    play = erase = False
    if choice < 2:
        if progress >= 0:
            call(0x15042E3C, 0x800AB838, 24 + choice)
        if buttons & 16:
            sound = 1280
            if choice:
                choice = 2
            else:
                play = True
                call(0x150076BC, 0xFFFFFFFE)
    else:
        label(108, 175, 60, 31 + (choice == 3))
        label(188, 175, 64, 29 + (choice == 2))
        if buttons & 16:
            sound = 1280
            erase = choice == 3
            choice = int(not erase)
            if erase:
                call(0x15007750, i)
                call(0x15017790)
        elif buttons & 32:
            choice = 1
        buttons &= ~32
    if sound:
        call(0x10010F30, sound, 18000, 64, 0, 0)
    return calls, choice, buttons, play, erase


class SaveMenuTests(unittest.TestCase):
    def test_save_menu(self):
        try:
            from unicorn import Uc
        except ImportError:
            self.skipTest("Requires Unicorn")
        from unicorn import (
            UC_ARCH_MIPS,
            UC_HOOK_CODE,
            UC_MODE_BIG_ENDIAN,
            UC_MODE_MIPS32,
        )
        from unicorn.mips_const import (
            UC_MIPS_REG_A0,
            UC_MIPS_REG_F12,
            UC_MIPS_REG_PC,
            UC_MIPS_REG_RA,
            UC_MIPS_REG_SP,
        )

        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

        root = Path(__file__).resolve().parents[2] / "conker"
        if (
            not (root / "build/conker.us.elf").exists()
            or not (root / "conker.us.bin").exists()
        ):
            self.skipTest("Requires local build and retail image")
        elf = (root / "build/conker.us.elf").read_bytes()
        start = elf_slot_offset(elf, ENTRY, 1260)
        code = elf[start : start + 1260]
        self.assertEqual(code, (root / "conker.us.bin").read_bytes()[0x20D3E8:0x20D8D4])
        E = ENTRY
        # Intercept text, color, scale, save and sound calls with ABI-sized argument lists.
        c = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        for a, n in [(0, 0x220000), (0x15000000, 0x200000), (0x10010000, 4096)]:
            c.mem_map(a, n)
        c.mem_write(E, code)
        events = []

        def hook(u, pc, size, n):
            args = [u.reg_read(UC_MIPS_REG_A0 + i) for i in range(min(n, 4))]
            if pc == 0x15042D94 and args[3] == 0x800AB818:
                n = 7
            if n > 4:
                args.extend(
                    struct.unpack(
                        ">" + "I" * (n - 4),
                        u.mem_read(u.reg_read(UC_MIPS_REG_SP) + 16, 4 * (n - 4)),
                    )
                )
            if n == 0:
                args = [u.reg_read(UC_MIPS_REG_F12)]
            events.append((pc, args))

        for p, n in [
            (0x150432FC, 2),
            (0x1504332C, 4),
            (0x150432BC, 0),
            (0x15042D94, 5),
            (0x15042E3C, 2),
            (0x150076BC, 1),
            (0x15007750, 1),
            (0x15017790, -1),
            (0x10010F30, 5),
        ]:
            c.mem_write(p, bytes.fromhex("03e0000800000000"))
            c.hook_add(UC_HOOK_CODE, hook, n, p, p)

        def run(i, choice, buttons, progress, cash, seconds):
            events.clear()
            for a in [0x82000, 0x8F000, 0xBE000, 0xE0000]:
                c.mem_write(a, b"\x88" * 4096)
            c.mem_write(0x8FDD4, bytes.fromhex("80110000"))
            c.mem_write(0x110020, struct.pack(">H", buttons))
            c.mem_write(0x11002C, bytes([i + 3]))
            c.mem_write(0x8FE2C, bytes([choice]))
            c.mem_write(
                0xBE3F8 + 16 * i,
                struct.pack(">Iiihh", seconds, cash, progress, 9, -512),
            )
            c.reg_write(UC_MIPS_REG_RA, E + 2048)
            c.reg_write(UC_MIPS_REG_SP, 0x210000)
            c.emu_start(E, E + 2048, count=600)
            assert (
                c.reg_read(UC_MIPS_REG_PC) == E + 2048
                and c.reg_read(UC_MIPS_REG_SP) == 0x210000
            )
            calls, selection, keys, play, erase = expected(
                i, choice, buttons, progress, cash, seconds
            )
            self.assertEqual(events, calls)
            self.assertEqual(c.mem_read(0x8FE2C, 1), bytes([selection]))
            self.assertEqual(c.mem_read(0x110020, 2), struct.pack(">H", keys))
            self.assertEqual(
                c.mem_read(0xBE3F8 + 16 * i, 16),
                struct.pack(
                    ">Iiihh",
                    seconds,
                    0 if erase else cash,
                    -1 if erase else progress,
                    0x1809 if erase else 9,
                    -512,
                ),
            )
            self.assertEqual(
                c.mem_read(0xE0A88, 4),
                struct.pack(">I", 0x151E327C if play else 0x88888888),
            )
            self.assertEqual(c.mem_read(0x8FDA8, 1), bytes([i if play else 136]))
            self.assertEqual(
                c.mem_read(0xBE3DF, 2), bytes([41, 0] if erase else [136, 136])
            )

        for args in itertools.product(
            range(3),
            range(4),
            range(0, 64, 4),
            [-1, 0, 3],
            [22, 32000],
            [0, 3599, 3600, 0xFFFFFFFF],
        ):
            run(*args)
