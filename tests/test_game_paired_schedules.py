"""Compare primary and paired IDO output against the linked US slots."""
import csv
from pathlib import Path
import shlex
import struct
import subprocess
import tempfile
import unittest


class PairedScheduleMixin:
    def compare_profiles(self, unit, name, flags, size, ref_counts):
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
        from tools.experiments.game_paired_ground_constructor_match import payload
        from tools.experiments.game_path_heading_turn_roles import bound_blob

        game = Path(__file__).resolve().parents[2] / "conker"
        target = "build/" + unit + ".o"
        plan = subprocess.check_output(["make", "-n", "-W", unit, target], cwd=game, text=True)
        paired = target + ".paired.compact"
        self.assertIn(f"--function-object {name}={paired}", plan)
        elf = (game / "build/conker.us.elf").read_bytes()
        symbols = {key: row[1] for _, key, row, _ in symbol_rows(elf) if key}
        self.assertEqual(symbols[name], int(name[5:], 16))

        def words(obj, expected_refs):
            blob, refs = payload(obj, name)
            self.assertEqual(len(blob), size)
            self.assertEqual(len(refs), expected_refs)
            return tuple(bound_blob(blob, refs, symbols))

        with (game / "conker.us.bin").open("rb") as rom:
            rom.seek(symbols[name] - 0x15000000 + 0x2D4B0)
            retail = rom.read(size)
        pos = elf_slot_offset(elf, symbols[name], len(retail))
        self.assertEqual(elf[pos:pos + len(retail)], retail)
        expected = struct.unpack(f">{size // 4}I", retail)
        self.assertEqual(words(game / target, ref_counts[2]), expected)

        def differences(output):
            cmd, = [shlex.split(line) for line in plan.splitlines()
                    if "/cc -c " in line and f" -o {output} " in line]
            self.assertEqual(flags in cmd, output == paired)
            with tempfile.TemporaryDirectory() as folder:
                obj = Path(folder) / "owner.o"
                subprocess.run([*cmd[:-2], obj, unit], cwd=game, check=True)
                stream = words(obj, ref_counts[1] if output == paired else ref_counts[0])
                return {i for i, word in enumerate(stream) if word != expected[i]}

        default = differences(target + ".compact")
        selected = differences(paired)
        with (game / "retail_word_patches.us.csv").open() as stream:
            rows = [r for r in csv.DictReader(stream) if r["function"] == name]
        self.assertEqual([int(r["offset"], 0) // 4 for r in rows], sorted(selected))
        self.assertTrue(all(not row["insert_after"] and row["omit"] == "false" for row in rows))
        return default, selected


class QuadScheduleTests(PairedScheduleMixin, unittest.TestCase):
    def test_quad_profile(self):
        default, selected = self.compare_profiles(
            "src/game/generated_13AE20.c", "func_1510E120",
            "-Wo,-no_const_in_reg,-nordstore", 616, (15, 19, 17))
        self.assertEqual(len(default), 116)
        self.assertEqual(len(selected), 78)
        self.assertEqual(selected - default, {104, *range(137, 146)})
        self.assertEqual(len(default - selected), 48)
