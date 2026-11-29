import unittest,json,os
from tools.experiments import game_vertex_color_collector_15012c84_packet as packet,game_vertex_color_collector_15012c84_owner as owner,game_vertex_color_collector_15012c84_image as image,game_vertex_color_collector_15012c84_rebases as rebases
from tools.tests import game_vertex_color_collector_15012c84_reference as guest,game_vertex_color_collector_15012c84_callers as callers,game_vertex_color_collector_15012c84_native as native
class VertexColorTests(unittest.TestCase):
 def test_01_complete_leaf_aliases_fault_prefixes_and_original_call_windows(self):
  if os.environ.get('CBFD_INPUT_PREFLIGHT'):
   q=json.loads(packet.Path(os.environ['CBFD_INPUT_PREFLIGHT']).read_bytes());packet.validate_receipt(q,False)
   for key,value in [('tools_relative_to_consumer','wrong-root'),('manifest_sha256','0'*64),('created_unix',0),('source_installed',True)]:
    bad=dict(q);bad[key]=value
    with self.assertRaises(AssertionError):packet.validate_receipt(bad,False)
  self.assertEqual(guest.main()['executions'],668);self.assertEqual(callers.main()['executions'],210)
 def test_02_SDK32_exact_semantic_body_and_large_counter_wrap(self):
  self.assertEqual(native.main()['executions'],1161)
 def test_03_both_complete_padders_actual_Make_and_strict_image(self):
  self.assertEqual(owner.main()['new_guards'],0);image.main()
 def test_04_GNU_links_at_independent_HI16_LO16_seams(self):
  rebases.main()
if __name__=='__main__':unittest.main()
