"""Replay the randomized effect constructor against the current Game source."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools.experiments.game_remaining_donor_candidates import compile_owner
from tools.pad_generated_object import parse_object
from tools.tests.game_owner_pool import normalized_pools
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
            pool, entries = normalized_pools(obj)[".rodata"]
            self.assertEqual((pool, entries), (bytes.fromhex("3DD2F1AB") + bytes(12), ()))
            with (game / "conker.us.bin").open("rb") as rom:
                rom.seek(0x24E84C)
                self.assertEqual(pool[:4], rom.read(4))
            text, functions, refs = parse_object(obj)
            fn = functions["func_151AE984"]
            start = fn["value"]
            self.assertEqual(fn["size"], 304)
            # Bind the primary pool exactly as Make does, preserving instruction addends.
            local = {at: pairs for at, pairs in refs.items()
                     if any(name == ".rodata" for _, name in pairs)}
            self.assertEqual(local, {start+4: [("R_MIPS_HI16", ".rodata")],
                                     start+16: [("R_MIPS_LO16", ".rodata")]})
            for at, [(kind, _)] in local.items():
                self.assertEqual(text[at+2:at+4], bytes(2))
                refs[at] = [(kind, "D_800A9D8C")]
            fitted = game / "build/src/game/generated_1D92F0.c.o"
            final, symbols, bindings = parse_object(fitted)
            base = symbols["func_151AE984"]["value"]
            self.assertEqual(text[start:start+304], final[base:base+304])
            self.assertEqual({at-start: v for at, v in refs.items() if start <= at < start+304},
                             {at-base: v for at, v in bindings.items() if base <= at < base+304})

            def read_program(path):
                self.assertEqual(path, obj)
                return (text, functions, refs) if stage == "raw" else parse_object(fitted)

            with (patch.object(guest, "out", out), patch.object(native, "out", out),
                  patch.object(guest, "parse_object", read_program),
                  patch.object(window, "parse_object", read_program)):
                profiles = native.main()["profiles"]
                self.assertEqual(set(profiles), {"-O0", "-O2", "-O3"})
                for result in profiles.values():
                    self.assertEqual(result["cases"], 216)
                    self.assertEqual(result["negative_controls"], 12)
                    self.assertTrue(result["UBSan"])
                for stage in ("raw", "fitted"):
                    with self.subTest(stage=stage):
                        result = guest.main()
                        self.assertEqual(result["cases"], 216)
                        self.assertEqual(result["retail_words_visited"], 76)
                        self.assertEqual(window.main()["cases"], 96)
