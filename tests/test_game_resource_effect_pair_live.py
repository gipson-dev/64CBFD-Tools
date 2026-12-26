"""Replay installed resource effects against the original instructions and C oracle."""
import csv
from pathlib import Path
import struct
import subprocess
import tempfile
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests import game_resource_effect_pair_150ebc80_match_guest as guest
from tools.tests.game_resource_effect_pair_150ebc80_match_native import native_support
from tools.tests.test_game_projected_packet_draw import native_command

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "conker"


class ResourceEffectTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rom = (GAME / "conker.us.bin").read_bytes()
        cls.words = list(struct.unpack_from(">142I", rom, 0x119130))

    def test_link_and_caller(self):
        elf = (GAME / "build/conker.us.elf").read_bytes()
        symbols = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        offset = elf_slot_offset(elf, guest.ENTRY, 568)
        self.assertEqual(list(struct.unpack_from(">142I", elf, offset)), self.words)
        obj = GAME / "build/src/game/generated_1188E0.c.o"
        code, refs = payload(obj, "func_150EBC80")
        self.assertEqual(len(refs), 12)
        self.assertEqual(bound_blob(code, refs, symbols), self.words)
        _, caller = payload(obj, "func_150EB484")
        self.assertEqual(caller[0xB0][0][1], "func_150EBC80")
        with (GAME / "retail_word_patches.us.csv").open() as ledger:
            self.assertFalse(any(r["function"] == "func_150EBC80" for r in csv.DictReader(ledger)))

    def test_guest(self):
        visited = set()
        for case in guest.corpus():
            machine = guest.Machine(self.words, case)
            memory, calls, observations = guest.reference(
                case, guest.fixture(case), machine.before, machine.saved_f)
            machine.run()
            self.assertEqual(machine.memory, memory)
            self.assertEqual(machine.calls, calls)
            self.assertEqual(machine.observations, observations)
            self.assertEqual(machine.f[20:], machine.saved_f)
            self.assertEqual((machine.rng, machine.frng), (4, 2))
            visited.update(machine.visits)
        self.assertEqual(len(visited.intersection(range(guest.ENTRY, guest.ENTRY+568, 4))), 137)

    def test_native(self):
        support, count = native_support(self.words, live=True)
        self.assertEqual(count, 799)
        source = (GAME / "src/game/resource_effect_pair.c").read_text()
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "pair.c"
            exe = src.with_suffix(".out")
            for old, new in [("", ""), ("* 0.5f", "* 1.0f"), ("% 21U", "% 22U"),
                             ("burstParameter = D_800A14FC;", "burstParameter = 1.640999913f;")]:
                body = source.replace(old, new)
                if old:
                    self.assertNotEqual(body, source)
                src.write_text(body + "\n" + support)
                for opt in (("-O2",) if old else ("-O0", "-O2", "-O3")):
                    subprocess.run(native_command(opt) + [
                        "-fstrict-aliasing", "-flto", "-fno-builtin", str(src), "-o", str(exe)
                    ], cwd=ROOT, check=True)
                    self.assertEqual(subprocess.run([exe], timeout=60).returncode, 11 if old else 0)


if __name__ == "__main__":
    unittest.main()
