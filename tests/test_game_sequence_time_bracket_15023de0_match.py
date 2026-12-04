"""Fresh symbolic/CFG proof, both profiles, full caller path and strict image."""
import unittest,shutil
from tools.experiments import game_sequence_time_bracket_15023de0_match as p
from tools.experiments import game_sequence_time_bracket_15023de0_relation as relation
from tools.experiments import game_sequence_time_bracket_15023de0_objects as objects
from tools.experiments import game_sequence_time_bracket_15023de0_make as make
from tools.experiments import game_sequence_time_bracket_15023de0_image as image
from tools.tests import game_sequence_time_bracket_15023de0_proof_controls as proof_controls
from tools.tests import game_sequence_time_bracket_15023de0_sdk as sdk
from tools.tests import game_sequence_time_bracket_15023de0_guest as guest
from tools.tests import game_sequence_time_bracket_15023de0_native as native
from tools.tests import game_sequence_time_bracket_15023de0_callers as callers
from tools.tests import game_sequence_time_bracket_15023de0_caller_controls as caller_controls
from tools.tests import game_sequence_time_bracket_15023de0_boundaries as boundaries
class SequenceTimeBracketTests(unittest.TestCase):
 def test_01_proof_owner_actual_profiles_and_literal_image(self):
  text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(p.O/'original-target.s').read_text()
  text=text.replace('endlabel '+p.FN,'.size '+p.FN+',.-'+p.FN)
  obj=objects.assemble(text,'fresh-original-target');shutil.copyfile(obj,p.O/'original-target.o')
  relation.main();proof_controls.main();objects.main();make.main();image.main()
  r=p.json.loads((p.O/'objects-screen.json').read_bytes());self.assertFalse(r['raw_byte_exact']);self.assertEqual((r['raw_words'],r['retail_words'],r['frame'],r['guard_rows_added'],r['omissions']),(213,212,32,73,1))
  self.assertEqual(p.json.loads((p.O/'actual-Make-screen.json').read_bytes())['stages'],8)
  self.assertEqual(p.json.loads((p.O/'image-screen.json').read_bytes())['exclusions'],0)
 def test_02_twelve_word_ABI_native_full_caller_aliases_and_rebases(self):
  sdk.main();guest.main();native.main();callers.main();caller_controls.main();boundaries.main()
  self.assertEqual(p.json.loads((p.O/'guest-qualification.json').read_bytes())['executions'],18696)
  self.assertEqual(p.json.loads((p.O/'native-qualification.json').read_bytes())['native_executions'],11784)
  self.assertEqual(p.json.loads((p.O/'caller-qualification.json').read_bytes())['target_entries'],3072)
  self.assertEqual(p.json.loads((p.O/'boundaries.json').read_bytes())['guarded_word_preimages_rejected'],146)
if __name__=='__main__':unittest.main()
