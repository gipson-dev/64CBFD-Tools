"""Fresh closed-entry proof, both owner profiles, parser/callers and strict image."""
import unittest,shutil
from tools.experiments import game_sequence_event_search_15023bb0_match as p
from tools.experiments import game_sequence_event_search_15023bb0_objects as objects
from tools.experiments import game_sequence_event_search_15023bb0_make as make
from tools.experiments import game_sequence_event_search_15023bb0_image as image
from tools.tests import game_sequence_event_search_15023bb0_entry as entry
from tools.tests import game_sequence_event_search_15023bb0_sdk as sdk
from tools.tests import game_sequence_event_search_15023bb0_guest as guest
from tools.tests import game_sequence_event_search_15023bb0_native as native
from tools.tests import game_sequence_event_search_15023bb0_callers as callers
from tools.tests import game_sequence_event_search_15023bb0_caller_controls as caller_controls
from tools.tests import game_sequence_event_search_15023bb0_boundaries as boundaries
class SequenceEventSearchTests(unittest.TestCase):
 def test_01_closed_entry_owner_actual_profiles_and_literal_image(self):
  text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(p.O/'original-target.s').read_text()
  text=text.replace('endlabel '+p.FN,'.size '+p.FN+',.-'+p.FN)
  obj=objects.assemble(text,'fresh-original-target');shutil.copyfile(obj,p.O/'original-target.o')
  entry.main();objects.main();make.main();image.main()
  r=p.json.loads((p.O/'objects-screen.json').read_bytes());self.assertFalse(r['raw_byte_exact']);self.assertEqual((r['raw_words'],r['retail_words'],r['frame'],r['guard_rows_added'],r['omissions']),(141,140,16,18,1))
  self.assertEqual(p.json.loads((p.O/'actual-Make-screen.json').read_bytes())['stages'],8)
  self.assertEqual(p.json.loads((p.O/'image-screen.json').read_bytes())['exclusions'],0)
 def test_02_parser_eleven_word_ABI_native_callers_and_rebases(self):
  sdk.main();guest.main();native.main();callers.main();caller_controls.main();boundaries.main()
  self.assertEqual(p.json.loads((p.O/'guest-qualification.json').read_bytes())['executions'],11640)
  self.assertEqual(p.json.loads((p.O/'native-qualification.json').read_bytes())['native_executions'],8379)
  self.assertEqual(p.json.loads((p.O/'caller-qualification.json').read_bytes())['target_entries'],3584)
  self.assertEqual(p.json.loads((p.O/'boundaries.json').read_bytes())['guarded_word_preimages_rejected'],36)
if __name__=='__main__':unittest.main()
