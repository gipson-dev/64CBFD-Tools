"""Exercise the beam callback with cached aim, suppression and stale actor tags."""

from importlib.util import find_spec
import struct
import unittest
from pathlib import Path

ENTRY = 0x15101378


class BeamAnchorTest(unittest.TestCase):
    def test_contact_distance_tip_visibility_and_suppression(self):
        if not find_spec("unicorn"):
            self.skipTest("Requires Unicorn")
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

        root = Path(__file__).resolve().parents[2] / "conker"
        path = root / "build/conker.us.elf"
        rom = root / "conker.us.bin"
        if not path.exists() or not rom.exists():
            self.skipTest("Requires local build and retail image")
        elf = path.read_bytes()
        pos = elf_slot_offset(elf, ENTRY, 1612)
        code = elf[pos : pos + 1612]
        self.assertEqual(code, rom.read_bytes()[0x12E828:0x12EE74])
        from tools.experiments.game_actor_state_tick_integration import symbol_rows
        from tools.experiments.game_paired_ground_constructor_match import payload
        from tools.experiments.game_path_heading_turn_roles import bound_blob
        import shlex
        import subprocess
        import tempfile

        source = "src/game/generated_12DAB0.c"
        target = "build/" + source + ".o"
        plan = subprocess.check_output(["make", "-n", "-W", source, target], cwd=root, text=True)
        command, = [shlex.split(line) for line in plan.splitlines()
                    if "/cc -c " in line and line.endswith(" -o " + target + ".compact " + source)]
        with tempfile.TemporaryDirectory(dir="/tmp") as tmp:
            obj = Path(tmp) / "beam.o"
            subprocess.run(command[:-2] + [obj, source], cwd=root, check=True)
            raw, refs = payload(obj, "func_15101378")
        symbols = {name: row[1] for _, name, row, _ in symbol_rows(elf) if name}
        direct = struct.pack(">403I", *bound_blob(raw, refs, symbols))
        changes = {i for i in range(403) if direct[4*i:4*i+4] != code[4*i:4*i+4]}
        self.assertEqual(len(changes), 46)
        self.assertTrue(changes.isdisjoint({160, 180, 183, 184, 188}))
        for label, instructions in (("linked", code), ("direct", direct)):
            with self.subTest(body=label):
                self.exercise(instructions)

    def exercise(self, code):
        from unicorn import (
            UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32, Uc,
        )
        from unicorn.mips_const import (
            UC_MIPS_REG_A0, UC_MIPS_REG_PC, UC_MIPS_REG_RA,
            UC_MIPS_REG_SP, UC_MIPS_REG_V0,
        )

        u = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        for address in (0, 0x10000000, 0x15000000):
            u.mem_map(address, 0x200000)
        u.mem_write(ENTRY, code)
        write = u.mem_write

        def word(address, value):
            write(address, struct.pack(">I", value))

        actor, parent, aim = 0x100000, 0x101000, 0x102000
        impact, tip = 0x110000, 0x111000
        state = actor + 0x110
        word(state, 0x80000000 | parent)
        word(state + 40, 0x80000000 | impact)
        word(state + 52, 0x80000000 | tip)
        word(parent, 1)
        word(parent + 468, 0x80108000)
        word(parent + 796, 0x80000000 | aim)
        write(state + 35, bytes([2]))
        write(aim + 184, struct.pack(">fff", 80, 0, 0))
        write(aim + 232, struct.pack(">fff", 0.5, 0, 0))
        write(aim + 244, bytes(range(18)))
        write(0x15143134, struct.pack(">II", 0x03E00008, 0))

        def tick():
            u.reg_write(UC_MIPS_REG_A0, 0x80000000 | actor)
            u.reg_write(UC_MIPS_REG_RA, ENTRY + 4096)
            u.reg_write(UC_MIPS_REG_SP, 0x180000)
            u.emu_start(ENTRY, ENTRY + 4096, count=2000)
            self.assertEqual(u.reg_read(UC_MIPS_REG_PC), ENTRY + 4096)
            self.assertEqual(u.reg_read(UC_MIPS_REG_SP), 0x180000)
            return u.reg_read(UC_MIPS_REG_V0)

        for mode in (1, 2, 3, 0):
            write(aim + 265, bytes([mode]))
            for distance in (40, 80):
                write(aim + 180, struct.pack(">f", distance))
                self.assertEqual(tick(), 1)
                self.assertEqual(u.mem_read(impact + 272, 1)[0], int(mode == 1))
                self.assertEqual(u.mem_read(tip + 172, 1)[0], int(mode in (2, 3)))
                self.assertEqual(u.mem_read(actor + 64, 4), struct.pack(">f", 80 if mode else 1000))
                if mode == 1:
                    expected = 80 if distance == 40 else 60
                    self.assertEqual(u.mem_read(impact + 52, 4), struct.pack(">f", expected))
                    self.assertEqual(u.mem_read(impact + 274, 18), bytes(range(18)))

        # Use the uncached ray path. Supply a collision result and a distance
        # through the helpers' return registers. The endpoint is preloaded.
        write(state + 35, bytes([0]))
        write(0x150AC9C0, struct.pack(">III", 0x8C020100, 0x03E00008, 0))
        write(0x15143E64, struct.pack(">III", 0xC4000104, 0x03E00008, 0))
        for hit, distance in ((1, 80), (0, 40), (1, 40), (0, 80)):
            word(0x100, hit)
            write(0x104, struct.pack(">f", distance))
            write(actor + 64, struct.pack(">fff", distance, 0, 0))
            write(state + 68, struct.pack(">f", -1))
            self.assertEqual(tick(), 1)
            self.assertEqual(u.mem_read(state + 35, 1)[0], hit)
            self.assertEqual(u.mem_read(impact + 272, 1)[0], hit)
            self.assertEqual(u.mem_read(state + 68, 4), struct.pack(">f", distance if hit else -1))
            if hit:
                expected = 60 if distance == 80 else 40
                self.assertEqual(u.mem_read(impact + 52, 4), struct.pack(">f", expected))

        write(state + 35, bytes([2]))
        write(0xC35EA, bytes([1]))
        write(parent + 116, bytes([15]))
        self.assertEqual(tick(), 1)
        self.assertEqual(u.mem_read(state + 35, 1)[0], 2)
        write(parent + 59, bytes([1]))
        self.assertEqual(tick(), 0)
