import csv,json,struct,unittest
from pathlib import Path
from unittest.mock import patch
from tools.experiments import game_record_scaled_effect_150142ec_packet as p,game_record_scaled_effect_150142ec_normalize as normal,game_record_scaled_effect_150142ec_owner as owner,game_record_scaled_effect_150142ec_image as image,game_record_scaled_effect_150142ec_rebases as rebases,game_record_scaled_effect_150142ec_bindings as bindings
from tools.tests import game_record_scaled_effect_150142ec_reference as guest,game_record_scaled_effect_150142ec_controls as controls,game_record_scaled_effect_150142ec_connected as connected,game_record_scaled_effect_150142ec_native as native
def receipt(n):return json.loads((p.OUT/n).read_bytes())
class RecordScaledEffectTests(unittest.TestCase):
 def test_01_derived_role_bindings_both_padders_actual_Make_and_strict_image(self):
  p.prepare();data,refs=owner.m.payload(p.OUT/'qualified-owner.o','func_150142EC');original=Path.read_bytes
  def no_retail(path):
   if path==p.OUT/'original-function.bin':raise AssertionError('derivation consumed retail words')
   return original(path)
  with patch.object(Path,'read_bytes',no_retail):derived,newrefs=normal.normalize(data,refs)
  rows={int(r['offset'],0)//4:r for r in csv.DictReader((p.OUT/'proposed-word-patches.csv').open())if r['filename']=='game_40490'and r['function']=='func_150142EC'}
  self.assertEqual(len(rows),3);self.assertEqual(refs,newrefs)
  for i,(a,b)in enumerate(zip(struct.unpack('>115I',data),struct.unpack('>115I',derived))):
   if i in rows:self.assertEqual((int(rows[i]['expected'],0),int(rows[i]['replacement'],0),rows[i]['expected_relocations'],rows[i]['replacement_relocations']),(a,b,'-','-'))
   else:self.assertEqual(a,b)
  bindings.main();self.assertEqual(receipt('replay-bindings.json'),receipt('bindings.json'))
  owner.main();self.assertEqual(receipt('replay-owner.json')['stale_word_and_relocation_controls'],12)
  self.assertEqual(image.main()['whole_image_exclusions'],0)
 def test_02_raw_model_connected_original_helpers_access_prefixes_and_controls(self):
  guest.main();self.assertEqual(receipt('replay-guest.json')['executions'],2793)
  controls.main();self.assertEqual(receipt('replay-guest-controls.json')['count'],8)
  connected.main();self.assertEqual(receipt('replay-connected.json')['executions'],768)
 def test_03_exact_SDK32_source_dispatcher_separate_TUs_and_effective_controls(self):
  native.main();self.assertEqual(receipt('replay-native.json')['executions'],4686)
 def test_04_actual_GNU_links_at_entry_and_signed_LO_seams(self):
  rebases.main();self.assertEqual(receipt('replay-rebases.json')['actual_GNU_links'],16)
if __name__=='__main__':unittest.main()
