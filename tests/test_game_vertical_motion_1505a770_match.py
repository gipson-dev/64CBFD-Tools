"""Vertical motion: natural C, complete owners, legal aliases and full image."""
import contextlib,io,json,unittest
from tools.experiments import game_vertical_motion_1505a770_compile as q,game_vertical_motion_1505a770_scope as scope,game_vertical_motion_1505a770_abi as abi,game_vertical_motion_1505a770_proof as proof,game_vertical_motion_1505a770_image as image
from tools.tests import game_vertical_motion_1505a770_guest as guest,game_vertical_motion_1505a770_native as native,game_vertical_motion_1505a770_rebased_guest as rebased
class VerticalMotion(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  with contextlib.redirect_stdout(io.StringIO()):q.main();scope.main();abi.main();proof.main()
 def test_01_source_ABI_guest_and_SDK32(self):
  with contextlib.redirect_stdout(io.StringIO()):g=guest.main();n=native.main()
  self.assertEqual((g['cases'],g['executions'],g['caller_window_executions'],g['fault_prefix_executions'],n['cases'],n['executions'],n['negative_controls']),(720,2880,168,240,720,2160,10))
  self.assertEqual(g['coverage_words'],[143]*4)
  print(json.dumps(dict(stage='source-ABI-execution',guest_executions=2880,caller_executions=168,fault_prefix_executions=240,native_executions=2160,native_controls=10,source_installed=q.LIVE)),flush=True)
 def test_02_owners_relocations_and_whole_image(self):
  with contextlib.redirect_stdout(io.StringIO()):r=image.rebases();b=rebased.main();i=image.image()
  self.assertEqual((r['actual_GNU_links'],b['executions'],i['changed_bytes'],i['code_bytes'],i['comparison_exclusions'],i['symbol_positions_changed']),(20,120,505,445,0,5))
  self.assertEqual(i['ELF_SHA256'],q.MANIFEST['predicted_ELF_sha256'])
  p=json.loads((q.O/'pad-screen.json').read_bytes());self.assertEqual((p['guard_rows'],p['insertions'],p['omissions'],p['unchanged_neighbors']),(0,0,0,88))
  self.assertEqual(p['complete_padders'],['generic','generated'])
  if q.LIVE:self.assertEqual((q.R/q.MANIFEST['object']).read_bytes(),(q.O/'actual-selected-padded-owner.o').read_bytes())
  print(json.dumps(dict(stage='owner-data-image',gnu_links=20,rebased_guest_executions=120,actual_Make_stages=10,changed_bytes=505,code_bytes=445,guard_rows=0,insertions=0,omissions=0,image_exclusions=0,predicted_ELF_SHA256=i['ELF_SHA256'],source_installed=q.LIVE)),flush=True)
