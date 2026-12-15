"""Exercise the sampler as guest instructions, SDK C and an ordinary owner."""

import json
import unittest
from tools.experiments import game_area_sampler_151432bc_match as c


class AreaSamplerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        c.prepare_run()

    def receipt(self, name):
        result = json.loads((c.O / (name + ".json")).read_bytes())
        self.assertTrue(result["passed"])
        return result

    def test_unmodified_owner(self):
        old = self.receipt("before-v4/result")
        self.assertTrue(old["baseline_rebuild"])
        self.assertEqual([s["words"] for s in old["stages"]], [3, 3, 3])
        compact, actual = self.receipt("bounds-v11/result")["stages"]
        for s, total in ((compact, 92), (actual, 89)):
            self.assertEqual(s["unchanged_neighbors"], total - 1)
            self.assertTrue(s["pool_unchanged"])
            self.assertEqual((s["words"], s["frame"], s["refs"]), (252, 80, 14))

    def test_owner_and_padding(self):
        r = self.receipt("pad-v12/result")
        self.assertEqual((r["direct"], r["aligned_direct"], r["padded_words"]), (144, 239, 254))
        self.assertEqual(
            (r["derived_rows"], r["insertions"], r["unchanged_neighbors"]), (13, 2, 88)
        )
        p = self.receipt("proof-v13c/result")
        self.assertTrue(p["exact_whole_object"] and p["original_target_equal"])
        self.assertEqual(
            (p["stale_control_rejections"], p["unchanged_prior_owner_guards"]), (13, 396)
        )

    def test_rebased_links(self):
        r = self.receipt("rebase-v14c/result")
        self.assertEqual(
            (r["raw_and_reference_links"], r["layouts"], r["distinct_binding_controls"]),
            (25, 5, 14),
        )

    def test_original_callers(self):
        r = self.receipt("calls-v19b")
        self.assertEqual((r["executions"], r["stacked_bottom_controls"]), (576, 4))
        self.assertEqual(
            (r["full_wrapper"], r["argument_windows"], r["existing_exact_callers"]), (1, 3, 3)
        )

    def test_random_state_and_access_order(self):
        r = self.receipt("guest-v16c")
        self.assertTrue(r["original_padded_full_state"] and r["raw_access_order"])
        self.assertEqual(
            (r["cases"], r["guest_executions"], r["interruptions"]), (1612, 4836, 1120)
        )
        self.assertEqual(r["real_helper_words"], 70)
        self.assertEqual(r["unreached_indices"], {str(i): [77] for i in range(3)})

    def test_overlapping_outputs_and_provider_mutations(self):
        # Also run the older independent model with deliberately changing inputs.
        import itertools
        from tools.tests import test_game_area_sampler_recovery as old
        from tools.tests.game_area_sampler_151432bc_match_guest import streams, DATA, TAB, DEG, read

        table = [read(DATA, TAB + 4 * i) for i in range(65)]
        programs = streams()
        for mode, values, phase, alias, mutate, random in itertools.product(
            (0, 1, 2, 3, 252, 253, 254, 255),
            old.HALVES,
            (0, 8),
            range(4),
            (False, True),
            (0, 0x812345FF),
        ):
            m, args = old.fixture(table, read(DATA, DEG), mode, values, alias=alias)
            want, calls, writes = old.reference(m, args, random=random, mutate=mutate)
            for ws in programs:
                q = old.AreaOracle(ws, m, args, phase, random=random, mutate=mutate).run()
                self.assertEqual(old.external_memory(q.memory), old.external_memory(want))
                self.assertEqual(q.calls, calls)
                self.assertEqual(old.writes(q), writes)

    def test_native(self):
        r = self.receipt("native-v17/result")
        self.assertEqual(
            (r["direct"], r["actual_wrapper"], r["negative_controls"]), (3996, 3072, 24)
        )
        self.assertTrue(r["strict_aliasing"] and r["UBSan_trap"] and r["SDK32"])

    def test_linked_image(self):
        self.assertTrue(c.verify_image()["current_complete_image_fresh"])
