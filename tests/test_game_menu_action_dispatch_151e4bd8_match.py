"""Fresh menu-action transducer, native view, owner and strict-image qualification."""
import contextlib,io,json,unittest
from tools.experiments import game_menu_action_dispatch_151e4bd8_compile as r
from tools.experiments import game_menu_action_dispatch_151e4bd8_block as block,game_menu_action_dispatch_151e4bd8_owner as owner,game_menu_action_dispatch_151e4bd8_abi as abi,game_menu_action_dispatch_151e4bd8_rebases as rebases,game_menu_action_dispatch_151e4bd8_actual as actual,game_menu_action_dispatch_151e4bd8_image as image
from tools.tests import game_menu_action_dispatch_151e4bd8_guest as guest,game_menu_action_dispatch_151e4bd8_native as native
class MenuActionDispatch(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  with contextlib.redirect_stdout(io.StringIO()):r.main();block.main();owner.main()
 def test_01_source_ABI_and_execution(self):
  with contextlib.redirect_stdout(io.StringIO()):native.main();abi.main();guest.main()
  g=json.loads((r.O/'semantic-guest-screen.json').read_bytes());n=json.loads((r.O/'native-screen.json').read_bytes());a=json.loads((r.O/'abi-audit.json').read_bytes())
  self.assertEqual((g['cases'],g['executions'],g['caller_window_executions'],g['padded_original_fault_prefix_executions'],n['cases'],n['executions'],n['negative_controls']),(5120,20480,48,276,2560,7680,10));self.assertEqual(g['coverage_words'],[123]*4);self.assertTrue(a['V0_ignored_in_both_callers'])
  print(json.dumps(dict(stage='source-ABI-execution',guest_cases=5120,guest_executions=20480,caller_executions=48,fault_prefix_executions=276,native_executions=7680,native_controls=10,source_installed=r.LIVE)),flush=True)
 def test_02_owner_data_relocations_and_image(self):
  with contextlib.redirect_stdout(io.StringIO()):rebases.main();actual.main();image.main()
  b=json.loads((r.O/'snapshot-rebase-screen.json').read_bytes());a=json.loads((r.O/'snapshot-actual-recipe.json').read_bytes());i=json.loads((r.O/'strict-image-screen.json').read_bytes());p=json.loads((r.O/'pad-screen.json').read_bytes())
  self.assertEqual((b['actual_GNU_links'],a['total_actual_Make_commands'],i['changed_bytes'],i['comparison_exclusions'],p['guard_rows']),(16,3,437,0,42));self.assertEqual(i['ELF_SHA256'],r.MANIFEST['predicted_ELF_sha256']);self.assertEqual(i['runtime_tables_preserved_bytes'],224);self.assertEqual(i['symbol_positions_changed'],7)
  if r.LIVE:self.assertEqual((r.R/r.MANIFEST['object']).read_bytes(),(r.O/'actual-selected-padded-owner.o').read_bytes())
  print(json.dumps(dict(stage='owner-data-image',gnu_links=16,actual_stages=3,changed_bytes=437,code_bytes=387,metadata_bytes=50,symbol_positions=7,guard_rows=42,image_exclusions=0,predicted_ELF_SHA256=i['ELF_SHA256'],source_installed=r.LIVE)),flush=True)
