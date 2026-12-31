"""Actor pose matrix setup, sparse joint overrides and animation displacement."""

import itertools
from pathlib import Path
import shlex
import struct
import subprocess
import tempfile
import unittest

ENTRY = 0x1502DB84
NAME = "func_1502DB84"


class ActorPoseTest(unittest.TestCase):
    def test_pose(self):
        try:
            import unicorn
        except ImportError:
            self.skipTest("Requires Unicorn")
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
        from tools.experiments.game_paired_ground_constructor_match import payload
        from tools.experiments.game_path_heading_turn_roles import bound_blob

        root = Path(__file__).resolve().parents[2] / "conker"
        path = root / "build/conker.us.elf"
        rom = root / "conker.us.bin"
        if not path.exists() or not rom.exists():
            self.skipTest("Requires local US build and retail image")
        elf = path.read_bytes()
        symbols = {name: row[1] for _, name, row, _ in symbol_rows(elf) if name}
        source = "src/game/generated_58F80.c"
        target = "build/" + source + ".o"
        plan = subprocess.check_output(["make", "-n", "-W", source, target], cwd=root, text=True)
        command, = [shlex.split(line) for line in plan.splitlines()
                    if "/cc -c " in line and line.endswith(" -o " + target + ".compact " + source)]
        with tempfile.TemporaryDirectory(dir="/tmp") as tmp:
            obj = Path(tmp) / "pose.o"
            subprocess.run(command[:-2] + [obj, source], cwd=root, check=True)
            raw, refs = payload(obj, NAME)
        direct = struct.pack(">237I", *bound_blob(raw, refs, symbols))
        pos = elf_slot_offset(elf, ENTRY, 948)
        retail = rom.read_bytes()[0x5B034:0x5B034 + 948]
        self.assertEqual(elf[pos:pos+948], retail)
        self.assertEqual(len(refs), 42)
        self.assertEqual(sum(direct[i:i+4] != retail[i:i+4] for i in range(0, 948, 4)), 48)
        self.assertEqual(direct[46*4:49*4], retail[46*4:49*4])
        for label, code in (("direct", direct), ("retail", retail)):
            with self.subTest(body=label):
                self.exercise(code, symbols)

    def exercise(self, code, symbols):
        from unicorn import UC_ARCH_MIPS, UC_HOOK_CODE, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32, Uc
        from unicorn.mips_const import (UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_RA,
                                        UC_MIPS_REG_SP, UC_MIPS_REG_V0, UC_MIPS_REG_PC)

        u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        u.mem_map(0, 0x400000)
        u.mem_map(0x10000000, 0x200000)
        u.mem_map(0x15000000, 0x200000)
        u.mem_write(ENTRY, code)
        stack, definition, pairs, animation = 0x380000, 0x310000, 0x320000, 0x330000
        actor = symbols["D_800CC2D0"] & 0x1FFFFFFF

        def put(addr, fmt, *values):
            u.mem_write(addr & 0x1FFFFFFF, struct.pack(">" + fmt, *values))

        def get(addr):
            return struct.unpack(">I", u.mem_read(addr & 0x1FFFFFFF, 4))[0]

        calls = []
        tables = []

        def helper(cpu, addr, size, name):
            calls.append(name)
            if name == "func_1503CF20" and model == "load":
                put(symbols["D_800D19A0"], "I", definition)
            if name == "bzero":
                self.assertEqual(cpu.reg_read(UC_MIPS_REG_A1), 8)
                cpu.mem_write(cpu.reg_read(UC_MIPS_REG_A0), bytes(8))
            if name == "func_150A81D0":
                pointer = get(cpu.reg_read(UC_MIPS_REG_SP) + 24)
                tables.append(bytes(cpu.mem_read(pointer, 8)) if pointer else None)
            cpu.reg_write(UC_MIPS_REG_V0, 8 if name == "func_1502DB20" else 0)

        for name in ("func_1503CF20", "func_1502DB20", "func_1502FD70", "bzero",
                     "func_15033FE0", "func_1502D824", "func_150A81D0"):
            addr = symbols[name]
            u.mem_write(addr, struct.pack(">II", 0x03E00008, 0))
            u.hook_add(UC_HOOK_CODE, helper, name, begin=addr, end=addr)

        put(symbols["D_800C4ED0"], "H", 8)
        put(symbols["D_800D1C90"], "I", definition)
        put(symbols["D_8008422C"] + 4, "I", pairs)
        put(symbols["D_800C3E88"], "I", 0x340000)
        put(symbols["D_800C3E8C"], "I", 0x340000)
        put(symbols["D_80088554"], "i", 65536)
        put(actor + 0x2D0, "I", animation)
        put(actor + 0x3C, "f", 3)
        put(actor + 0x14C, "f", 2)
        put(animation + 24, "f", 4)
        for model, capacity, mapping, flags in itertools.product(
                ("cached", "load", "missing"), (7, 8), (0, 1, 2), range(8)):
            calls.clear()
            tables.clear()
            put(symbols["D_800D19A0"], "I", definition if model == "cached" else 0)
            put(symbols["D_800C3E7C"], "H", capacity)
            put(symbols["D_800C3E7A"], "H", 0)
            put(symbols["D_80088558"], "I", 32)
            put(definition + 41, "B", int(mapping != 0))
            u.mem_write(pairs, bytes([1, 4, 7, 9, 1, 6, 255] if mapping == 2 else [255]))
            put(actor + 0x1D4, "I", 1)
            put(actor + 0x1F8, "fB", 1, flags)
            put(actor + 0x246, "B", 64)
            u.reg_write(UC_MIPS_REG_SP, stack)
            u.reg_write(UC_MIPS_REG_RA, ENTRY + 4096)
            u.reg_write(UC_MIPS_REG_A0, 0x350000)
            u.reg_write(UC_MIPS_REG_A1, 0)
            u.emu_start(ENTRY, ENTRY + 4096, count=1000)
            self.assertEqual(u.reg_read(UC_MIPS_REG_PC), ENTRY + 4096)
            self.assertEqual(u.reg_read(UC_MIPS_REG_SP), stack)
            self.assertEqual(calls.count("func_1503CF20"), int(model != "cached"))
            if model == "missing" or capacity < 8:
                self.assertEqual(get(actor + 0x1D4), 0)
                self.assertEqual(tables, [])
                continue
            self.assertEqual(get(actor + 0x1D4), 0x340000)
            expected = (None, bytes(8), bytes([0, 6, 0, 0, 0, 0, 0, 9]))[mapping]
            self.assertEqual(tables, [expected])
            self.assertEqual(u.mem_read(actor + 0x1FC, 1)[0], flags & ~3 if flags & 2 else flags | 1)
            delta = 3 if flags & 2 else 2 if flags & 4 else 1
            self.assertEqual(u.mem_read(actor + 0x1F4, 8), struct.pack(">ff", delta, 2))
            self.assertEqual(u.mem_read(animation + 16, 4), struct.pack(">f", 3))
