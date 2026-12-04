"""Fresh direct owner/SDK/whole-callers and zero-exclusion image qualification."""
import unittest,shutil
from tools.experiments import game_framebuffer_capture_pass_151d6778_match as p
from tools.experiments import game_framebuffer_capture_pass_151d6778_objects as objects
from tools.experiments import game_framebuffer_capture_pass_151d6778_make as make
from tools.experiments import game_framebuffer_capture_pass_151d6778_image as image
from tools.tests import game_framebuffer_capture_pass_151d6778_guest as guest
from tools.tests import game_framebuffer_capture_pass_151d6778_native as native
from tools.tests import game_framebuffer_capture_pass_151d6778_abi as abi
from tools.tests import game_framebuffer_capture_pass_151d6778_callers as callers
from tools.tests import game_framebuffer_capture_pass_151d6778_boundaries as boundaries
class FramebufferCapturePassTests(unittest.TestCase):
 def test_01_direct_whole_owner_actual_Make_and_literal_image(self):
  text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(p.O/'original-target.s').read_text()
  text=text.replace('endlabel '+p.FN,'.size '+p.FN+',.-'+p.FN)
  obj=objects.assemble(text,'fresh-original-target');shutil.copyfile(obj,p.O/'original-target.o')
  objects.main();make.main();image.main()
  report=p.json.loads((p.O/'objects-screen.json').read_bytes());self.assertTrue(report['raw_byte_exact']);self.assertEqual((report['raw_words'],report['frame'],report['guard_rows_added'],report['insertions'],report['omissions']),(125,32,0,0,0))
  self.assertEqual(report['neighbors'],4);self.assertEqual(p.json.loads((p.O/'actual-Make-screen.json').read_bytes())['stages'],12)
  self.assertEqual(p.json.loads((p.O/'image-screen.json').read_bytes())['exclusions'],0)
 def test_02_command_words_native32_full_original_caller_and_GNU_carries(self):
  guest.main();native.main();abi.main();callers.main();boundaries.main()
  self.assertEqual(p.json.loads((p.O/'guest-qualification.json').read_bytes())['executions'],7832)
  self.assertEqual(p.json.loads((p.O/'native-qualification.json').read_bytes())['native_executions'],13280)
  self.assertEqual(p.json.loads((p.O/'caller-qualification.json').read_bytes())['target_entries'],1792)
  self.assertEqual(p.json.loads((p.O/'boundaries.json').read_bytes())['all125_word_controls_rejected'],125)
if __name__=='__main__':unittest.main()
