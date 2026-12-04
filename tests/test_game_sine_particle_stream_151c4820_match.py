"""Guarded stream source, complete owner/image and runtime qualification."""
import unittest
from tools.experiments import game_sine_particle_stream_151c4820_match as p
from tools.experiments import game_sine_particle_stream_151c4820_objects as objects
from tools.experiments import game_sine_particle_stream_151c4820_owner as owner
from tools.experiments import game_sine_particle_stream_151c4820_make as make
from tools.experiments import game_sine_particle_stream_151c4820_image as image
from tools.tests import game_sine_particle_stream_151c4820_guest as guest
from tools.tests import game_sine_particle_stream_151c4820_native as native
from tools.tests import game_sine_particle_stream_151c4820_abi as abi
from tools.tests import game_sine_particle_stream_151c4820_boundaries as boundaries
class SineParticleStreamTests(unittest.TestCase):
 def test_01_complete_owner_actual_Make_and_independent_image(self):
  text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(p.O/'original-target.s').read_text();text=text.replace('endlabel '+p.FN,'.size '+p.FN+',.-'+p.FN)
  fresh=owner.assemble(text,'fresh-original-target');self.assertEqual(fresh.read_bytes(),(p.O/'original-target.o').read_bytes())
  objects.main();make.main();image.main()
  r=p.json.loads((p.O/'objects-screen.json').read_bytes());self.assertFalse(r['raw_byte_exact']);self.assertEqual((r['words'],r['retail_words'],r['frame'],r['new_guards'],r['insertions'],r['neighbors']),(163,164,296,7,1,18))
  r=p.json.loads((p.O/'image-screen.json').read_bytes());self.assertEqual((r['changed_bytes'],r['exclusions'],len(r['metadata_permutations'])),(502,0,0))
 def test_02_guest_native_canonical_ABI_and_adversarial_boundaries(self):
  guest.main();native.main();abi.main();boundaries.main()
  self.assertEqual(p.json.loads((p.O/'guest-qualification.json').read_bytes())['executions'],4032)
  self.assertEqual(p.json.loads((p.O/'native-qualification.json').read_bytes())['native_executions'],3840)
  r=p.json.loads((p.O/'boundary-qualification.json').read_bytes());self.assertEqual((r['qualified_witness_objects'],r['fresh_representative_padder_controls'],r['actual_GNU_links']),(515,32,42))
if __name__=='__main__':unittest.main()
