"""Regression checks for ordered literal references in pad_c_object."""
import unittest
from unittest.mock import patch

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pad_c_object as pad
import pad_generated_object as generated


class LiteralPatchTests(unittest.TestCase):
    def emit(self, fixed=("fn",), offset=4, **changes):
        refs = {8: [("R_MIPS_HI16", ".rodata")], 0: [("R_MIPS_LO16", ".rodata")]}
        literal = (bytes(12), {"fn": dict(value=0, size=12)}, refs)
        layout = [dict(name="fn", section="game", address=0, end=12)]
        edit = dict(expected=0, replacement=1, omit=False, insert_after=None,
                    expected_relocations=[], replacement_relocations=[], insert_after_relocations=[])
        edit.update(changes)
        with (patch.object(pad, "parse_object", return_value=(b"", {}, {})),
              patch.object(generated, "parse_object", return_value=literal),
              patch.object(pad, "load_layout", return_value=layout),
              patch.object(pad, "load_word_patches", return_value={("fn", offset): edit})):
            return pad.emit_padded_assembly("primary", "layout", "game",
                                            literal_objects=[("base", "literal")],
                                            fixed_literal_patches=fixed)

    def test_order(self):
        asm = self.emit()
        self.assertLess(asm.index("R_MIPS_HI16, base"), asm.index("R_MIPS_LO16, base"))
        self.assertIn(".word 0x00000001", asm)

    def test_invalid_edits(self):
        for options in [dict(fixed=()), dict(fixed=("other",)), dict(offset=8),
                        dict(expected=1), dict(omit=True), dict(insert_after=0),
                        dict(replacement_relocations=[("R_MIPS_26", "other")])]:
            with self.subTest(options=options), self.assertRaises(ValueError):
                self.emit(**options)
