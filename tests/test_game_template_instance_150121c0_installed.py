import hashlib,json,unittest
from tools.experiments import game_template_instance_150121c0_packet as p
from tools.tests import game_template_instance_150121c0_installed as execution
class InstalledTemplateTests(unittest.TestCase):
 def test_01_actual_production_ELF_object_and_model(self):
  self.assertEqual(execution.main()['executions'],720)
 def test_02_explicit_reuse_of_unchanged_qualified_evidence(self):
  p.prepare()
  for n,d in p.MANIFEST['qualified_inputs'].items():self.assertEqual(p.sha(p.OUT/'qualified-inputs-provider-abi'/n),d)
  for name in ['caller-audit.json','guest.json','native.json','rebases.json','owner.json','private-image.json']:
   self.assertEqual(p.sha(p.OUT/'qualified-inputs-provider-abi'/name),p.MANIFEST['qualified_inputs'][name])
  print(json.dumps(dict(reused_qualified_reports=6,reused_not_fresh=True)),flush=True)
if __name__=='__main__':unittest.main()
