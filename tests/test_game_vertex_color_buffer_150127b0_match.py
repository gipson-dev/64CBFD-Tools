import csv,json,struct,unittest
from pathlib import Path
from unittest.mock import patch
from tools.experiments import game_vertex_color_buffer_150127b0_packet as p,game_vertex_color_buffer_150127b0_normalize as normal,game_vertex_color_buffer_150127b0_owner as owner,game_vertex_color_buffer_150127b0_image as image,game_vertex_color_buffer_150127b0_rebases as rebases
from tools.tests import game_vertex_color_buffer_150127b0_reference as guest,game_vertex_color_buffer_150127b0_connected as connected,game_vertex_color_buffer_150127b0_alias as alias,game_vertex_color_buffer_150127b0_controls as controls,game_vertex_color_buffer_150127b0_literal as literal,game_vertex_color_buffer_150127b0_native as native
def receipt(n):return json.loads((p.OUT/n).read_bytes())
class VertexColorBufferTests(unittest.TestCase):
 def test_01_derived_provenance_both_padders_actual_Make_and_strict_image(self):
  p.prepare()
  original_read=Path.read_bytes
  def no_retail_read(path):
   if path==p.OUT/'original-function.bin':raise AssertionError('derivation consumed retail words')
   return original_read(path)
  with patch.object(Path,'read_bytes',no_retail_read):raw,refs,nodes=normal.derive()
  rows={int(r['offset'],0)//4:r for r in csv.DictReader((p.OUT/'proposed-word-patches.csv').open())if r['filename']=='generated_3FC60'and r['function']=='func_150127B0'}
  fmt=lambda r:';'.join(k+':'+n for k,n in r)if r else '-'
  self.assertEqual(len(rows),222)
  for i,node in enumerate(nodes):
   rr=list(refs.get(i*4,[]))
   if i in rows:
    r=rows[i];self.assertEqual((int(r['expected'],0),r['expected_relocations'],int(r['replacement'],0),r['replacement_relocations']),(raw[i],fmt(rr),node.w,fmt(node.refs)))
   else:self.assertEqual((raw[i],rr),(node.w,node.refs))
  self.assertEqual(owner.main()['stale_word_and_relocation_controls'],888)
  self.assertEqual(image.main()['whole_image_exclusions'],0)
 def test_02_raw_model_original_helpers_aliases_and_guarded_complete_state(self):
  guest.main();self.assertEqual(receipt('replay-shape9-guest.json')['executions'],882)
  connected.main();self.assertEqual(receipt('replay-connected.json')['executions'],126)
  alias.main();self.assertEqual(receipt('replay-alias-guest.json')['executions'],34)
  controls.main();self.assertEqual(receipt('replay-guest-controls.json')['executions'],198)
  self.assertEqual(literal.main()['executions'],896)
 def test_03_exact_SDK32_source_separate_TUs_and_mutations(self):
  native.main();self.assertEqual(receipt('replay-native.json')['executions'],1005)
 def test_04_actual_GNU_links_at_entry_and_data_seams(self):
  self.assertEqual(rebases.main()['actual_GNU_links'],16)
if __name__=='__main__':unittest.main()
