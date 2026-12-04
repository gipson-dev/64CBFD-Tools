"""Fresh schedule proof, complete owner, ABI/caller and zero-exclusion image."""
import unittest,shutil
from tools.experiments import game_framebuffer_softening_151d61b0_match as p
from tools.experiments import game_framebuffer_softening_151d61b0_relation as relation
from tools.experiments import game_framebuffer_softening_151d61b0_objects as objects
from tools.experiments import game_framebuffer_softening_151d61b0_make as make
from tools.experiments import game_framebuffer_softening_151d61b0_image as image
from tools.tests import game_framebuffer_softening_151d61b0_proof_controls as proof_controls
from tools.tests import game_framebuffer_softening_151d61b0_sdk as sdk
from tools.tests import game_framebuffer_softening_151d61b0_guest as guest
from tools.tests import game_framebuffer_softening_151d61b0_native as native
from tools.tests import game_framebuffer_softening_151d61b0_callers as callers
from tools.tests import game_framebuffer_softening_151d61b0_caller_controls as caller_controls
from tools.tests import game_framebuffer_softening_151d61b0_boundaries as boundaries
class FramebufferSofteningTests(unittest.TestCase):
 def test_01_schedule_owner_actual_Make_and_literal_image(self):
  text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(p.O/'original-target.s').read_text()
  text=text.replace('endlabel '+p.FN,'.size '+p.FN+',.-'+p.FN)
  obj=objects.assemble(text,'fresh-original-target');shutil.copyfile(obj,p.O/'original-target.o')
  relation.main();proof_controls.main();objects.main();make.main();image.main()
  r=p.json.loads((p.O/'objects-screen.json').read_bytes());self.assertFalse(r['raw_byte_exact']);self.assertEqual((r['raw_words'],r['retail_words'],r['frame'],r['guard_rows_added'],r['omissions']),(155,154,16,103,1))
  self.assertEqual(p.json.loads((p.O/'actual-Make-screen.json').read_bytes())['stages'],6)
  self.assertEqual(p.json.loads((p.O/'image-screen.json').read_bytes())['exclusions'],0)
 def test_02_one_word_ABI_native_full_caller_aliases_and_rebases(self):
  sdk.main();guest.main();native.main();callers.main();caller_controls.main();boundaries.main()
  self.assertEqual(p.json.loads((p.O/'guest-qualification.json').read_bytes())['executions'],6896)
  self.assertEqual(p.json.loads((p.O/'native-qualification.json').read_bytes())['native_executions'],3006)
  self.assertEqual(p.json.loads((p.O/'caller-qualification.json').read_bytes())['target_entries'],2048)
  self.assertEqual(p.json.loads((p.O/'boundaries.json').read_bytes())['guarded_word_preimages_rejected'],206)
if __name__=='__main__':unittest.main()
