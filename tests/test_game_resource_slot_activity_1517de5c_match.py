"""Resource slot activity: complete source, ABI, execution and strict image."""
import contextlib,io,json,unittest
from tools.experiments import game_resource_slot_activity_1517de5c_compile as q,game_resource_slot_activity_1517de5c_image as image
from tools.tests import game_resource_slot_activity_1517de5c_guest as guest,game_resource_slot_activity_1517de5c_native as native,game_resource_slot_activity_1517de5c_rebased_guest as rebased
class ResourceSlotActivity(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  with contextlib.redirect_stdout(io.StringIO()):q.owners();q.actual_and_abi()
 def test_01_source_ABI_guest_and_SDK32(self):
  with contextlib.redirect_stdout(io.StringIO()):g=guest.main();n=native.main()
  self.assertEqual((g['cases'],g['executions'],g['caller_window_executions'],g['helper_ABI_executions'],g['fault_prefix_executions'],n['cases'],n['executions'],n['negative_controls']),(651,2604,144,32,429,651,1953,10))
  self.assertEqual(g['coverage_words'],[128]*4)
  print(json.dumps(dict(stage='source-ABI-execution',guest_executions=2604,caller_executions=144,helper_ABI_executions=32,fault_prefix_executions=429,native_executions=1953,native_controls=10,source_installed=q.LIVE)),flush=True)
 def test_02_owners_relocations_and_whole_image(self):
  with contextlib.redirect_stdout(io.StringIO()):r=image.rebases();b=rebased.main();i=image.image()
  self.assertEqual((r['actual_GNU_links'],b['executions'],i['changed_bytes'],i['code_bytes'],i['comparison_exclusions'],i['symbol_positions_changed']),(20,32,663,420,0,14))
  self.assertEqual(i['ELF_SHA256'],q.MANIFEST['predicted_ELF_sha256'])
  p=json.loads((q.O/'pad-screen.json').read_bytes());a=json.loads((q.O/'actual-ABI-screen.json').read_bytes());self.assertEqual((p['guard_rows'],p['insertions'],p['omissions'],a['actual_Make_stages'],a['neighbors']),(71,0,0,6,12))
  self.assertTrue(p['companion']['still_nonmatching']);self.assertEqual(p['companion']['matching_credit'],0)
  proof=json.loads((q.O/'normalization-proof.json').read_bytes())['proof'];self.assertEqual((proof['symbolic_CFG_nodes'],len(proof['negative_controls'])),(143,9))
  if q.LIVE:self.assertEqual((q.R/q.MANIFEST['object']).read_bytes(),(q.O/'actual-selected-padded-owner.o').read_bytes())
  print(json.dumps(dict(stage='owner-data-image',gnu_links=20,rebased_guest_executions=32,actual_Make_stages=6,changed_bytes=663,code_bytes=420,symbol_table_permutations=14,guard_rows=71,insertions=0,omissions=0,image_exclusions=0,predicted_ELF_SHA256=i['ELF_SHA256'],source_installed=q.LIVE)),flush=True)
