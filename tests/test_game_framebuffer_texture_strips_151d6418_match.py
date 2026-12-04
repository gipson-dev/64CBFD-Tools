"""Fresh direct owner/SDK/whole-caller and zero-exclusion image qualification."""
import unittest,shutil
from tools.experiments import game_framebuffer_texture_strips_151d6418_match as p
from tools.experiments import game_framebuffer_texture_strips_151d6418_objects as objects
from tools.experiments import game_framebuffer_texture_strips_151d6418_make as make
from tools.experiments import game_framebuffer_texture_strips_151d6418_image as image
from tools.tests import game_framebuffer_texture_strips_151d6418_guest as guest
from tools.tests import game_framebuffer_texture_strips_151d6418_native as native
from tools.tests import game_framebuffer_texture_strips_151d6418_callers as callers
from tools.tests import game_framebuffer_texture_strips_151d6418_boundaries as boundaries
class FramebufferTextureStripTests(unittest.TestCase):
 def test_01_direct_whole_owner_actual_Make_and_literal_image(self):
  text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(p.O/'original-target.s').read_text()
  text=text.replace('endlabel '+p.FN,'.size '+p.FN+',.-'+p.FN)
  obj=objects.assemble(text,'fresh-original-target');shutil.copyfile(obj,p.O/'original-target.o')
  objects.main();make.main();image.main()
  report=p.json.loads((p.O/'objects-screen.json').read_bytes());self.assertTrue(report['raw_byte_exact']);self.assertEqual((report['raw_words'],report['frame'],report['guard_rows_added'],report['insertions'],report['omissions']),(182,64,0,0,0))
  self.assertEqual(report['neighbors'],4);self.assertEqual(p.json.loads((p.O/'actual-Make-screen.json').read_bytes())['stages'],6)
  self.assertEqual(p.json.loads((p.O/'image-screen.json').read_bytes())['exclusions'],0)
 def test_02_command_words_native32_full_original_caller_and_GNU_carries(self):
  guest.main();native.main();callers.main();boundaries.main()
  self.assertEqual(p.json.loads((p.O/'guest-qualification.json').read_bytes())['executions'],24416)
  self.assertEqual(p.json.loads((p.O/'native-qualification.json').read_bytes())['native_executions'],76896)
  self.assertEqual(p.json.loads((p.O/'caller-qualification.json').read_bytes())['target_entries'],672)
  self.assertEqual(p.json.loads((p.O/'boundaries.json').read_bytes())['all182_word_controls_rejected'],182)
if __name__=='__main__':unittest.main()
