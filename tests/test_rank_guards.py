"""Classification is a hint for source review, never matching credit."""
import csv
import io
import sys
from contextlib import redirect_stdout
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rank_guards import classify, family_pattern, report_families, report_stack, shifted_run


def row(offset, before, after, refs="-"):
    return dict(offset=hex(offset), expected=hex(before), replacement=hex(after),
                expected_relocations=refs, replacement_relocations=refs,
                omit="false", insert_after="")


class GuardRankingTests(unittest.TestCase):
    def test_stack_offsets(self):
        store = row(12, 0xE7A000B0, 0xE7A00088)
        load = row(24, 0xC7A800B0, 0xC7A80088)
        address = row(4, 0x27A4FFFC, 0x27A40004)
        groups = {
            ("a", "mixed"): [address, row(8, 1, 2)],
            ("b", "pair"): [load, row(0, 1, 1), store],
            ("c", "resize"): [store, dict(load, insert_after="0")],
            ("d", "excluded"): [row(0, 0x27BDFFF0, 0x27BDFFE0),
                                row(4, 0x8C820010, 0x8C820014),
                                row(8, 0x8FA20010, 0x8FA30014),
                                dict(store, expected_relocations=""),
                                row(16, 0x8FA20010, 0x8FA20014, "R_MIPS_LO16:data")],
        }
        out = io.StringIO()
        with redirect_stdout(out):
            report_stack(groups, {key: {"section": "game"} for key in groups})
        result = list(csv.DictReader(io.StringIO(out.getvalue())))
        self.assertEqual([(r["function"], r["other_edits"], r["op"], r["register"],
                           r["raw_sp"], r["delta"]) for r in result],
                         [("pair", "0", "swc1", "f0", "0xb0", "-40"),
                          ("pair", "0", "lwc1", "f8", "0xb0", "-40"),
                          ("mixed", "1", "addiu", "r4", "-0x4", "8")])

    def test_family_preserves_layout_and_bindings(self):
        a = row(4, 1, 2, "R_MIPS_HI16:base")
        b = row(12, 3, 3)
        _, pattern = family_pattern([a, b])
        self.assertEqual(family_pattern([dict(b, offset="24"), dict(a, offset="16")]),
                         (16, pattern))
        for change in [dict(offset="16"), dict(expected="4"), dict(replacement="4"),
                       dict(omit="true"), dict(insert_after="0"),
                       dict(replacement_relocations="R_MIPS_LO16:other"),
                       dict(expected_relocations="")]:
            self.assertNotEqual(pattern, family_pattern([a, dict(b, **change)])[1])
        inserted = dict(b, insert_after="7", insert_after_relocations="R_MIPS_26:call")
        other = dict(inserted, insert_after_relocations="R_MIPS_26:other")
        self.assertNotEqual(family_pattern([a, inserted]), family_pattern([a, other]))

    def test_family_report(self):
        groups = {("b", "second"): [row(8, 1, 2)], ("a", "first"): [row(4, 1, 2)],
                  ("c", "single"): [row(0, 1, 3)], ("d", "check"): [row(4, 1, 1)],
                  ("e", "also_check"): [row(8, 1, 1)]}
        out = io.StringIO()
        with redirect_stdout(out):
            report_families(groups, {key: {"section": "game"} for key in groups})
        self.assertEqual([(r["members"], r["function"], r["first_offset"])
                          for r in csv.DictReader(io.StringIO(out.getvalue()))],
                         [("2", "first", "0x4"), ("2", "second", "0x8")])

    def test_float_sources(self):
        for first, second in [(0x46006032, 0x460C0032), (0x46125180, 0x460A9180),
                              (0x46006002, 0x460C0002)]:
            self.assertEqual(classify([row(0, first, second)]), ("FP operand swap", 1, 1))
        for opcode in (1, 3, 0x3C):
            self.assertEqual(classify([row(0, 0x46006000 | opcode,
                                           0x460C0000 | opcode)])[0], "mixed")

    def test_spill_pairs(self):
        store = row(0xAC, 0xE7A20038, 0xE7A20024)
        reload = row(0xE8, 0xC7A20038, 0xC7A20024)
        self.assertEqual(classify([reload, store]), ("stack spill pair", 2, 16))
        for invalid in (0xC7A20028, 0xC7A30024, 0xC7820024):
            self.assertEqual(classify([store, row(0xE8, 0xC7A20038, invalid)])[0], "mixed")
        self.assertEqual(classify([store, row(0xE8, 0xC7820038, 0xC7820024)])[0], "mixed")
        self.assertEqual(classify([row(0, 0xAFA30084, 0xAFA30020),
                                   row(4, 0x8FA30084, 0x8FA30020)])[0], "stack spill pair")

    def test_base_and_signed_displacement(self):
        base = row(0x1C, 0x24420002, 0x24420000, "R_MIPS_LO16:D_800BE358")
        store = row(0x34, 0xA04EFFFF, 0xA04E0001)
        self.assertEqual(classify([base, store]), ("base displacement pair", 2, 7))
        for invalid in (row(0x34, 0xA04EFFFF, 0xA04E0002),
                        row(0x34, 0xA06EFFFF, 0xA06E0001)):
            self.assertEqual(classify([base, invalid])[0], "mixed")
        base["replacement_relocations"] = "R_MIPS_LO16:other"
        self.assertEqual(classify([base, store])[0], "mixed")

    def test_structural_changes_take_priority(self):
        change = row(0, 0x46006032, 0x460C0032)
        change["omit"] = "true"
        self.assertEqual(classify([change])[0], "length edits")

    def test_shift_preserves_relocations_and_direction(self):
        # A call moves with its target between two ordinary instructions.
        changes = [row(0, 1, 4), row(4, 0x0C000000, 1),
                   row(8, 3, 0x0C000000), row(12, 4, 3)]
        changes[1]["expected_relocations"] = "R_MIPS_26:cleanup"
        changes[2]["replacement_relocations"] = "R_MIPS_26:cleanup"
        self.assertEqual(shifted_run(reversed(changes)), (3, 3, 1, 0))
        for change in changes:
            for suffix in ("", "_relocations"):
                a, b = "expected" + suffix, "replacement" + suffix
                change[a], change[b] = change[b], change[a]
        self.assertEqual(shifted_run(changes), (3, 3, -1, 4))
        for refs in ("R_MIPS_26:other", "", "-"):
            changes[2]["expected_relocations"] = refs
            self.assertIsNone(shifted_run(changes))

    def test_shift_boundaries(self):
        changes = [row(4*i, i+1, i) for i in range(7)]
        self.assertEqual(shifted_run(changes), (6, 6, 1, 0))
        self.assertIsNone(shifted_run(changes[:3] + changes[4:]))
        self.assertIsNone(shifted_run(changes[:3] + [row(12, 3, 3)] + changes[4:]))
        for key, value in (("omit", "true"), ("insert_after", "0x00000000")):
            self.assertIsNone(shifted_run(changes + [dict(row(40, 1, 1), **{key: value})]))
