import unittest,json,os
from tools.experiments import game_template_instance_150121c0_packet as packet
from tools.tests import game_template_instance_150121c0_reference as guest,game_template_instance_150121c0_native as native
from tools.experiments import game_template_instance_150121c0_owner as owner,game_template_instance_150121c0_image as image,game_template_instance_150121c0_rebases as rebases
class TemplateInstanceTests(unittest.TestCase):
 def test_01_guest_original_raw_projected_parent_and_controls(self):
  if os.environ.get('CBFD_INPUT_PREFLIGHT'):
   q=json.loads(packet.Path(os.environ['CBFD_INPUT_PREFLIGHT']).read_bytes());packet.validate_receipt(q,False)
   for key,value in [('tools_relative_to_consumer','wrong-root'),('manifest_sha256','0'*64),('created_unix',0),('source_installed',True)]:
    bad=dict(q);bad[key]=value
    with self.assertRaises(AssertionError):packet.validate_receipt(bad,False)
  q=guest.main();self.assertEqual(q['executions'],2160);self.assertEqual(q['reachable_body_words'],105);self.assertEqual(q['access_cut_triples'],156)
 def test_02_SDK32_complete_semantic_C(self):
  q=native.main();self.assertEqual(q['executions'],2160);self.assertEqual(len(q['effective_controls']),3)
 def test_03_both_padders_caller_owner_actual_Make_and_strict_image(self):
  owner.main();image.main()
 def test_04_actual_GNU_rebases_and_stale_relocation_controls(self):
  rebases.main()
if __name__=='__main__':unittest.main()
