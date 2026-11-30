import json,unittest
from tools.experiments import game_record_strip_span_150156f4_packet as p,game_record_strip_span_150156f4_owner as owner,game_record_strip_span_150156f4_image as image,game_record_strip_span_150156f4_rebases as rebases,game_record_strip_span_150156f4_bindings as bindings
from tools.tests import game_record_strip_span_150156f4_reference as guest,game_record_strip_span_150156f4_controls as controls,game_record_strip_span_150156f4_connected as connected,game_record_strip_span_150156f4_native as native
def receipt(n):return json.loads((p.OUT/n).read_bytes())
class RecordStripSpanTests(unittest.TestCase):
 def test_01_direct_C_bindings_both_padders_actual_Make_and_strict_image(self):
  p.prepare();bindings.main();self.assertEqual(receipt('replay-bindings.json'),receipt('bindings.json'));owner.main();self.assertEqual(guest.streams()[0],guest.streams()[1]);self.assertEqual(receipt('replay-owner.json')['guards'],0);self.assertEqual(image.main()['whole_image_exclusions'],0)
 def test_02_model_connected_original_helpers_access_prefixes_and_controls(self):
  guest.main();self.assertEqual(receipt('replay-guest.json')['executions'],1416);controls.main();self.assertEqual(receipt('replay-guest-controls.json')['count'],8);connected.main();self.assertEqual(receipt('replay-connected.json')['executions'],432)
 def test_03_exact_SDK32_source_dispatcher_separate_TUs_and_effective_controls(self):
  native.main();self.assertEqual(receipt('replay-native.json')['executions'],2352)
 def test_04_GNU_links_at_entry_and_signed_LO_seams(self):
  rebases.main();self.assertEqual(receipt('replay-rebases.json')['actual_GNU_links'],16)
if __name__=='__main__':unittest.main()
