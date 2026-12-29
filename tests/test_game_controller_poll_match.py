"""Compare physical and recorded controller histories against retail polling."""
import csv
import random
import struct
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

ENTRY = 0x1501BBB8
READ, GET, EEPROM, PLAY = 0x10023440, 0x10024C84, 0x1501C57C, 0x151DD8C0


def filtered(x):
    return max(x - 7, 0) if x >= 0 else min(x + 7, 0)


def fixtures():
    rng = random.Random(781)
    axes = [-128, -8, -7, -1, 0, 7, 8, 127]
    for case in range(512):
        mode = 29 if case < 256 and case & 16 else 3
        limit = (case // 3) % 6 - 1 if case < 256 else case - 384
        flags = ((case >> 5 & 1)*2, (case >> 6 & 1)*2)
        ports = rng.choices([0, 1, 2, 3, 4, 255], k=4) if case & 128 else [0, 1, 2, 3]
        history = [rng.randrange(65536) for _ in range(20)]
        pending = history[16:]
        pads = []
        for p in range(4):
            pads.append((rng.randrange(65536), axes[(case+p) % 8],
                         axes[(case//8+p) % 8], case >> p & 1))
        mask = 15 ^ (case & 15)
        physical, final = [], []
        for i, p in enumerate(ports):
            buttons = x = y = 0
            if p < 4 and (mode == 29 or i < limit):
                if not pads[p][3]:
                    buttons, x, y = pads[p][:3]
                buttons |= pending[p]
                pending[p] = 0
            physical.append((buttons, filtered(x), filtered(y)))
            if any(flags):
                if i == 0:
                    buttons, x, y = buttons & 0x1000 | 0x8001, -7, 8
                final.append((buttons, x, y))
            else:
                final.append(physical[-1])
        def edges(values, start):
            return [v[0] & ~history[start+i] for i, v in enumerate(values)]
        expected = ([p[0] for p in final] + [p[0] for p in physical] +
                    edges(final, 0) + history[12:16] + pending + edges(physical, 4))
        yield mode, limit, flags, ports, history, pads, mask, expected, physical, final


class ControllerPollTests(unittest.TestCase):
    def test_histories(self):
        try:
            from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32, UC_HOOK_CODE
            from unicorn.mips_const import (UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2,
                                            UC_MIPS_REG_RA, UC_MIPS_REG_SP, UC_MIPS_REG_V0,
                                            UC_MIPS_REG_PC)
        except ImportError:
            self.skipTest("Requires Unicorn")
        root = Path(__file__).resolve().parents[2] / "conker"
        image = root / "build/conker.us.elf"
        binary = root / "conker.us.bin"
        if not image.exists() or not binary.exists():
            self.skipTest("Requires local production ELF and retail image")
        elf, rom = image.read_bytes(), binary.read_bytes()
        u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0, 0x400000)
        u.mem_map(0x10000000, 0x30000)
        u.mem_map(0x15000000, 0x200000)
        for addr, pos, size in [(ENTRY, 0x49068, 1112), (PLAY, 0x20AD70, 172)]:
            loc = elf_slot_offset(elf, addr, size)
            self.assertEqual(elf[loc:loc+size], rom[pos:pos+size])
            u.mem_write(addr, elf[loc:loc+size])
        self.assertEqual(rom.count(struct.pack(">I", 0x0C000000 | ((ENTRY >> 2) & 0x3FFFFFF))), 2)

        def helper(cpu, addr, size, data):
            calls.append(addr)
            if addr == READ:
                self.assertEqual([cpu.reg_read(r) for r in (UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2)],
                                 [0x800BE900, 0x800BE990, 1])
                self.assertEqual(cpu.mem_read(0xBE718, 8), struct.pack(">4H", *history[12:16]))
            if addr == GET:
                cpu.mem_write(cpu.reg_read(UC_MIPS_REG_A0), raw)

        for addr in (READ, GET, EEPROM, PLAY):
            if addr != PLAY:
                u.mem_write(addr, struct.pack(">II", 0x03E00008, 0))
            u.hook_add(UC_HOOK_CODE, helper, begin=addr, end=addr)

        # Reverse only the guarded register changes, retaining linked addresses.
        retail = bytes(u.mem_read(ENTRY, 1112))
        direct = bytearray(retail)
        changed = set()
        with (root / "retail_word_patches.us.csv").open(newline="") as stream:
            for row in csv.DictReader(stream):
                if row["function"] != "func_1501BBB8":
                    continue
                self.assertEqual(row["expected_relocations"], row["replacement_relocations"])
                at = int(row["offset"], 0)
                self.assertNotIn(at, changed)
                changed.add(at)
                word = struct.unpack_from(">I", retail, at)[0]
                delta = int(row["expected"], 0) ^ int(row["replacement"], 0)
                op = word >> 26
                fields = 0x03FFF800 if op == 0 else 0x03E00000 if op == 1 else 0x03FF0000
                self.assertEqual(delta & ~fields, 0)
                self.assertEqual(word & fields, int(row["replacement"], 0) & fields)
                struct.pack_into(">I", direct, at, word ^ delta)
        # Only the two history loop bounds and button snapshots need remapping.
        bounds = {147, 148, 199, 220, 221, 270}
        snapshots = {155, 158, 160, 162, 226, 229, 232}
        self.assertEqual(changed, {4 * i for i in bounds | snapshots})
        for code in (retail, bytes(direct)):
            u.mem_write(ENTRY, code)
            u.ctl_remove_cache(ENTRY, ENTRY+1112)
            for mode, limit, flags, ports, history, pads, mask, expected, physical, final in fixtures():
                calls = []
                raw = b"".join(struct.pack(">HbbBx", *p) for p in pads)
                u.mem_write(0xBE700, struct.pack(">20H", *history))
                u.mem_write(0xBE748, b"".join(struct.pack(">H4B", b, 0, 0, 55, 66) for b in history[12:16]))
                u.mem_write(0xBE918, bytes([77])*24)
                u.mem_write(0x84060, bytes(ports) + bytes(1))
                u.mem_write(0x8FD90, bytes([limit & 255]))
                u.mem_write(0xBE9F0, struct.pack(">I", mode))
                u.mem_write(0xE0B94, bytes(flags))
                u.mem_write(0xE0A70, struct.pack(">II", 0x180000, 0))
                u.mem_write(0x180000, struct.pack(">bbHH", -7, 8, 10, 0x8001))
                u.reg_write(UC_MIPS_REG_SP, 0x220000)
                u.reg_write(UC_MIPS_REG_RA, ENTRY+1112)
                u.emu_start(ENTRY, ENTRY+1112, count=2000)
                self.assertEqual(u.reg_read(UC_MIPS_REG_PC), ENTRY+1112)
                self.assertEqual(u.reg_read(UC_MIPS_REG_V0), 0x800BE730)
                self.assertEqual(u.reg_read(UC_MIPS_REG_SP), 0x220000)
                self.assertEqual(calls, [READ, GET, EEPROM] + ([PLAY] if any(flags) else []))
                self.assertEqual(u.mem_read(0xBE740, 1), bytes([mask]))
                self.assertEqual(u.mem_read(0x84064, 1), bytes([1]))
                self.assertEqual(u.mem_read(0xBE700, 40) + u.mem_read(0xBE930, 8),
                                 struct.pack(">24H", *expected))
                for address, values, tail in [(0xBE918, physical, (77, 77)), (0xBE748, final, (55, 66))]:
                    self.assertEqual(u.mem_read(address, 24),
                                     b"".join(struct.pack(">HbbBB", *p, *tail) for p in values))
