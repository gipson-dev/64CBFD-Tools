"""Fresh direct owner, exact image, bounded CFG, native and authentic caller window."""
import unittest,shutil
from tools.experiments import game_byte_choice_filter_1507ec38_match as p
from tools.experiments import game_byte_choice_filter_1507ec38_objects as objects
from tools.experiments import game_byte_choice_filter_1507ec38_make as make
from tools.experiments import game_byte_choice_filter_1507ec38_image as image
from tools.tests import game_byte_choice_filter_1507ec38_cfg as cfg
from tools.tests import game_byte_choice_filter_1507ec38_sdk as sdk
from tools.tests import game_byte_choice_filter_1507ec38_guest as guest
from tools.tests import game_byte_choice_filter_1507ec38_native as native
from tools.tests import game_byte_choice_filter_1507ec38_callers as callers
from tools.tests import game_byte_choice_filter_1507ec38_boundaries as boundaries
class ByteChoiceFilterTests(unittest.TestCase):
 def test_01_complete_owner_actual_recipe_and_literal_image(self):
  text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(p.O/'original-target.s').read_text()
  text=text.replace('endlabel '+p.FN,'.size '+p.FN+',.-'+p.FN)
  obj=objects.assemble(text,'fresh-original-target');shutil.copyfile(obj,p.O/'original-target.o')
  objects.main();make.main();image.main();cfg.main()
  r=p.json.loads((p.O/'objects-screen.json').read_bytes());self.assertTrue(r['raw_byte_exact']);self.assertEqual((r['raw_words'],r['frame'],r['guard_rows_added']),(136,72,0))
  self.assertEqual(p.json.loads((p.O/'actual-Make-screen.json').read_bytes())['stages'],6)
  self.assertEqual(p.json.loads((p.O/'image-screen.json').read_bytes())['exclusions'],0)
 def test_02_source_execution_five_word_ABI_native_and_rebases(self):
  sdk.main();guest.main();native.main();callers.main();boundaries.main()
  self.assertEqual(p.json.loads((p.O/'guest-qualification.json').read_bytes())['executions'],4684)
  self.assertEqual(p.json.loads((p.O/'guest-qualification.json').read_bytes())['ordinary_target_words_visited'],107)
  self.assertEqual(p.json.loads((p.O/'native-qualification.json').read_bytes())['native_executions'],3420)
  self.assertEqual(p.json.loads((p.O/'caller-qualification.json').read_bytes())['executions'],1840)
  self.assertEqual(p.json.loads((p.O/'boundaries.json').read_bytes())['all136_word_corruptions_visible'],272)
if __name__=='__main__':unittest.main()
