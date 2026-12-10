"""Direct preset constructor and its canonical existing callback ABI."""
import json,subprocess,sys,unittest
from tools.experiments import game_owner_attachment_effect_1519d030_match as context
class OwnerAttachmentEffectTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):context.prepare_run()
    def role(self,name):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_owner_attachment_effect_1519d030_match_'+name],cwd=context.TOOLROOT.parent,capture_output=True,text=True)
        (context.O/('role-'+name+'.log')).write_text(q.stdout+q.stderr)
        self.assertEqual(q.returncode,0,q.stdout[-2000:]+q.stderr[-5000:])
    def test_01_whole_owner_both_padders_rebases_and_guard_rejections(self):
        self.assertTrue(json.loads((context.O/'objects-v34.json').read_bytes())['passed']);self.role('guards')
    def test_02_guest_constructor_actual_factory_copy_callers_and_access_cuts(self):self.role('guest')
    def test_03_actual_callers_and_three_argument_link_API(self):
        data=json.loads((context.O/'inventory-v35.json').read_bytes())
        self.assertEqual(len(data['whole_ROM_literal_JAL_sites']),4)
        self.assertTrue(data['actual_link_provider_uses_three_arguments'])
        self.assertEqual(len(data['original_programs']),9)
    def test_04_defined_SDK32_six_TUs_three_profiles_and13_controls(self):self.role('native')
    def test_05_SDK_layout_provider_and_copy_ABI(self):self.role('interfaces')
    def test_06_complete_independent_image_prediction(self):context.verify_image()
if __name__=='__main__':unittest.main()
