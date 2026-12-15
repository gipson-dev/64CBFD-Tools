"""Private US replay for the light packet builder and original caller slice."""

import os, json, unittest
from tools.experiments import game_light_packet_1515ec78_match as c


def result(name):
    row = json.loads((c.O / (name + ".json")).read_bytes())
    assert row["passed"]
    return row


@unittest.skipUnless(
    (c.B / "fingerprints.json").is_file() and os.name == "posix",
    "Requires the private N420 US baseline under WSL.",
)
class LightPacketTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        c.prepare_run()

    def test_original(self):
        from tools.tests import game_light_packet_1515ec78_match_qualify as q

        fn = c.FN
        data, refs = q.payload(q.RAW, fn)
        self.assertEqual((len(data), len(refs)), (764, 3))
        raw = q.bound_blob(data, refs, c.SYMBOLS)
        self.assertEqual(tuple(raw), c.TRUTH[fn])
        self.assertEqual((data, refs), q.payload(q.PAD, fn))

    def test_original_override(self):
        r = result("qual-v9")
        self.assertEqual((r["neighbors"], r["new_guards"], r["new_warnings"]), (34, 0, 0))
        self.assertEqual(r["all_unpatched_words"], 191)
        self.assertTrue(r["layout_identity_equal"])
        self.assertEqual(
            (c.O / "qual-v9-ref.o").read_bytes(), (c.O / "selected-v7/stage4.o").read_bytes()
        )

    def test_actual_schedules(self):
        words = c.TRUTH[c.FN]
        self.assertEqual([i for i, w in enumerate(words) if w >> 26 == 3], [134])
        self.assertEqual(words[0], 0x27BDFF80)
        self.assertEqual(words[134], 0x0D429E58)

    def test_bindings(self):
        r = result("links-v10/result")
        self.assertEqual((r["GNU_links"], r["target_slots"], r["controls"]), (30, 30, 3))

    def test_guest_and_interruptions(self):
        r = result("guest-v13")
        self.assertEqual(
            (r["executions"], r["interrupted_executions"], r["caller_executions"]),
            (3072, 3858, 1536),
        )
        self.assertEqual(r["missed"], [77])

    def test_native(self):
        r = result("sdk-v11/result")
        self.assertEqual((r["total"], r["controls"]), (1536, 39))
        self.assertTrue(r["direct_and_indirect"] and r["wrapped_differences"])

    def test_frozen_private_make(self):
        r = json.loads((c.ARTIFACTS / "Make-v21.json").read_bytes())
        self.assertTrue(r["passed"] and r["other1454_objects_byte_identical"])
        self.assertEqual(
            (r["IDO_invocations"], r["target_recipe_stages"], r["target_guards"]), (1, 5, 0)
        )
        self.assertEqual(r["padded_SHA256"], c.MANIFEST["padded_SHA256"])

    def test_image(self):
        self.assertTrue(c.verify_image()["current_complete_image_fresh"])
