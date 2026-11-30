import json,unittest
from tools.experiments import game_actor_quad_vertices_150ae36c_packet as p,game_actor_quad_vertices_150ae36c_owner as owner,game_actor_quad_vertices_150ae36c_link as link,game_actor_quad_vertices_150ae36c_image as image,game_actor_quad_vertices_150ae36c_rebases as rebases
from tools.tests import game_actor_quad_vertices_150ae36c_guest as guest,game_actor_quad_vertices_150ae36c_caller as caller,game_actor_quad_vertices_150ae36c_connected as connected,game_actor_quad_vertices_150ae36c_native as native
class ActorQuadTests(unittest.TestCase):
 def test_01_complete_owner_actual_Make_and_strict_ELF(self):
  owner.main();link.main();self.assertEqual(image.main()['whole_image_exclusions'],0)
 def test_02_ordered_guest_original_caller_and_transform(self):
  guest.main();caller.main();connected.main();self.assertEqual(json.loads((p.OUT/'replay-guest.json').read_bytes())['cases'],1736)
 def test_03_exact_SDK32_and_effective_controls(self):
  native.main();self.assertEqual(json.loads((p.OUT/'replay-native.json').read_bytes())['executions'],2004)
 def test_04_GNU_signed_LO_and_entry_rebases(self):
  rebases.main();self.assertEqual(json.loads((p.OUT/'replay-rebases.json').read_bytes())['actual_GNU_links'],16)
if __name__=='__main__':unittest.main()
