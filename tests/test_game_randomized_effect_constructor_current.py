"""Replay the randomized effect constructor against the current Game source."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools.experiments.game_remaining_donor_candidates import compile_owner
from tools.tests import game_randomized_effect_constructor_151ae984_native as native
from tools.tests import game_randomized_effect_constructor_151ae984_oracle as guest
from tools.tests import game_randomized_effect_constructor_151ae984_window as window


class CurrentConstructorTests(unittest.TestCase):
    def test_constructor_and_caller(self):
        root = Path(__file__).resolve().parents[2]
        game = root / "conker"
        source = (game / "src/game/generated_1D92F0.c").read_text()
        # Keep the archived qualification inputs separate from this build.
        with tempfile.TemporaryDirectory(dir=game / "build") as directory:
            out = Path(directory)
            obj, _ = compile_owner(root, out, source, "independent-selected")
            with patch.object(guest, "out", out), patch.object(native, "out", out):
                profiles = native.main()["profiles"]
                self.assertEqual(set(profiles), {"-O0", "-O2", "-O3"})
                for result in profiles.values():
                    self.assertEqual(result["cases"], 216)
                    self.assertEqual(result["negative_controls"], 12)
                    self.assertTrue(result["UBSan"])
                for stage in ("raw", "fitted"):
                    with self.subTest(stage=stage):
                        if stage == "fitted":
                            obj.write_bytes((game / "build/src/game/generated_1D92F0.c.o").read_bytes())
                        result = guest.main()
                        self.assertEqual(result["cases"], 216)
                        self.assertEqual(result["retail_words_visited"], 76)
                        self.assertEqual(window.main()["cases"], 96)
