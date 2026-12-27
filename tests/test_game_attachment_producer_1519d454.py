"""Check Attachment producer ring bounds and loss handling in the linked image."""

import struct
import unittest
from pathlib import Path

ENTRY = 0x1519D454


class AttachmentProducerTest(unittest.TestCase):
    def test_emission_and_wraparound(self):
        self.assertEqual(len(self.replay()), 16)

    def replay(self, raw=None):
        snapshots = []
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
        pos = elf_slot_offset(elf, ENTRY, 1440)
        code = elf[pos : pos + 1440]
        self.assertEqual(code, rom.read_bytes()[0x1CA904:0x1CAEA4])
        u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        for address in (0, 0x15000000):
            u.mem_map(address, 0x200000)
        u.mem_write(ENTRY, code if raw is None else raw)
        effect, payload, ring, owner = 0x110000, 0x111000, 0x112000, 0x113000
        attach, retire, create, random = 0x1519E304, 0x1519CFA0, 0x151491F4, 0x150ADA20

        def helper(cpu, address, size, data):
            calls.append(address)
            result = bound if address == attach else 5 if address == random else 0
            cpu.reg_write(UC_MIPS_REG_V0, result)

        for address in (attach, retire, create, random):
            u.mem_write(address, struct.pack(">II", 0x03E00008, 0))
            u.hook_add(UC_HOOK_CODE, helper, begin=address, end=address)
        u.mem_write(0xBE9A4, struct.pack(">ff", 1, 1))
        for bound in (0, 1):
            for initialized in (0, 4):
                for credit in (1.0, 1.25, 2.0, 4.5):
                    calls = []
                    u.mem_write(effect, bytes(0x4000))
                    u.mem_write(effect + 148, struct.pack(">II", ring, payload))
                    u.mem_write(effect + 30, struct.pack(">H", initialized))
                    u.mem_write(effect + 37, bytes([4]))
                    u.mem_write(effect + 44, bytes([2, 1, 3]))
                    u.mem_write(payload, struct.pack(">I", owner))
                    u.mem_write(payload + 44, struct.pack(">f", credit))
                    u.mem_write(owner, struct.pack(">I", 1))
                    u.mem_write(owner + 20, struct.pack(">f", 8))
                    u.reg_write(UC_MIPS_REG_A0, effect)
                    u.reg_write(UC_MIPS_REG_RA, ENTRY + 4096)
                    u.reg_write(UC_MIPS_REG_SP, 0x180000)
                    u.emu_start(ENTRY, ENTRY + 4096, count=2000)
                    self.assertEqual(u.reg_read(UC_MIPS_REG_PC), ENTRY + 4096)
                    self.assertEqual(u.reg_read(UC_MIPS_REG_V0), 1)
                    self.assertEqual(u.reg_read(UC_MIPS_REG_SP), 0x180000)
                    snapshots.append((tuple(calls), bytes(u.mem_read(effect, 0x4000))))
                    if not bound:
                        self.assertEqual(calls, [attach, retire, create] if initialized else [attach])
                        continue
                    emitted = {1.0: 0, 1.25: 1, 2.0: 1, 4.5: 4}[credit]
                    self.assertEqual(calls, [attach] + [random] * emitted)
                    count = min(3, 2 + emitted)
                    back = (3 + emitted) % 4
                    front = (back - count) % 4
                    self.assertEqual(u.mem_read(effect + 44, 3), bytes([count, front, back]))
                    self.assertEqual(u.mem_read(payload + 44, 4), struct.pack(">f", credit - emitted))
                    for index in range(count):
                        offset = ((front + index) % 4) * 36
                        self.assertEqual(u.mem_read(ring + offset, 4), struct.pack(">f", 8))
        return snapshots
