"""Compare primary and paired IDO output against the linked US slots."""
import csv
from itertools import zip_longest
from pathlib import Path
import shlex
import struct
import subprocess
import tempfile
import unittest


class PairedScheduleMixin:
    def compare_profiles(self, unit, name, flags, size, ref_counts, *,
                         primary_size=None, replay=None, variant="paired"):
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
        from tools.experiments.game_paired_ground_constructor_match import payload
        from tools.experiments.game_path_heading_turn_roles import bound_blob

        game = Path(__file__).resolve().parents[2] / "conker"
        target = "build/" + unit + ".o"
        plan = subprocess.check_output(["make", "-n", "-W", unit, target], cwd=game, text=True)
        paired = f"{target}.{variant}.compact"
        self.assertIn(f"--function-object {name}={paired}", plan)
        elf = (game / "build/conker.us.elf").read_bytes()
        symbols = {key: row[1] for _, key, row, _ in symbol_rows(elf) if key}
        self.assertEqual(symbols[name], int(name[5:], 16))

        with (game / "retail_word_patches.us.csv").open() as stream:
            rows = [r for r in csv.DictReader(stream) if r["function"] == name]

        def check_guards(obj):
            # Compare the unbound words as well. Equal linked addresses can
            # hide a stale symbol name or a moved HI16 / LO16 relocation.
            raw, raw_refs = payload(obj, name)
            fitted, fitted_refs = payload(game / target, name)

            def relocations(refs, offset):
                return "|".join(f"{kind}:{symbol}" for kind, symbol in refs.get(offset, ())) or "-"

            changed = []
            for offset in range(0, size, 4):
                before = struct.unpack_from(">I", raw, offset)[0]
                after = struct.unpack_from(">I", fitted, offset)[0]
                old = relocations(raw_refs, offset)
                new = relocations(fitted_refs, offset)
                if before != after or old != new:
                    changed.append((offset, before, after, old, new))
            actual = [(int(row["offset"], 0), int(row["expected"], 0),
                       int(row["replacement"], 0), row["expected_relocations"],
                       row["replacement_relocations"]) for row in rows]
            self.assertEqual(actual, changed)

        def words(obj, expected_refs, length=size):
            blob, refs = payload(obj, name)
            self.assertEqual(len(blob), length)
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
                if output == paired:
                    stream = words(obj, ref_counts[1])
                    check_guards(obj)
                    if replay:
                        replay(stream)
                else:
                    stream = words(obj, ref_counts[0], primary_size or size)
                return {i for i, (a, b) in enumerate(zip_longest(stream, expected)) if a != b}

        default = differences(target + ".compact")
        selected = differences(paired)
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


class TimedEffectScheduleTests(PairedScheduleMixin, unittest.TestCase):
    def test_timed_effect_profile(self):
        from tools.tests import game_timed_effect_callback_150e4cbc_oracle as oracle

        def replay(stream):
            visited = set()
            for count, case in enumerate(oracle.cases(), 1):
                vm = oracle.Oracle(stream, case)
                vm.run()
                visited.update(vm.visits)
                expected = oracle.reference(case, vm.initial)
                self.assertEqual(oracle.public(vm.memory), oracle.public(expected), case)
                self.assertEqual(vm.r[16:24], vm.before[16:24])
                self.assertEqual(vm.r[28:], vm.before[28:])
                self.assertEqual(vm.f[20:], vm.before_f[20:])
            self.assertEqual(count, 600)
            self.assertTrue(set(range(oracle.ENTRY, oracle.ENTRY + 328, 4)) <= visited)

        # The primary compilation is one word too long for the 82-word slot.
        default, selected = self.compare_profiles(
            "src/game/generated_111670.c", "func_150E4CBC", "-Wo,-nordstore",
            328, (4, 4, 4), primary_size=332, replay=replay)
        self.assertIn(82, default)
        self.assertEqual(len(selected), 30)


class EffectSizeTests(PairedScheduleMixin, unittest.TestCase):
    def test_surface_constructor(self):
        # The primary compilation has a redundant delay NOP. The paired
        # stream fits all 180 words without dropping an instruction.
        default, selected = self.compare_profiles(
            "src/game/generated_1E73B0.c", "func_151BE850",
            "-Wo,-rege,5", 720, (14, 14, 14), primary_size=724)
        self.assertIn(180, default)
        self.assertEqual(len(selected), 121)

    def test_animated_quad(self):
        # The primary compilation is short by one word. The selected
        # schedule fills the slot and still requires a latency NOP at 59.
        default, selected = self.compare_profiles(
            "src/game/generated_19F150.c", "func_15171D4C",
            "-Wo,-no_const_in_reg", 440, (7, 7, 7), primary_size=436)
        self.assertIn(109, default)
        self.assertIn(59, selected)
        self.assertEqual(len(selected), 59)


class ActorBurstTests(PairedScheduleMixin, unittest.TestCase):
    def test_actor_bound_burst(self):
        from tools.tests import game_actor_bound_burst_150b7b40_oracle as oracle

        def replay(stream):
            # The burst shares its owner with a separate paired compilation.
            # Compare the selected stream to retail through all providers.
            with (Path(__file__).resolve().parents[2] / "conker/conker.us.bin").open("rb") as rom:
                rom.seek(0xE4FF0)
                retail = struct.unpack(">484I", rom.read(1936))
            seen = set()
            for count, case in enumerate(oracle.cases(), 1):
                ref = oracle.Oracle(retail, case).run()
                vm = oracle.Oracle(stream, case).run()
                self.assertEqual(vm.calls, ref.calls)
                self.assertEqual(oracle.public(vm.memory), oracle.public(ref.memory))
                self.assertEqual(vm.r[2], ref.r[2])
                self.assertEqual(tuple(vm.r[16:24]) + tuple(vm.r[28:]), vm.saved)
                self.assertEqual(tuple(vm.f[20:]), vm.saved_fp)
                seen.update(vm.visits)
            self.assertEqual(count, 129)
            missing = set(range(oracle.ENTRY, oracle.ENTRY + 1936, 4)) - seen
            self.assertEqual([stream[(pc - oracle.ENTRY) // 4] for pc in missing], [0x3C013F80])

        default, selected = self.compare_profiles(
            "src/game/generated_E4070.c", "func_150B7B40",
            "-Wo,-rege,7", 1936, (42, 42, 42), primary_size=1932,
            replay=replay, variant="branch")
        self.assertIn(483, default)
        self.assertEqual(len(selected), 327)
        self.assertEqual(min(selected), 0xD4 // 4)
