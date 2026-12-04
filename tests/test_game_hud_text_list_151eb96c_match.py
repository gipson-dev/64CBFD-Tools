"""Fresh actual owner, literal image, integer relation, SDK and execution gates."""
import unittest,shutil
from tools.experiments import game_hud_text_list_151eb96c_match as p
from tools.experiments import game_hud_text_list_151eb96c_objects as objects
from tools.experiments import game_hud_text_list_151eb96c_make as make
from tools.experiments import game_hud_text_list_151eb96c_image as image
from tools.tests import game_hud_text_list_151eb96c_relation as relation
from tools.tests import game_hud_text_list_151eb96c_sdk as sdk
from tools.tests import game_hud_text_list_151eb96c_guest as guest
from tools.tests import game_hud_text_list_151eb96c_native as native
from tools.tests import game_hud_text_list_151eb96c_callers as callers
from tools.tests import game_hud_text_list_151eb96c_boundaries as boundaries
class HUDTextListTests(unittest.TestCase):
 def test_01_actual_owner_both_padders_relation_and_zero_exclusion_image(self):
  text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(p.O/'original-target.s').read_text()
  text=text.replace('endlabel '+p.FN,'.size '+p.FN+',.-'+p.FN)
  obj=objects.assemble(text,'fresh-original-target');shutil.copyfile(obj,p.O/'original-target.o')
  objects.main();make.main();image.main();relation.main()
  r=p.json.loads((p.O/'objects-screen.json').read_bytes());self.assertFalse(r['raw_byte_exact']);self.assertEqual((r['raw_words'],r['frame'],r['guard_rows_added']),(121,72,34))
  self.assertEqual(p.json.loads((p.O/'image-screen.json').read_bytes())['exclusions'],0)
 def test_02_execution_native_ABI_caller_and_GNU_links(self):
  sdk.main();guest.main();native.main();callers.main();boundaries.main()
  self.assertEqual(p.json.loads((p.O/'guest-qualification.json').read_bytes())['executions'],13456)
  self.assertEqual(p.json.loads((p.O/'caller-qualification.json').read_bytes())['executions'],2048)
  self.assertEqual(p.json.loads((p.O/'native-qualification.json').read_bytes())['native_executions'],3786)
  self.assertEqual(p.json.loads((p.O/'boundaries.json').read_bytes())['GNU_links'],20)
if __name__=='__main__':unittest.main()
