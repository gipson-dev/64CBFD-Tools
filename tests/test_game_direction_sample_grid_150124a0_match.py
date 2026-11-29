import unittest,json,os
from tools.experiments import game_direction_sample_grid_150124a0_packet as packet,game_direction_sample_grid_150124a0_owner as owner,game_direction_sample_grid_150124a0_image as image,game_direction_sample_grid_150124a0_rebases as rebases
from tools.tests import game_direction_sample_grid_150124a0_reference as guest,game_direction_sample_grid_150124a0_callers as callers,game_direction_sample_grid_150124a0_native as native
class SampleGridTests(unittest.TestCase):
 def test_01_original_raw_guarded_state_and_complete_parent(self):
  if os.environ.get('CBFD_INPUT_PREFLIGHT'):
   q=json.loads(packet.Path(os.environ['CBFD_INPUT_PREFLIGHT']).read_bytes());packet.validate_receipt(q,False)
   for key,value in [('tools_relative_to_consumer','wrong-root'),('manifest_sha256','0'*64),('created_unix',0),('source_installed',True)]:
    bad=dict(q);bad[key]=value
    with self.assertRaises(AssertionError):packet.validate_receipt(bad,False)
  self.assertEqual(guest.main()['executions'],444);self.assertEqual(callers.main()['executions'],384)
 def test_02_SDK32_exact_semantic_body_mutations_and_rounding(self):
  self.assertEqual(native.main()['executions'],201)
 def test_03_both_complete_padders_actual_Make_and_strict_image(self):
  self.assertEqual(owner.main()['guards'],18);image.main()
 def test_04_GNU_links_at_independent_HI16_LO16_seams(self):
  rebases.main()
if __name__=='__main__':unittest.main()
