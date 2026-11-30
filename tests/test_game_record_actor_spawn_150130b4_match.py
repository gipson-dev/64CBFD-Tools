import json,unittest
from tools.experiments import game_record_actor_spawn_150130b4_packet as p,game_record_actor_spawn_150130b4_owner as owner,game_record_actor_spawn_150130b4_image as image,game_record_actor_spawn_150130b4_rebases as rebases,game_record_actor_spawn_150130b4_normalize as normalize
from tools.tests import game_record_actor_spawn_150130b4_guest as guest,game_record_actor_spawn_150130b4_symbolic as symbolic,game_record_actor_spawn_150130b4_connected as connected,game_record_actor_spawn_150130b4_native as native
class RecordActorSpawnTests(unittest.TestCase):
 def test_01_derived_normalization_both_padders_Make_and_strict_image(self):
  p.prepare();normalize.main();self.assertEqual((p.OUT/'replay-derived-proposed-word-patches.csv').read_bytes(),(p.OUT/'proposed-word-patches.csv').read_bytes());owner.main();self.assertEqual(image.main()['whole_image_exclusions'],0)
 def test_02_symbolic_contract_guest_original_helpers_and_access_prefixes(self):
  self.assertEqual(symbolic.proof('canonical')['symbolic_paths'],320);symbolic.controls();guest.main();connected.main();self.assertEqual(json.loads((p.OUT/'replay-connected.json').read_bytes())['access_cut_pairs'],1375)
 def test_03_exact_SDK32_source_dispatcher_and_effective_controls(self):
  native.main();self.assertEqual(json.loads((p.OUT/'replay-native.json').read_bytes())['executions'],8022)
 def test_04_GNU_entry_and_signed_LO_seams(self):
  rebases.main();self.assertEqual(json.loads((p.OUT/'replay-rebases.json').read_bytes())['actual_GNU_links'],16)
if __name__=='__main__':unittest.main()
