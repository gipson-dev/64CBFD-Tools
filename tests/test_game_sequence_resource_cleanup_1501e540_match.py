"""Fresh direct owner, exact image, native32 and authentic cleanup caller window."""
import unittest,shutil
from tools.experiments import game_sequence_resource_cleanup_1501e540_match as p
from tools.experiments import game_sequence_resource_cleanup_1501e540_objects as objects
from tools.experiments import game_sequence_resource_cleanup_1501e540_make as make
from tools.experiments import game_sequence_resource_cleanup_1501e540_image as image
from tools.tests import game_sequence_resource_cleanup_1501e540_sdk as sdk
from tools.tests import game_sequence_resource_cleanup_1501e540_guest as guest
from tools.tests import game_sequence_resource_cleanup_1501e540_native as native
from tools.tests import game_sequence_resource_cleanup_1501e540_callers as callers
from tools.tests import game_sequence_resource_cleanup_1501e540_boundaries as boundaries
class SequenceResourceCleanupTests(unittest.TestCase):
 def test_01_complete_owner_actual_recipe_and_literal_image(self):
  text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(p.O/'original-target.s').read_text()
  text=text.replace('endlabel '+p.FN,'.size '+p.FN+',.-'+p.FN)
  obj=objects.assemble(text,'fresh-original-target');shutil.copyfile(obj,p.O/'original-target.o')
  objects.main();make.main();image.main()
  r=p.json.loads((p.O/'objects-screen.json').read_bytes());self.assertTrue(r['raw_byte_exact']);self.assertEqual((r['raw_words'],r['frame'],r['guard_rows_added']),(127,80,0))
  self.assertEqual(p.json.loads((p.O/'actual-Make-screen.json').read_bytes())['stages'],6)
  self.assertEqual(p.json.loads((p.O/'image-screen.json').read_bytes())['exclusions'],0)
 def test_02_source_execution_one_word_ABI_native_and_rebases(self):
  sdk.main();guest.main();native.main();callers.main();boundaries.main()
  self.assertEqual(p.json.loads((p.O/'guest-qualification.json').read_bytes())['executions'],2552)
  self.assertEqual(p.json.loads((p.O/'guest-qualification.json').read_bytes())['all127_words_visited'],True)
  self.assertEqual(p.json.loads((p.O/'native-qualification.json').read_bytes())['native_executions'],1806)
  self.assertEqual(p.json.loads((p.O/'caller-qualification.json').read_bytes())['target_executions'],1208)
  self.assertEqual(p.json.loads((p.O/'boundaries.json').read_bytes())['all127_word_corruptions_visible'],254)
if __name__=='__main__':unittest.main()
