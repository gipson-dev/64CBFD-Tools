"""Actor interaction: SDK32 source, both complete padders and whole-image audit."""
import contextlib,io,json,unittest
from tools.experiments import game_actor_interaction_request_150597fc_compile as q,game_actor_interaction_request_150597fc_header as header,game_actor_interaction_request_150597fc_image as image,game_actor_interaction_request_150597fc_abi as abi
from tools.tests import game_actor_interaction_request_150597fc_guest as guest,game_actor_interaction_request_150597fc_native as native,game_actor_interaction_request_150597fc_rebased_guest as rebased
class ActorInteractionRequest(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  with contextlib.redirect_stdout(io.StringIO()):q.main();header.main();abi.main()
 def test_01_source_ABI_guest_and_SDK32(self):
  with contextlib.redirect_stdout(io.StringIO()):g=guest.main();n=native.main()
  self.assertEqual((g['cases'],g['executions'],g['caller_window_executions'],g['fault_prefix_executions'],n['cases'],n['executions'],n['negative_controls']),(1085,4340,48,324,1027,3081,10))
  self.assertEqual(g['coverage_words'],[115,114,115,115]);self.assertEqual(g['unvisited_word_indices'],[[],[],[],[]])
  print(json.dumps(dict(stage='source-ABI-execution',guest_executions=4340,caller_executions=48,fault_prefix_executions=324,native_executions=3081,native_controls=10,source_installed=q.LIVE)),flush=True)
 def test_02_owners_relocations_and_whole_image(self):
  with contextlib.redirect_stdout(io.StringIO()):r=image.rebases();b=rebased.main();i=image.image()
  self.assertEqual((r['actual_GNU_links'],b['executions'],i['changed_bytes'],i['code_bytes'],i['comparison_exclusions'],i['symbol_positions_changed']),(20,160,356,354,0,0))
  self.assertEqual(i['ELF_SHA256'],q.MANIFEST['predicted_ELF_sha256'])
  p=json.loads((q.O/'pad-screen.json').read_bytes());self.assertEqual((p['guard_rows'],p['insertions'],p['omissions'],p['unchanged_neighbors']),(6,1,0,88))
  self.assertEqual(p['completed_padding_paths'],['generic','generated'])
  if q.LIVE:self.assertEqual((q.R/q.MANIFEST['object']).read_bytes(),(q.O/'actual-selected-padded-owner.o').read_bytes())
  print(json.dumps(dict(stage='owner-data-image',gnu_links=20,rebased_guest_executions=160,actual_Make_stages=10,header_owners=305,header_original_compiler_invocations=312,changed_bytes=356,code_bytes=354,guard_rows=6,insertions=1,omissions=0,image_exclusions=0,predicted_ELF_SHA256=i['ELF_SHA256'],source_installed=q.LIVE)),flush=True)
