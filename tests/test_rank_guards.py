"""Classification is a hint for source review, never matching credit."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rank_guards import classify, shifted_run


def row(offset, before, after, refs="-"):
    return dict(offset=hex(offset), expected=hex(before), replacement=hex(after),
                expected_relocations=refs, replacement_relocations=refs,
                omit="false", insert_after="")


class GuardRankingTests(unittest.TestCase):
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
