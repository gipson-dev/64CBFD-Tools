"""Check multiplayer setup against independently compacted rosters and launch masks."""

import unittest
from pathlib import Path

ENTRY = 0x151E2834


class MatchSetupTest(unittest.TestCase):
    def test_launch(self):
        try:
            from unicorn import (
                UC_ARCH_MIPS, UC_HOOK_CODE, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32, Uc,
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
        pos = elf_slot_offset(elf, ENTRY, 2192)
        code = elf[pos : pos + 2192]
        self.assertEqual(code, rom.read_bytes()[0x20FCE4:0x210574])
        u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        for base in (0, 0x10000000, 0x15000000):
            u.mem_map(base, 0x200000)
        u.mem_write(ENTRY, code)

        def hook(cpu, addr, size, user):
            args = [cpu.reg_read(UC_MIPS_REG_A0 + i) for i in range(4)]
            if addr == 0x15017790:
                checkpoints.append(addr)
                self.assertEqual(bytes(cpu.mem_read(0x8FE44, 16)), bytes(players))
                self.assertEqual(bytes(cpu.mem_read(0xE0C00, 16)), bytes(teams))
            elif addr == 0x100226F0:
                cpu.mem_write(args[0] & 0xFFFFFF, bytes(args[1]))
            elif addr == 0x1501C730:
                sp = cpu.reg_read(UC_MIPS_REG_SP) & 0xFFFFFF
                mask = int.from_bytes(cpu.mem_read(sp + 16, 4), "big")
                launches.append((*args, mask))
            cpu.reg_write(UC_MIPS_REG_V0, 0)

        for addr in (0x15017790, 0x100226F0, 0x151E7EF8, 0x1501C730):
            u.mem_write(addr, bytes.fromhex("03e0000800000000"))
            u.hook_add(UC_HOOK_CODE, hook, begin=addr, end=addr)
        u.mem_write(0x8FDD4, bytes.fromhex("80110000"))
        u.mem_write(0xAB68C, bytes.fromhex("00000027000000000300"))
        u.mem_write(0x8FF37, bytes(range(17)))
        for case in range(544):
            count = case % 17
            enabled = (case // 17) & 1
            players = [i if (case >> (i % 9)) & 1 else 255 for i in range(16)]
            players[0] = 0
            teams = [(i + case) % 4 for i in range(16)]
            u.mem_write(0x8FE44, bytes(players))
            u.mem_write(0xE0C00, bytes(teams))
            u.mem_write(0x8FD70, bytes([count]))
            u.mem_write(0x8FD9C, bytes([enabled]))
            if enabled and 0 < count < 8:
                for table in (players, teams):
                    table[count : 16 - count] = table[2 * count :]
            active = [i for i, player in enumerate(players) if player != 255]
            expected = sum(1 << i for i in active)
            checkpoints = []
            launches = []
            u.reg_write(UC_MIPS_REG_SP, 0x80180000)
            u.reg_write(UC_MIPS_REG_RA, 0x151FF000)
            u.emu_start(ENTRY, 0x151FF000, count=5000)
            self.assertEqual(u.reg_read(UC_MIPS_REG_PC), 0x151FF000)
            self.assertEqual(checkpoints, [0x15017790])
            self.assertEqual(launches, [(6, 39, 0, len(active), expected)], case)
            self.assertEqual(u.mem_read(0x8FD88, 1)[0], len(active))
            self.assertEqual(bytes(u.mem_read(0x87270, 16)), bytes([3]) * 16)
            self.assertEqual(bytes(u.mem_read(0x84061, 3)), bytes(players[1:4]))
