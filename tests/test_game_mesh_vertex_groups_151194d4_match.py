"""Fresh actual owner/image and scoped recursive, native, caller and ABI gates."""
import unittest,shutil
from tools.experiments import game_mesh_vertex_groups_151194d4_match as p
from tools.experiments import game_mesh_vertex_groups_151194d4_objects as objects
from tools.experiments import game_mesh_vertex_groups_151194d4_make as make
from tools.experiments import game_mesh_vertex_groups_151194d4_image as image
from tools.tests import game_mesh_vertex_groups_151194d4_cfg as cfg
from tools.tests import game_mesh_vertex_groups_151194d4_sdk as sdk
from tools.tests import game_mesh_vertex_groups_151194d4_guest as guest
from tools.tests import game_mesh_vertex_groups_151194d4_native as native
from tools.tests import game_mesh_vertex_groups_151194d4_callers as callers
from tools.tests import game_mesh_vertex_groups_151194d4_boundaries as boundaries
class MeshVertexGroupTests(unittest.TestCase):
 def test_01_actual_owner_both_padders_and_literal_image(self):
  text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(p.O/'original-target.s').read_text()
  text=text.replace('endlabel '+p.FN,'.size '+p.FN+',.-'+p.FN)
  obj=objects.assemble(text,'fresh-original-target');shutil.copyfile(obj,p.O/'original-target.o')
  objects.main();make.main();image.main();cfg.main()
  r=p.json.loads((p.O/'objects-screen.json').read_bytes());self.assertTrue(r['raw_byte_exact']);self.assertEqual((r['raw_words'],r['frame'],r['guard_rows_added']),(128,80,0))
  self.assertEqual(p.json.loads((p.O/'image-screen.json').read_bytes())['exclusions'],0)
 def test_02_execution_native_contract_real_caller_and_GNU_links(self):
  sdk.main();guest.main();native.main();callers.main();boundaries.main()
  self.assertEqual(p.json.loads((p.O/'guest-qualification.json').read_bytes())['executions'],2844)
  self.assertEqual(p.json.loads((p.O/'guest-qualification.json').read_bytes())['target_words_visited'],125)
  self.assertEqual(p.json.loads((p.O/'native-qualification.json').read_bytes())['native_executions'],2115)
  self.assertEqual(p.json.loads((p.O/'caller-qualification.json').read_bytes())['executions'],1536)
  self.assertEqual(p.json.loads((p.O/'boundaries.json').read_bytes())['GNU_links'],20)
if __name__=='__main__':unittest.main()
