"""Private US replay for the three callbacks and both color dispatchers."""

import os, json, unittest
from tools.experiments import game_color_callbacks_1515f338_match as c


def result(name):
    row = json.loads((c.O / (name + ".json")).read_bytes())
    assert row["passed"]
    return row


@unittest.skipUnless(
    (c.B / "fingerprints.json").is_file() and os.name == "posix",
    "Requires the private N418 US baseline under WSL.",
)
class ColorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        c.prepare_run()

    def test_three_originals(self):
        from tools.tests import game_color_callbacks_1515f338_match_qualify as q

        for fn, size, refs in zip(c.TARGETS, (163, 163, 200), (9, 9, 21)):
            data, bindings = q.payload(q.RAW, fn)
            self.assertEqual((len(data), len(bindings)), (size * 4, refs))
            self.assertEqual(tuple(q.bound_blob(data, bindings, c.SYMBOLS)), c.TRUTH[fn])
            self.assertEqual((data, bindings), q.payload(q.PAD, fn))

    def test_original_override(self):
        r = result("qual-v9")
        self.assertEqual((r["neighbors"], r["new_guards"], r["new_warnings"]), (32, 0, 0))
        self.assertTrue(r["layout_identity_equal"])
        self.assertEqual(
            (c.O / "qual-v9-ref.o").read_bytes(), (c.O / "selected-v7/stage4.o").read_bytes()
        )

    def test_actual_schedules(self):
        for fn, indices in zip(c.TARGETS, ([157], [157], [13, 44, 194])):
            self.assertEqual([i for i, w in enumerate(c.TRUTH[fn]) if w >> 26 == 3], indices)
            self.assertIn(0x3825, c.TRUTH[fn])

    def test_bindings(self):
        r = result("links-v10/result")
        self.assertEqual((r["GNU_links"], r["target_slots"], r["controls"]), (40, 90, 39))

    def test_guest_and_interruptions(self):
        r = result("guest-v13")
        self.assertEqual((r["executions"], r["interrupted"]), (4608, 1546))
        for key in ("0x1515f270", "0x1515f2e8", "0x1515d4d4", "0x15144b68"):
            self.assertFalse(r["misses"][key])
        for fn, expected in zip(c.TARGETS, ([53, 101, 150], [53, 101, 150], [92, 139, 185])):
            self.assertEqual(r["misses"]["0x" + fn[5:].lower()], expected)
            for i in expected:
                self.assertEqual(c.TRUTH[fn][i - 2], 0x10000005)

    def test_native(self):
        r = result("sdk-v11/result")
        self.assertEqual((r["total"], r["controls"], r["dispatch_probe"]), (19008, 36, 9))
        self.assertTrue(r["actual_setter"] and r["actual_phase_wrap"] and r["modeled_sine"])

    def test_frozen_private_make(self):
        r = json.loads((c.ARTIFACTS / "Make-v21.json").read_bytes())
        self.assertTrue(r["passed"] and r["other1454_objects_byte_identical"])
        self.assertEqual(
            (r["IDO_invocations"], r["target_recipe_stages"], r["target_guards"]), (1, 5, 0)
        )
        self.assertEqual(r["padded_SHA256"], c.MANIFEST["padded_SHA256"])

    def test_image(self):
        self.assertTrue(c.verify_image()["current_complete_image_fresh"])
