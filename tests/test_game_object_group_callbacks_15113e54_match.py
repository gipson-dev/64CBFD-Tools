"""Fresh counted-stream owner, dependent caller, literal image and execution checks."""
import unittest,shutil
from tools.experiments import game_object_group_callbacks_15113e54_match as p
from tools.experiments import game_object_group_callbacks_15113e54_objects as objects
from tools.experiments import game_object_group_callbacks_15113e54_make as make
from tools.experiments import game_object_group_callbacks_15113e54_caller_make as caller_make
from tools.experiments import game_object_group_callbacks_15113e54_image as image
from tools.experiments import game_object_group_callbacks_15113e54_combined_image as combined
from tools.tests import game_object_group_callbacks_15113e54_relation as relation
from tools.tests import game_object_group_callbacks_15113e54_sdk as sdk
from tools.tests import game_object_group_callbacks_15113e54_guest as guest
from tools.tests import game_object_group_callbacks_15113e54_native as native
from tools.tests import game_object_group_callbacks_15113e54_callers as callers
from tools.tests import game_object_group_callbacks_15113e54_provider_inputs as provider
from tools.tests import game_object_group_callbacks_15113e54_registry as registry
from tools.tests import game_object_group_callbacks_15113e54_boundaries as boundaries
class ObjectGroupCallbackTests(unittest.TestCase):
 def test_01_two_complete_owners_and_literal_zero_exclusion_image(self):
  text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(p.O/'original-target.s').read_text()
  text=text.replace('endlabel '+p.FN,'.size '+p.FN+',.-'+p.FN)
  obj=objects.assemble(text,'fresh-original-target');shutil.copyfile(obj,p.O/'original-target.o')
  objects.main();make.main();caller_make.main();image.main();combined.main();relation.main()
  r=p.json.loads((p.O/'objects-screen.json').read_bytes());self.assertFalse(r['raw_byte_exact']);self.assertEqual((r['raw_words'],r['frame'],r['guard_rows_added']),(127,64,17))
  self.assertEqual(p.json.loads((p.O/'image-screen.json').read_bytes())['exclusions'],0)
  self.assertFalse(p.json.loads((p.O/'actual-caller-Make-screen.json').read_bytes())['dependent_object_excluded'])
 def test_02_registered_provider_counted_stream_native_caller_and_rebases(self):
  provider.main();registry.main();sdk.main();guest.main();native.main();callers.main();boundaries.main()
  self.assertEqual(p.json.loads((p.O/'guest-qualification.json').read_bytes())['executions'],4960)
  self.assertEqual(p.json.loads((p.O/'guest-qualification.json').read_bytes())['target_words_visited'],127)
  self.assertEqual(p.json.loads((p.O/'native-qualification.json').read_bytes())['native_executions'],3714)
  self.assertEqual(p.json.loads((p.O/'native-qualification.json').read_bytes())['missing_field_attribute_control']['exit_code'],-4)
  self.assertEqual(p.json.loads((p.O/'caller-qualification.json').read_bytes())['executions'],560)
  self.assertEqual(p.json.loads((p.O/'boundaries.json').read_bytes())['GNU_links'],20)
if __name__=='__main__':unittest.main()
