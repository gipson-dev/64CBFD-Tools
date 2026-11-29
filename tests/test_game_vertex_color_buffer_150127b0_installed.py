import json,unittest
from tools.experiments import game_vertex_color_buffer_150127b0_packet as p
from tools.tests import game_vertex_color_buffer_150127b0_installed as execution,game_vertex_color_buffer_150127b0_native as native
class InstalledVertexColorBufferTests(unittest.TestCase):
 def test_01_actual_production_ELF_object_and_independent_model(self):
  self.assertEqual(execution.main()['executions'],128)
 def test_02_exact_live_source_SDK32_and_mutations(self):
  native.main();self.assertEqual(json.loads((p.OUT/'replay-native.json').read_bytes())['executions'],1005)
 def test_03_explicit_unchanged_qualified_report_reuse(self):
  p.prepare()
  for n,d in p.MANIFEST['qualified_inputs'].items():self.assertEqual(p.sha(p.OUT/'qualified-inputs'/n),d)
  print(json.dumps(dict(reused_qualified_snapshots=len(p.MANIFEST['qualified_inputs']),reused_not_fresh=True)),flush=True)
if __name__=='__main__':unittest.main()
