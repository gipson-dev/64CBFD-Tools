"""Fresh viewport ABI, signed dimensions, native objects and complete image."""
import contextlib,io,json,unittest
from tools.experiments import game_viewport_dimension_tables_15015fbc_compile as r
from tools.experiments import game_viewport_dimension_tables_15015fbc_guards as guards,game_viewport_dimension_tables_15015fbc_owner as owner,game_viewport_dimension_tables_15015fbc_abi as abi,game_viewport_dimension_tables_15015fbc_rebases as rebases,game_viewport_dimension_tables_15015fbc_image as image
from tools.tests import game_viewport_dimension_tables_15015fbc_guest as guest,game_viewport_dimension_tables_15015fbc_native as native
class ViewportDimensionTables(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  with contextlib.redirect_stdout(io.StringIO()):r.evaluate('selected',r.BODY);guards.main();owner.main()
  assert r.payload(r.O/'selected-generic-owner.o',r.FN)==r.payload(r.PACKET/'selected-generic-owner.o',r.FN)
 def test_01_dimensions_source_and_ABI(self):
  with contextlib.redirect_stdout(io.StringIO()):a=abi.main();g=guest.main();n=native.main()
  self.assertTrue(a['caller_result_unused_before_next_helper']);self.assertEqual((g['cases'],g['executions'],g['original_Init_call_delay_window_executions'],g['padded_original_fault_prefix_executions'],n['cases'],n['executions']),(1408,5632,16,174,896,2688));self.assertEqual(g['coverage_words'],[104,100,104,104]);self.assertEqual(n['negative_controls'],8)
  print(json.dumps(dict(stage='dimensions-source-ABI',guest_cases=1408,guest_executions=5632,caller_window_executions=16,fault_prefix_executions=174,native_executions=2688,native_controls=8,source_installed=r.LIVE)),flush=True)
 def test_02_owner_and_image(self):
  from tools.experiments import game_viewport_dimension_tables_15015fbc_actual as actual
  with contextlib.redirect_stdout(io.StringIO()):b=rebases.main();a=actual.main();i=image.main()
  self.assertEqual((b['actual_GNU_links'],a['actual_Make_commands'],i['changed_bytes'],i['symbol_order_positions_changed'],i['whole_image_exclusions']),(16,3,414,8,0));self.assertEqual(i['predicted_ELF_sha256'],r.MANIFEST['predicted_ELF_sha256'])
  if r.LIVE:self.assertEqual((r.R/r.MANIFEST['object']).read_bytes(),(r.O/'actual-proposed-owner.o').read_bytes())
  print(json.dumps(dict(stage='owner-image',gnu_links=16,actual_stages=3,changed_bytes=414,metadata_bytes=87,symbol_positions=8,image_exclusions=0,predicted_ELF_SHA256=i['predicted_ELF_sha256'],source_installed=r.LIVE)),flush=True)
