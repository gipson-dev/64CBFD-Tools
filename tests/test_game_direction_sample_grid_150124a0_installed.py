import unittest,json
from tools.experiments import game_direction_sample_grid_150124a0_packet as p
from tools.tests import game_direction_sample_grid_150124a0_installed as execution,game_direction_sample_grid_150124a0_native as native
class InstalledSampleGridTests(unittest.TestCase):
 def test_01_actual_production_ELF_object_and_model(self):
  self.assertEqual(execution.main()['executions'],148)
 def test_02_explicit_unchanged_qualified_report_reuse(self):
  p.prepare()
  for n,d in p.MANIFEST['qualified_inputs'].items():self.assertEqual(p.sha(p.OUT/'qualified-inputs'/n),d)
  print(json.dumps(dict(reused_qualified_reports=9,reused_not_fresh=True)),flush=True)
 def test_03_final_component_names_exact_SDK32_body(self):
  self.assertEqual(native.main()['executions'],201)
if __name__=='__main__':unittest.main()
