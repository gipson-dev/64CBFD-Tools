"""Outline C: original saved-register lifetime, public stores and every image byte."""
import contextlib,io,json,unittest
from tools.experiments import game_framebuffer_outline_15040fcc_compile as q,game_framebuffer_outline_15040fcc_abi as abi,game_framebuffer_outline_15040fcc_image as image
from tools.tests import game_framebuffer_outline_15040fcc_guest as guest,game_framebuffer_outline_15040fcc_native as native,game_framebuffer_outline_15040fcc_rebased_guest as rebased
class FramebufferOutline(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  with contextlib.redirect_stdout(io.StringIO()):q.main();abi.main()
 def test_01_source_ABI_guest_and_SDK32(self):
  with contextlib.redirect_stdout(io.StringIO()):g=guest.main();n=native.main()
  self.assertEqual((g['cases'],g['executions'],g['fault_prefix_executions'],n['cases'],n['executions'],n['negative_controls']),(368,1472,240,352,1056,10));self.assertEqual(g['coverage_words'],[180]*4)
  print(json.dumps(dict(stage='source-ABI-execution',guest_executions=1472,fault_prefix_executions=240,native_executions=1056,native_controls=10,source_installed=q.LIVE)),flush=True)
 def test_02_owners_relocations_and_whole_image(self):
  with contextlib.redirect_stdout(io.StringIO()):r=image.rebases();b=rebased.main();i=image.image()
  self.assertEqual((r['actual_GNU_links'],b['executions'],i['changed_bytes'],i['code_bytes'],i['comparison_exclusions'],i['symbol_positions_changed']),(20,56,501,499,0,0));self.assertEqual(i['ELF_SHA256'],q.MANIFEST['predicted_ELF_sha256'])
  p=json.loads((q.O/'pad-screen.json').read_bytes());self.assertEqual((p['guard_rows'],p['insertions'],p['omissions'],p['unchanged_neighbors']),(0,0,0,3));self.assertEqual(p['complete_padders'],['generic','generated'])
  if q.LIVE:self.assertEqual((q.R/q.MANIFEST['object']).read_bytes(),(q.O/'actual-selected-padded-owner.o').read_bytes())
  print(json.dumps(dict(stage='owner-data-image',gnu_links=20,rebased_guest_executions=56,actual_Make_stages=6,changed_bytes=501,code_bytes=499,guard_rows=0,insertions=0,omissions=0,image_exclusions=0,predicted_ELF_SHA256=i['ELF_SHA256'],source_installed=q.LIVE)),flush=True)
