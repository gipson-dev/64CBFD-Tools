"""Position callback C: liveness, RNG, original caller and complete image."""
import contextlib,io,json,unittest
from tools.experiments import game_position_record_jitter_1517b500_compile as q,game_position_record_jitter_1517b500_image as image
from tools.tests import game_position_record_jitter_1517b500_guest as guest,game_position_record_jitter_1517b500_native as native
class PositionRecordJitter(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  with contextlib.redirect_stdout(io.StringIO()):q.owners();q.actual_and_abi()
 def test_01_source_ABI_guest_and_SDK32(self):
  with contextlib.redirect_stdout(io.StringIO()):g=guest.main();n=native.main()
  self.assertEqual((g['cases'],g['executions'],g['caller_window_executions'],g['fault_prefix_executions'],n['cases'],n['executions'],n['negative_controls']),(2748,10992,96,174,1908,5724,10))
  self.assertEqual(g['coverage_words'],[114]*4);self.assertEqual(g['actual_RNG_executions'],144)
  print(json.dumps(dict(stage='source-ABI-execution',guest_cases=2748,guest_executions=10992,caller_executions=96,fault_prefix_executions=174,actual_RNG_executions=144,native_executions=5724,native_controls=10,source_installed=q.LIVE)),flush=True)
 def test_02_owners_relocations_and_whole_image(self):
  with contextlib.redirect_stdout(io.StringIO()):r=image.rebases();i=image.image()
  self.assertEqual((r['actual_GNU_links'],r['relocation_sites'],i['changed_bytes'],i['code_bytes'],i['comparison_exclusions'],i['symbol_positions_changed']),(16,7,342,340,0,0))
  self.assertEqual(i['ELF_SHA256'],q.MANIFEST['predicted_ELF_sha256'])
  p=json.loads((q.O/'pad-screen.json').read_bytes());a=json.loads((q.O/'actual-ABI-screen.json').read_bytes());self.assertEqual((p['guard_rows'],p['insertions'],p['omissions'],a['actual_Make_stages'],a['neighbors']),(54,0,0,6,13))
  live=json.loads((q.O/'normalization-proof.json').read_bytes())['liveness'];self.assertEqual((live['nodes'],live['edges']),(147,163))
  if q.LIVE:self.assertEqual((q.R/q.MANIFEST['object']).read_bytes(),(q.O/'actual-selected-padded-owner.o').read_bytes())
  print(json.dumps(dict(stage='owner-data-image',gnu_links=16,actual_Make_stages=6,changed_bytes=342,code_bytes=340,metadata_bytes=2,guard_rows=54,insertions=0,omissions=0,image_exclusions=0,predicted_ELF_SHA256=i['ELF_SHA256'],source_installed=q.LIVE)),flush=True)
