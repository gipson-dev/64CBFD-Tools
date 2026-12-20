"""Check the linked segment events and paired endpoint effects with deterministic engine helpers."""

import struct
import unittest
from pathlib import Path

ENTRY = 0x151C899C


class SegmentEffectsTest(unittest.TestCase):
    def test_segment_effects(self):
        try:
            from unicorn import (
                UC_ARCH_MIPS, UC_HOOK_CODE, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32, Uc,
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
        self.assertEqual(code, rom.read_bytes()[0x1F5E4C:0x1F647C])
        u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        for base in (0, 0x10000000, 0x15000000):
            u.mem_map(base, 0x200000)
        u.mem_write(ENTRY, code)

        caller = 0x151C86AC
        start = elf_slot_offset(elf, caller, 0x134)
        u.mem_write(caller, elf[start:start + 0x134])
        constants = elf_slot_offset(elf, 0x800AAC30, 64)
        u.mem_write(0xAAC30, elf[constants:constants + 64])

        def word(n):
            return struct.pack(">I", n)

        def hook(cpu, addr, size, data):
            a0, a1 = [cpu.reg_read(UC_MIPS_REG_A0 + j) for j in range(2)]
            calls.append(addr)
            if addr == 0x1514FBFC:
                bursts.append(struct.unpack(">f", cpu.mem_read(a0 + 44, 4))[0])
                rotations.append(struct.unpack(">h", cpu.mem_read(a0 + 12, 2))[0])
            if addr == 0x151602C0:
                flashes.append(struct.unpack(">iii", cpu.mem_read(a1, 12)))
            if addr == 0x1516972C:
                self.assertEqual(a0, 0x80110000)
            cpu.reg_write(UC_MIPS_REG_V0, int(addr == 0x151C87E0 and accepted))

        for addr in (0x151C87E0, 0x1514FBFC, 0x150ADA20, 0x151602C0, 0x150ADA68,
                     0x150E7FEC, 0x15164F0C, 0x151D8868, 0x1505D024, 0x10010F88,
                     0x1000FA64, 0x1516972C):
            u.mem_write(addr, word(0x03E00008) + word(0x44800000 if addr == 0x150ADA68 else 0))
            u.hook_add(UC_HOOK_CODE, hook, begin=addr, end=addr)

        u.mem_write(0x110034, struct.pack(">9f", 1.5, -2.5, 3, 4, 5, 6, 7, 8, 9))
        u.mem_write(0x11016A, struct.pack(">h", 11))
        u.mem_write(0x11017C, struct.pack(">h", 12))
        u.mem_write(0x110196, bytes([16]))
        u.mem_write(0x110138, word(77))
        u.mem_write(0x120318, word(0x80130000))
        for event, accepted in ((0x20, False), (0x20, True), (0x3A, True)):
            calls, bursts, rotations, flashes = [], [], [], []
            packet = word(0x80120000) + word(77) if event == 0x20 else word(77) + bytes([2])
            u.mem_write(0x140000, packet)
            for j, arg in enumerate((0x80110000, 0x80140000, event)):
                u.reg_write(UC_MIPS_REG_A0 + j, arg)
            u.reg_write(UC_MIPS_REG_SP, 0x180000)
            u.reg_write(UC_MIPS_REG_RA, ENTRY + 2048)
            u.emu_start(caller, ENTRY + 2048, count=1500)
            self.assertEqual(u.reg_read(UC_MIPS_REG_PC), ENTRY + 2048)
            self.assertEqual(u.reg_read(UC_MIPS_REG_SP), 0x180000)
            if not accepted:
                self.assertEqual(calls, [0x151C87E0])
                continue
            self.assertEqual(bursts, [1.5, 4])
            self.assertEqual(rotations, [11, 12])
            self.assertEqual(flashes, [(1, -2, 3), (4, 5, 6)])
            self.assertEqual(calls.count(0x150E7FEC), 2)
            for helper in (0x15164F0C, 0x151D8868, 0x1505D024):
                self.assertEqual(calls.count(helper), int(event == 0x20))
            self.assertEqual(calls[-4:], [0x10010F88, 0x150ADA20, 0x1000FA64, 0x1516972C])
