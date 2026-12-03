"""Actor-record callback: SDK32 semantics, complete owner and strict image."""
import contextlib,io,json,unittest
from tools.experiments import game_actor_record_launch_15071fdc_compile as q,game_actor_record_launch_15071fdc_header as header,game_actor_record_launch_15071fdc_image as image,game_actor_record_launch_15071fdc_abi as abi,game_actor_record_launch_15071fdc_guards as guards
from tools.tests import game_actor_record_launch_15071fdc_guest as guest,game_actor_record_launch_15071fdc_native as native,game_actor_record_launch_15071fdc_rebased_guest as rebased,game_actor_record_launch_15071fdc_caller as caller,game_actor_record_launch_15071fdc_coverage as coverage
class ActorRecordLaunch(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  with contextlib.redirect_stdout(io.StringIO()):q.main();header.main();abi.main();coverage.main()
 def test_01_source_ABI_guest_and_SDK32(self):
  with contextlib.redirect_stdout(io.StringIO()):g=guest.main();n=native.main();c=caller.main();w=guards.main()
  self.assertEqual((g['cases'],g['executions'],g['fault_prefix_executions'],n['cases'],n['executions'],n['negative_controls'],c['executions'],w['effective_rejections']),(998,2994,364,998,2994,12,36,90))
  self.assertEqual(g['coverage_words'],[112,112,112]);self.assertEqual(g['unvisited_word_indices'],[[21,53],[20,53],[21,53]])
  print(json.dumps(dict(stage='source-ABI-execution',guest_executions=2994,caller_executions=36,fault_prefix_executions=364,native_executions=2994,native_controls=12,guard_controls=90,source_installed=q.LIVE)),flush=True)
 def test_02_owners_relocations_and_whole_image(self):
  with contextlib.redirect_stdout(io.StringIO()):r=image.rebases();b=rebased.main();i=image.image()
  self.assertEqual((r['actual_GNU_links'],b['executions'],i['changed_bytes'],i['code_bytes'],i['comparison_exclusions'],i['symbol_positions_changed']),(16,144,488,382,0,10))
  self.assertEqual(i['ELF_SHA256'],q.MANIFEST['predicted_ELF_sha256'])
  p=json.loads((q.O/'pad-screen.json').read_bytes());self.assertEqual((p['guard_rows'],p['insertions'],p['omissions'],p['unchanged_neighbors']),(45,0,0,327));self.assertEqual(p['completed_padding_paths'],['generic'])
  self.assertEqual(p['unavailable_padding_paths'],{'generated':'patched func_1506EE60 is 0x50 bytes but its retail span is only 0x4C'})
  if q.LIVE:self.assertEqual((q.R/q.MANIFEST['object']).read_bytes(),(q.O/'actual-selected-padded-owner.o').read_bytes())
  print(json.dumps(dict(stage='owner-data-image',gnu_links=16,rebased_guest_executions=144,actual_Make_stages=10,header_owners=571,header_original_compiler_invocations=587,changed_bytes=488,code_bytes=382,guard_rows=45,insertions=0,omissions=0,image_exclusions=0,predicted_ELF_SHA256=i['ELF_SHA256'],source_installed=q.LIVE)),flush=True)
