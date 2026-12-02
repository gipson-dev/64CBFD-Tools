import unittest
from tools.experiments import game_actor_slot_link_clearer_15060d54_packet as p,game_actor_slot_link_clearer_15060d54_block as block,game_actor_slot_link_clearer_15060d54_abi as abi,game_actor_slot_link_clearer_15060d54_owner as owner,game_actor_slot_link_clearer_15060d54_actual as actual,game_actor_slot_link_clearer_15060d54_rebases as rebases,game_actor_slot_link_clearer_15060d54_image as image
from tools.tests import game_actor_slot_link_clearer_15060d54_guest as guest,game_actor_slot_link_clearer_15060d54_native as native,game_actor_slot_link_clearer_15060d54_connected as connected
class ActorSlotLinkClearerTests(unittest.TestCase):
 def test_01_ABI_semantics_native_and_original_caller(self):
  p.prepare();self.assertEqual(abi.main()['ABI'],'void (struct127 *)');self.assertEqual(block.main()['guard_rows'],31)
  self.assertEqual(guest.main()['executions'],2896);self.assertEqual(native.main()['executions'],2172);self.assertEqual(connected.main()['executions'],32)
 def test_02_owner_recipe_rebases_and_full_image(self):
  self.assertEqual(owner.main()['guard_rows'],31);self.assertEqual(actual.main()['comparison_exclusions'],0)
  self.assertEqual(rebases.main()['actual_GNU_links'],16);self.assertEqual(image.main()['whole_image_exclusions'],0)
if __name__=='__main__':unittest.main()
