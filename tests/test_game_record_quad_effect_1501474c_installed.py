import json,unittest
from tools.experiments import game_record_quad_effect_1501474c_packet as p
from tools.tests import game_record_quad_effect_1501474c_installed as execution,game_record_quad_effect_1501474c_native as native
class InstalledRecordQuadEffectTests(unittest.TestCase):
 def test_01_actual_production_ELF_object_and_independent_model(self):
  self.assertEqual(execution.main()['executions'],1134)
 def test_02_exact_live_source_SDK32_and_effective_controls(self):
  native.main();self.assertEqual(json.loads((p.OUT/'replay-native.json').read_bytes())['executions'],2478)
 def test_03_explicit_unchanged_qualified_report_reuse(self):
  p.prepare()
  for n,d in p.MANIFEST['qualified_inputs'].items():self.assertEqual(p.sha(p.OUT/'qualified-inputs'/n),d)
  print(json.dumps(dict(reused_qualified_snapshots=len(p.MANIFEST['qualified_inputs']),reused_not_fresh=True)),flush=True)
if __name__=='__main__':unittest.main()
