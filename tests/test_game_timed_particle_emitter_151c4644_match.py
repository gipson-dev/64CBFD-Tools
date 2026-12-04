"""Direct source, complete owner/image and bounded callback/runtime qualification."""
import unittest,shutil
from tools.experiments import game_timed_particle_emitter_151c4644_match as p
from tools.experiments import game_timed_particle_emitter_151c4644_objects as objects
from tools.experiments import game_timed_particle_emitter_151c4644_make as make
from tools.experiments import game_timed_particle_emitter_151c4644_image as image
from tools.tests import game_timed_particle_emitter_151c4644_guest as guest
from tools.tests import game_timed_particle_emitter_151c4644_native as native
from tools.tests import game_timed_particle_emitter_151c4644_abi as abi
from tools.tests import game_timed_particle_emitter_151c4644_boundaries as boundaries
class TimedParticleEmitterTests(unittest.TestCase):
 def test_01_complete_owner_actual_Make_and_independent_image(self):
  text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(p.O/'original-target.s').read_text();text=text.replace('endlabel '+p.FN,'.size '+p.FN+',.-'+p.FN)
  fresh=objects.assemble(text,'fresh-original-target');self.assertEqual(fresh.read_bytes(),(p.O/'original-target.o').read_bytes())
  objects.main();make.main();image.main()
  r=p.json.loads((p.O/'objects-screen.json').read_bytes());self.assertTrue(r['raw_byte_exact']);self.assertEqual((r['words'],r['frame'],r['new_guards'],r['neighbors']),(119,144,0,18))
  r=p.json.loads((p.O/'image-screen.json').read_bytes());self.assertEqual((r['changed_bytes'],r['exclusions'],len(r['metadata_permutations'])),(392,0,6))
 def test_02_guest_native_canonical_ABI_and_adversarial_boundaries(self):
  guest.main();native.main();abi.main();boundaries.main()
  self.assertEqual(p.json.loads((p.O/'guest-qualification.json').read_bytes())['executions'],5120)
  self.assertEqual(p.json.loads((p.O/'native-qualification.json').read_bytes())['native_executions'],4608)
  r=p.json.loads((p.O/'boundary-qualification.json').read_bytes());self.assertEqual((r['qualified_padder_word_controls_verified'],r['fresh_padder_word_controls'],r['actual_GNU_links']),(238,32,42))
if __name__=='__main__':unittest.main()
