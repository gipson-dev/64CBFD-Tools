import unittest,json
from tools.experiments import game_vertex_color_collector_15012c84_packet as p
from tools.tests import game_vertex_color_collector_15012c84_installed as execution
class InstalledVertexColorTests(unittest.TestCase):
 def test_01_actual_production_ELF_object_and_model(self):
  self.assertEqual(execution.main()['executions'],334)
 def test_02_explicit_unchanged_qualified_report_reuse(self):
  p.prepare()
  for n,d in p.MANIFEST['qualified_inputs'].items():self.assertEqual(p.sha(p.OUT/'qualified-inputs'/n),d)
  print(json.dumps(dict(reused_qualified_reports=8,reused_not_fresh=True)),flush=True)
if __name__=='__main__':unittest.main()
