import unittest
from tools.tests import game_ring_parameter_decay_1515c534_installed as execution,game_ring_parameter_decay_1515c534_reuse as reuse
class InstalledDecayTests(unittest.TestCase):
 def test_01_actual_production_ELF_object_and_reference(self):
  q=execution.main();self.assertEqual(q['executions'],3738);self.assertEqual(len(q['effective_controls']),2)
 def test_02_qualified_semantic_reuse_fingerprints(self):
  q=reuse.main();self.assertEqual(len(q['reused_qualified_reports']),8);self.assertTrue(q['semantic_reuse_not_reported_as_fresh'])
if __name__=='__main__':unittest.main()
