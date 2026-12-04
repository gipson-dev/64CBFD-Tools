"""Typed coefficient commands, shared-header closure and literal-image qualification."""
import unittest,shutil
from tools.experiments import game_view_coefficient_commands_1515d6d0_match as p
from tools.experiments import game_view_coefficient_commands_1515d6d0_registers as registers
from tools.experiments import game_view_coefficient_commands_1515d6d0_objects as objects
from tools.experiments import game_view_coefficient_commands_1515d6d0_make as make
from tools.experiments import game_view_coefficient_commands_1515d6d0_caller_make as caller_make
from tools.experiments import game_view_coefficient_commands_1515d6d0_dependencies as dependencies
from tools.experiments import game_view_coefficient_commands_1515d6d0_image as image
from tools.tests import game_view_coefficient_commands_1515d6d0_guest as guest
from tools.tests import game_view_coefficient_commands_1515d6d0_native as native
from tools.tests import game_view_coefficient_commands_1515d6d0_abi as abi
from tools.tests import game_view_coefficient_commands_1515d6d0_callers as callers
from tools.tests import game_view_coefficient_commands_1515d6d0_boundaries as boundaries
class ViewCoefficientCommandsTests(unittest.TestCase):
 def test_01_complete_owner_actual_recipes_all_header_consumers_and_image(self):
  text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(p.O/'original-target.s').read_text()
  text=text.replace('endlabel '+p.FN,'.size '+p.FN+',.-'+p.FN)
  shutil.copyfile(objects.assemble(text,'fresh-original-target'),p.O/'original-target.o')
  registers.main();objects.main();make.main();caller_make.main();dependencies.main();image.main()
  r=p.json.loads((p.O/'objects-screen.json').read_bytes());self.assertFalse(r['raw_byte_exact']);self.assertEqual((r['raw_words'],r['frame'],r['guard_rows_added'],r['neighbors']),(145,24,45,34))
  self.assertEqual(p.json.loads((p.O/'header-dependency-recheck.json').read_bytes())['header_consumers'],198)
  r=p.json.loads((p.O/'image-screen.json').read_bytes());self.assertEqual((r['changed_bytes'],r['exclusions'],r['metadata_permutations']),(440,0,0))
 def test_02_guest_native_ABI_original_windows_and_GNU_boundaries(self):
  guest.main();native.main();abi.main();callers.main();boundaries.main()
  self.assertEqual(p.json.loads((p.O/'guest-qualification.json').read_bytes())['executions'],4004)
  self.assertEqual(p.json.loads((p.O/'native-qualification.json').read_bytes())['native_executions'],2560)
  self.assertEqual(p.json.loads((p.O/'caller-qualification.json').read_bytes())['executions'],6960)
  self.assertEqual(p.json.loads((p.O/'boundaries.json').read_bytes())['all145_word_controls_rejected'],145)
if __name__=='__main__':unittest.main()
