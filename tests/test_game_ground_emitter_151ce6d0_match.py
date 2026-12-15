"""Private US replay for the ground emitter, including its selector-33 caller."""

import json, os, unittest
from pathlib import Path
from tools.experiments import game_ground_emitter_151ce6d0_match as c


def result(name):
    r = json.loads((c.O / (name + ".json")).read_bytes())
    assert r["passed"]
    return r


@unittest.skipUnless(
    (c.B / "fingerprints.json").is_file() and os.name == "posix",
    "Requires the private N417 US baseline under WSL.",
)
class GroundEmitterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        c.prepare_run()

    def test_original_instruction_stream(self):
        from tools.tests import game_ground_emitter_151ce6d0_match_qualify as q

        raw, refs = q.payload(q.RAW, c.FN)
        self.assertEqual(len(raw), 848)
        self.assertEqual(len(refs), 27)
        self.assertEqual(
            tuple(q.bound_blob(raw, refs, {**q.SYMBOLS, ".rodata": 0x800AAF40})), q.truth
        )
        self.assertEqual(q.truth[0], 0x27BDFEF8)
        self.assertEqual(
            [j for j, x in enumerate(q.truth) if x >> 26 == 3],
            [18, 121, 126, 134, 142, 151, 155, 160, 184],
        )

    def test_padders_and_neighbors(self):
        r = result("qualification-v12")
        self.assertEqual(r["unchanged_neighbors"], 51)
        self.assertEqual(r["new_warnings"], 0)
        self.assertEqual(
            (c.O / "selected-v12-padded.o").read_bytes(), (c.O / "reference-v12.o").read_bytes()
        )
        self.assertTrue(r["layout_and_generated_identities"])

    def test_literal_bindings(self):
        from tools.tests import game_ground_emitter_151ce6d0_match_qualify as q

        a, b = q.derive(q.RAW)
        self.assertEqual(q.payload(q.O / "original-v11.o", q.FN), a)
        self.assertEqual(q.BEFORE_GUARDS.read_bytes() + b, q.GUARDS.read_bytes())
        self.assertEqual(len(b.splitlines()), 6)
        rows = json.loads((c.O / "stale-receipts-v12.json").read_bytes())
        self.assertEqual(len({r["probe_SHA256"] for r in rows if r["rejected"]}), 12)

    def test_relocated_call_sites_and_data(self):
        r = result("links-v13/result")
        self.assertEqual(
            (r["raw_and_reference_links"], r["layouts"], r["independent_binding_controls"]),
            (25, 5, 27),
        )
        self.assertEqual(len(r["distinct_symbols"]), 14)

    def test_guest_sampler_and_dispatcher(self):
        r = result("guest-v17")
        self.assertEqual((r["direct"], r["dispatched"], r["paths"]), (1512, 1512, 8))
        self.assertEqual(
            r["missed"],
            {
                "emitter": [176],
                "dispatcher": [],
                "sampler": [77],
                "cos": [],
                "rng": [],
                "float": [],
            },
        )
        self.assertEqual(
            (r["queries_per_stream"], r["packets_per_stream"], r["interrupted"]), (1234, 596, 2240)
        )

    def test_sdk32(self):
        r = result("sdk-v14/result")
        self.assertEqual(
            (r["direct"], r["actual_dispatcher"], r["negative_controls"]), (8064, 8064, 30)
        )
        for profile in ["-O0", "-O2", "-O3"]:
            rows = [(name, exitcode) for name, opt, exitcode in r["profiles"] if opt == profile]
            self.assertEqual(len(rows), 11)
            self.assertEqual([name for name, exitcode in rows if exitcode == 0], ["ok"])
            self.assertEqual(sum(exitcode == 42 for _, exitcode in rows), 10)

    def test_complete_image(self):
        self.assertTrue(c.verify_image()["current_complete_image_fresh"])

    def test_private_build_receipts(self):
        image = json.loads((c.ARTIFACTS / "images-v22.json").read_bytes())
        self.assertEqual(image["ELF_SHA256"], c.MANIFEST["predicted_ELF_SHA256"])
        self.assertEqual(
            (
                image["changed_code_bytes"],
                image["changed_metadata_bytes"],
                image["whole_image_exclusions"],
            ),
            (661, 22, 0),
        )
        self.assertEqual(image["other_named_functions_fixed"], 5947)
        self.assertTrue(image["protected_data"]["exact"])
        self.assertTrue(image["other1454_objects_byte_identical"])
        self.assertEqual(result("cold-replay")["fresh_IDO_invocations"], 2)
