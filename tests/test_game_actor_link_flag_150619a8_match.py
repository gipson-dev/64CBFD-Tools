"""Direct actor-link update: source, SDK32, guest, owners and full image."""
import contextlib,io,json,unittest
from tools.experiments import game_actor_link_flag_150619a8_compile as q
from tools.tests import game_actor_link_flag_150619a8_guest as guest,game_actor_link_flag_150619a8_native as native
class ActorLinkFlags(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  with contextlib.redirect_stdout(io.StringIO()):q.owners();q.abi()
 def test_01_source_ABI_guest_and_SDK32(self):
  with contextlib.redirect_stdout(io.StringIO()):g=guest.main();n=native.main()
  self.assertEqual((g['cases'],g['executions'],g['caller_window_executions'],g['fault_prefix_executions'],n['executions'],n['negative_controls']),(1258,5032,16,336,3774,8));self.assertEqual(g['queue_lengths'],list(range(26)));self.assertEqual(g['coverage_words'],[102]*4)
  print(json.dumps(dict(stage='source-ABI-execution',guest_cases=1258,guest_executions=5032,caller_executions=16,fault_prefix_executions=336,native_executions=3774,native_controls=8,source_installed=q.LIVE)),flush=True)
 def test_02_owners_relocations_and_whole_image(self):
  with contextlib.redirect_stdout(io.StringIO()):r=q.rebases();i=q.image()
  self.assertEqual((r['actual_GNU_links'],i['changed_bytes'],i['comparison_exclusions'],i['symbol_positions_changed']),(16,339,0,0));self.assertEqual(i['ELF_SHA256'],q.MANIFEST['predicted_ELF_sha256'])
  if q.LIVE:
   self.assertEqual((q.R/q.MANIFEST['object']).read_bytes(),(q.O/'selected-padded-owner.o').read_bytes());self.assertEqual((q.R/'conker/build/src/game_45B80.c.o').read_bytes(),(q.O/'selected-caller-padded-owner.o').read_bytes())
  print(json.dumps(dict(stage='owner-data-image',gnu_links=16,actual_Make_stages=16,changed_bytes=339,code_bytes=337,metadata_bytes=2,guard_rows=0,image_exclusions=0,predicted_ELF_SHA256=i['ELF_SHA256'],source_installed=q.LIVE)),flush=True)
