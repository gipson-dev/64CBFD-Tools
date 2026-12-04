"""Fresh caller ABI, shared pools, actual Make, semantic and literal gates."""
import unittest,shutil
from tools.experiments import game_player_status_setter_15085710_match as p
from tools.experiments import game_player_status_setter_15085710_objects as objects
from tools.experiments import game_player_status_setter_15085710_abi as abi
from tools.experiments import game_player_status_setter_15085710_make as make
from tools.experiments import game_player_status_setter_15085710_image as image
from tools.tests import game_player_status_setter_15085710_guest as guest
from tools.tests import game_player_status_setter_15085710_native as native
from tools.tests import game_player_status_setter_15085710_callers as callers
from tools.tests import game_player_status_setter_15085710_boundaries as boundaries
class PlayerStatusSetterTests(unittest.TestCase):
 def test_01_whole_owner_pools_all_callers_actual_Make_and_literal_image(self):
  text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(p.O/'original-target.s').read_text()
  text=text.replace('endlabel '+p.FN,'.size '+p.FN+',.-'+p.FN)
  obj=objects.assemble(text,'fresh-original-target');shutil.copyfile(obj,p.O/'original-target.o')
  objects.main();abi.main();make.main();image.main()
  report=p.json.loads((p.O/'objects-screen.json').read_bytes());self.assertFalse(report['raw_byte_exact']);self.assertEqual((report['guard_rows_added'],report['insertions'],report['omissions']),(6,1,0))
  self.assertTrue(report['matched_getter_rebase_explicitly_audited']);self.assertEqual(p.json.loads((p.O/'actual-Make-screen.json').read_bytes())['stages'],82)
  self.assertEqual(p.json.loads((p.O/'image-screen.json').read_bytes())['exclusions'],0)
 def test_02_wrap_clamps_native32_all_call_boundaries_and_GNU_carries(self):
  guest.main();native.main();callers.main();boundaries.main()
  self.assertEqual(p.json.loads((p.O/'guest-qualification.json').read_bytes())['executions'],54644)
  self.assertEqual(p.json.loads((p.O/'native-qualification.json').read_bytes())['native_executions'],139296)
  self.assertEqual(p.json.loads((p.O/'caller-qualification.json').read_bytes())['executions'],28800)
  self.assertEqual(p.json.loads((p.O/'boundaries.json').read_bytes())['GNU_links'],45)
if __name__=='__main__':unittest.main()
