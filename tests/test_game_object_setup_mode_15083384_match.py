"""Fresh setup-mode C ABI, table, owner and full-image qualification."""
import contextlib,io,json,unittest
from tools.experiments import game_object_setup_mode_15083384_compile as r
from tools.experiments import game_object_setup_mode_15083384_block as block,game_object_setup_mode_15083384_owner as owner,game_object_setup_mode_15083384_abi as abi,game_object_setup_mode_15083384_rebases as rebases,game_object_setup_mode_15083384_actual as actual,game_object_setup_mode_15083384_image as image
from tools.tests import game_object_setup_mode_15083384_guest as guest,game_object_setup_mode_15083384_native as native
class ObjectSetupMode(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  with contextlib.redirect_stdout(io.StringIO()):r.main();block.main();owner.main()
 def test_01_source_ABI_and_execution(self):
  with contextlib.redirect_stdout(io.StringIO()):native.main();abi.main();guest.main()
  g=json.loads((r.O/'semantic-guest-screen.json').read_bytes());n=json.loads((r.O/'native-screen.json').read_bytes());a=json.loads((r.O/'abi-audit.json').read_bytes())
  self.assertEqual((g['cases'],g['executions'],g['caller_window_executions'],g['padded_original_fault_prefix_executions'],n['cases'],n['executions'],n['negative_controls']),(3800,15200,1176,162,2000,6000,10));self.assertEqual(g['coverage_words'],[117,116,117,117]);self.assertTrue(a['word_provider_transport_preserved'])
  print(json.dumps(dict(stage='source-ABI-execution',guest_cases=3800,guest_executions=15200,caller_executions=1176,fault_prefix_executions=162,native_executions=6000,native_controls=10,source_installed=r.LIVE)),flush=True)
 def test_02_owner_tables_relocations_and_image(self):
  with contextlib.redirect_stdout(io.StringIO()):rebases.main();actual.main();image.main()
  b=json.loads((r.O/'snapshot-rebase-screen.json').read_bytes());a=json.loads((r.O/'snapshot-actual-recipe.json').read_bytes());i=json.loads((r.O/'strict-image-screen.json').read_bytes());p=json.loads((r.O/'pad-screen.json').read_bytes())
  self.assertEqual((b['actual_GNU_links'],a['total_actual_Make_commands'],i['changed_bytes'],i['comparison_exclusions'],p['guard_rows']),(16,8,376,0,10));self.assertEqual(i['ELF_SHA256'],r.MANIFEST['predicted_ELF_sha256']);self.assertEqual(i['runtime_table_and_padding_bytes_preserved'],124)
  if r.LIVE:
   self.assertEqual((r.R/r.MANIFEST['object']).read_bytes(),(r.O/'actual-selected-padded-owner.o').read_bytes())
   self.assertEqual((r.R/'conker/build/src/game/generated_20AE20.c.o').read_bytes(),(r.O/'actual-selected-caller-padded-owner.o').read_bytes())
  print(json.dumps(dict(stage='owner-table-image',gnu_links=16,actual_stages=8,changed_bytes=376,metadata_bytes=2,guard_rows=10,insertions=1,image_exclusions=0,predicted_ELF_SHA256=i['ELF_SHA256'],source_installed=r.LIVE)),flush=True)
