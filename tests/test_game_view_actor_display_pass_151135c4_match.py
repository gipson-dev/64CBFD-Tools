"""Fresh guarded owner/SDK/whole-caller and zero-exclusion image qualification."""
import unittest,shutil
from tools.experiments import game_view_actor_display_pass_151135c4_match as p
from tools.experiments import game_view_actor_display_pass_151135c4_objects as objects
from tools.experiments import game_view_actor_display_pass_151135c4_make as make
from tools.experiments import game_view_actor_display_pass_151135c4_image as image
from tools.tests import game_view_actor_display_pass_151135c4_guest as guest
from tools.tests import game_view_actor_display_pass_151135c4_native as native
from tools.tests import game_view_actor_display_pass_151135c4_abi as abi
from tools.tests import game_view_actor_display_pass_151135c4_callers as callers
from tools.tests import game_view_actor_display_pass_151135c4_boundaries as boundaries
class ViewActorDisplayPassTests(unittest.TestCase):
 def test_01_guarded_whole_owner_actual_Make_and_literal_image(self):
  text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(p.O/'original-target.s').read_text()
  text=text.replace('endlabel '+p.FN,'.size '+p.FN+',.-'+p.FN)
  obj=objects.assemble(text,'fresh-original-target');shutil.copyfile(obj,p.O/'original-target.o')
  objects.main();make.main();image.main()
  report=p.json.loads((p.O/'objects-screen.json').read_bytes());self.assertFalse(report['raw_byte_exact']);self.assertEqual((report['raw_words'],report['frame'],report['guard_rows_added'],report['insertions'],report['omissions']),(132,80,9,0,0))
  self.assertEqual(report['neighbors'],33);self.assertEqual(p.json.loads((p.O/'actual-Make-screen.json').read_bytes())['stages'],16)
  self.assertEqual(p.json.loads((p.O/'image-screen.json').read_bytes())['exclusions'],0)
 def test_02_command_words_native32_full_original_caller_and_GNU_carries(self):
  guest.main();native.main();abi.main();callers.main();boundaries.main()
  self.assertEqual(p.json.loads((p.O/'guest-qualification.json').read_bytes())['executions'],7256)
  self.assertEqual(p.json.loads((p.O/'native-qualification.json').read_bytes())['native_executions'],3888)
  self.assertEqual(p.json.loads((p.O/'caller-qualification.json').read_bytes())['target_entries'],7776)
  self.assertEqual(p.json.loads((p.O/'boundaries.json').read_bytes())['all132_word_controls_rejected'],132)
if __name__=='__main__':unittest.main()
