"""Guard, relocation, owner, and image gates for func_150E9178."""

import csv
import io
from pathlib import Path
import shlex
import struct
import subprocess
import unittest

from tools.check_game_data_layout import audit_layout
from tools.experiments import game_extended_weighted_emitter_guard_match as match
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_four_head_lookup_match import payload
from tools.pad_generated_object import emit_padded_assembly, parse_object, parse_relocation_spec


class GameExtendedWeightedEmitterGuardMatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2]
        cls.output = cls.root / "conker/build/game-extended-weighted-emitter-150E9178-match"
        cls.output.mkdir(parents=True, exist_ok=True)
        cls.candidate, cls.linked_words = match.compile_candidate(cls.root, cls.output)
        cls.rows = match.guard_rows(cls.root, cls.candidate, cls.linked_words)
        cls.isolated_guards = cls.output / "isolated-guards.csv"
        match.write_rows(cls.isolated_guards, cls.rows)

        cls.layout = cls.output / "isolated-layout.s"
        lines = ["glabel " + match.FUNCTION]
        for index in range(match.WORDS):
            lines.append("/* %06X %08X 00000000 */ nop" %
                         (match.ROM + index * 4, match.ENTRY + index * 4))
        cls.layout.write_text("\n".join(lines) + "\n")
        cls.guarded_asm = cls.output / "isolated-guarded.s"
        cls.guarded_asm.write_text(emit_padded_assembly(
            cls.candidate, cls.layout, word_patches_path=cls.isolated_guards,
            filename=match.FILENAME))
        cls.guarded_obj = cls.output / "isolated-guarded.o"
        subprocess.run(
            ["mips-linux-gnu-as", "-EB", "-mtune=vr4300", "-march=vr4300",
             "-mabi=32", "-o", str(cls.guarded_obj), str(cls.guarded_asm)],
            check=True, capture_output=True)

        cls.current_guards = cls.root / "conker/retail_word_patches.us.csv"
        current = cls.current_guards.read_bytes()
        with cls.current_guards.open(newline="") as stream:
            installed = [row for row in csv.DictReader(stream)
                         if row["function"] == match.FUNCTION]
        if installed:
            raise AssertionError("The weighted emitter must compile without guards")

        # Replay the production owner recipe, including the split child literal pool.
        game = cls.root / "conker"
        obj = "build/src/game/generated_113D60.c.o"
        cls.qualified_owner = cls.output / "generated_113D60.c.o"
        target = str(cls.qualified_owner.relative_to(game))
        plan = subprocess.check_output(["make", "-Bn", obj], cwd=game, text=True)
        commands = [cmd for line in plan.splitlines() if obj in line and not line.startswith("rm ")
                    for cmd in line.split(" && ") if cmd.strip() != ":"]
        if len(commands) != 6 or "child_emission.c" not in commands[1] or "weighted_event.c" not in commands[2]:
            raise ValueError("Unexpected emitter build recipe")
        for cmd in commands:
            args = shlex.split(cmd.replace(obj, target))
            subprocess.run(args, cwd=game, check=True, capture_output=True)

    @staticmethod
    def function_blob(path, name):
        text, functions, relocations = parse_object(path)
        function = functions[name]
        start, end = function["value"], function["value"] + function["size"]
        bindings = {offset - start: rows for offset, rows in relocations.items()
                    if start <= offset < end}
        return text[start:end], bindings

    @staticmethod
    def relocated(raw, bindings, symbols):
        result = bytearray(raw)
        for offset, rows in bindings.items():
            word = struct.unpack_from(">I", result, offset)[0]
            for kind, symbol in rows:
                value = symbols[symbol]
                if kind == "R_MIPS_HI16":
                    word = word & 0xFFFF0000 | ((value + 0x8000) >> 16 & 0xFFFF)
                elif kind == "R_MIPS_LO16":
                    word = word & 0xFFFF0000 | (value & 0xFFFF)
                elif kind == "R_MIPS_26":
                    word = word & 0xFC000000 | (value >> 2 & 0x03FFFFFF)
                else:
                    raise AssertionError((offset, kind, symbol))
            struct.pack_into(">I", result, offset, word)
        return tuple(struct.unpack(">%dI" % (len(result) // 4), result))

    def normalized_candidate(self):
        raw, bindings = payload(self.candidate, match.FUNCTION)
        result = bytearray(raw)
        normalized = {offset: list(rows) for offset, rows in bindings.items()}
        for row in self.rows:
            offset = int(row["offset"], 0)
            struct.pack_into(">I", result, offset, int(row["replacement"], 0))
            normalized[offset] = parse_relocation_spec(row["replacement_relocations"])
            if not normalized[offset]:
                normalized.pop(offset, None)
        return bytes(result), normalized

    def link_isolated(self, entry, symbols, label):
        script = self.output / (label + ".ld")
        elf = self.output / (label + ".elf")
        binary = self.output / (label + ".bin")
        script.write_text("SECTIONS { .text 0x%X : SUBALIGN(4) { *(.text) } }\n" % entry)
        subprocess.run(
            ["mips-linux-gnu-ld", "-m", "elf32btsmip", "-T", str(script),
             "-e", match.FUNCTION,
             *("--defsym=%s=0x%X" % item for item in symbols.items()),
             "-o", str(elf), str(self.guarded_obj)],
            check=True, capture_output=True)
        subprocess.run(
            ["mips-linux-gnu-objcopy", "-O", "binary", "-j", ".text",
             str(elf), str(binary)], check=True, capture_output=True)
        data = binary.read_bytes()
        self.assertGreaterEqual(len(data), match.WORDS * 4)
        self.assertFalse(any(data[match.WORDS * 4:]))
        return tuple(struct.unpack_from(">%dI" % match.WORDS, data))

    def test_01_all_14_checked_words_close_the_complete_retail_slot(self):
        self.assertEqual(len(self.rows), 14)
        self.assertEqual(tuple(int(row["offset"], 0) for row in self.rows), match.OFFSETS)
        self.assertTrue(all(row["filename"] == match.FILENAME and
                            row["function"] == match.FUNCTION and
                            row["omit"] == "false" and not row["insert_after"]
                            for row in self.rows))
        raw, bindings = self.normalized_candidate()
        guarded_raw, guarded_bindings = payload(self.guarded_obj, match.FUNCTION)
        self.assertEqual((guarded_raw, guarded_bindings), (raw, bindings))
        self.assertEqual(len(raw), match.WORDS * 4)
        self.assertEqual(0x10000 - (struct.unpack_from(">I", raw)[0] & 0xFFFF),
                         match.RETAIL_FRAME)

    def test_02_original_link_and_three_independent_rebases(self):
        raw, bindings = self.normalized_candidate()
        for index, entry in enumerate((match.ENTRY, 0x17007FFC, 0x2500FFFC)):
            if index == 0:
                symbols = dict(match.SYMBOLS)
            else:
                call_base = (entry + 0x10000) & 0xFFF00000
                data_base = 0x80400000 + index * 0x110000
                symbols = {}
                for ordinal, name in enumerate(match.SYMBOLS):
                    symbols[name] = (call_base + 0x1000 + ordinal * 0x104
                                     if name.startswith("func_") or name == "memcpy"
                                     else data_base + 0x7FF0 + ordinal * 0x10004)
            self.assertEqual(self.link_isolated(entry, symbols, "rebase-%d" % index),
                             self.relocated(raw, bindings, symbols))
        retail = struct.unpack_from(">%dI" % match.WORDS,
                                    (self.root / "conker/conker.us.bin").read_bytes(),
                                    match.ROM)
        self.assertEqual(self.link_isolated(match.ENTRY, match.SYMBOLS, "retail-link"), retail)

    def test_03_each_expected_word_and_relocation_guard_fails_closed(self):
        fields = tuple(self.rows[0])
        failures = 0
        for index, row in enumerate(self.rows):
            for field, value in (("expected", "0x%08X" % (int(row["expected"], 0) ^ 1)),
                                 ("expected_relocations", "R_MIPS_HI16:wrong_symbol")):
                changed = [dict(item) for item in self.rows]
                changed[index][field] = value
                stream = io.StringIO(newline="")
                writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
                writer.writeheader()
                writer.writerows(changed)
                path = self.output / ("stale-%02d-%s.csv" % (index, field))
                path.write_text(stream.getvalue())
                with self.assertRaisesRegex(ValueError, "stale word patch|stale relocations"):
                    emit_padded_assembly(self.candidate, self.layout,
                                         word_patches_path=path,
                                         filename=match.FILENAME)
                failures += 1
        self.assertEqual(failures, 2 * len(match.OFFSETS))

    def test_04_actual_owner_preserves_all_28_neighbors_and_relocations(self):
        production = self.root / "conker/build/src/game/generated_113D60.c.o"
        _, production_functions, _ = parse_object(production)
        _, qualified_functions, _ = parse_object(self.qualified_owner)
        self.assertEqual(set(qualified_functions), set(production_functions))
        neighbors = 0
        for name in production_functions:
            if name == match.FUNCTION:
                continue
            self.assertEqual(self.function_blob(self.qualified_owner, name),
                             self.function_blob(production, name), name)
            neighbors += 1
        self.assertEqual(neighbors, 28)
        self.assertEqual(self.function_blob(self.qualified_owner, match.FUNCTION),
                         self.function_blob(production, match.FUNCTION))

    def test_05_strict_full_image_prediction_changes_only_the_target_slot(self):
        current_path = self.root / "conker/build/conker.us.elf"
        current = current_path.read_bytes()
        expected = bytearray(current)
        offset = elf_slot_offset(current, match.ENTRY, match.WORDS * 4)
        retail = (self.root / "conker/conker.us.bin").read_bytes()[
            match.ROM:match.ROM + match.WORDS * 4]
        expected[offset:offset + len(retail)] = retail
        changed = [index for index, (before, after) in enumerate(zip(current, expected))
                   if before != after]
        self.assertEqual(changed, [])
        self.assertTrue(all(offset <= index < offset + len(retail) for index in changed))
        predicted = self.output / "expected-conker.us.elf"
        predicted.write_bytes(expected)
        data = audit_layout(predicted, self.root / "conker")
        self.assertEqual((data["exact"], data["bytes"], data["owner_count"],
                          data["different_bytes"]), (True, 189088, 720, 0))

    def test_06_direct_literal_object_matches_reference_and_live_slot(self):
        compact = Path(str(self.qualified_owner) + ".weighted_event.compact")
        raw, refs = self.function_blob(compact, match.FUNCTION)
        fitted, bindings = self.function_blob(self.qualified_owner, match.FUNCTION)
        self.assertEqual(raw, fitted)
        self.assertEqual(bindings, {
            off: [(kind, "D_800A13B8" if symbol == ".rodata" else symbol)
                  for kind, symbol in entries]
            for off, entries in refs.items()
        })
        # Compare the contiguous pool with the historical four distinct symbols.
        canonical = bytearray(fitted)
        for i, (hi, lo) in enumerate(((148, 192), (196, 200), (204, 208), (212, 220))):
            self.assertEqual(struct.unpack_from(">H", raw, lo + 2)[0], 4 * i)
            struct.pack_into(">H", canonical, lo + 2, 0)
            for offset, kind in ((hi, "R_MIPS_HI16"), (lo, "R_MIPS_LO16")):
                self.assertEqual(bindings[offset], [(kind, "D_800A13B8")])
                bindings[offset] = [(kind, f"D_{0x800A13B8 + 4 * i:08X}")]
        self.assertEqual((bytes(canonical), bindings), self.normalized_candidate())
        elf = (self.root / "conker/build/conker.us.elf").read_bytes()
        offset = elf_slot_offset(elf, match.ENTRY, match.WORDS * 4)
        retail = (self.root / "conker/conker.us.bin").read_bytes()[
            match.ROM:match.ROM + match.WORDS * 4]
        self.assertEqual(elf[offset:offset + len(retail)], retail)


if __name__ == "__main__":
    unittest.main()
