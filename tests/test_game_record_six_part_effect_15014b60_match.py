import csv,json,struct,unittest
from pathlib import Path
from unittest.mock import patch
from tools.experiments import game_record_six_part_effect_15014b60_packet as p,game_record_six_part_effect_15014b60_normalize as normal,game_record_six_part_effect_15014b60_owner as owner,game_record_six_part_effect_15014b60_image as image,game_record_six_part_effect_15014b60_rebases as rebases,game_record_six_part_effect_15014b60_bindings as bindings
from tools.tests import game_record_six_part_effect_15014b60_reference as guest,game_record_six_part_effect_15014b60_controls as controls,game_record_six_part_effect_15014b60_connected as connected,game_record_six_part_effect_15014b60_native as native
def receipt(n):return json.loads((p.OUT/n).read_bytes())
class RecordSixPartEffectTests(unittest.TestCase):
 def test_01_derived_schedule_bindings_both_padders_actual_Make_and_strict_image(self):
  p.prepare();data,refs=owner.m.payload(p.OUT/'qualified-owner.o','func_15014B60');original=Path.read_bytes
  def no_retail(path):
   if path==p.OUT/'original-function.bin':raise AssertionError('derivation consumed retail words')
   return original(path)
  with patch.object(Path,'read_bytes',no_retail):derived,newrefs=normal.normalize(data,refs)
  rows={int(r['offset'],0)//4:r for r in csv.DictReader((p.OUT/'proposed-word-patches.csv').open())if r['filename']=='game_40490'and r['function']=='func_15014B60'}
  self.assertEqual(len(rows),22);self.assertEqual(sorted(v for rr in refs.values()for v in rr),sorted(v for rr in newrefs.values()for v in rr))
  for i,(a,b)in enumerate(zip(struct.unpack('>259I',data),struct.unpack('>259I',derived))):
   if i in rows:self.assertEqual((int(rows[i]['expected'],0),int(rows[i]['replacement'],0),rows[i]['expected_relocations'],rows[i]['replacement_relocations']),(a,b,';'.join(k+':'+n for k,n in refs.get(i*4,[]))or'-',';'.join(k+':'+n for k,n in newrefs.get(i*4,[]))or'-'))
   else:self.assertEqual((a,refs.get(i*4)),(b,newrefs.get(i*4)))
  bindings.main();self.assertEqual(receipt('replay-bindings.json'),receipt('bindings.json'))
  owner.main();self.assertEqual(receipt('replay-owner.json')['stale_word_and_relocation_controls'],88)
  self.assertEqual(image.main()['whole_image_exclusions'],0)
 def test_02_raw_model_connected_original_helpers_access_prefixes_and_controls(self):
  guest.main();self.assertEqual(receipt('replay-guest.json')['executions'],2808)
  controls.main();self.assertEqual(receipt('replay-guest-controls.json')['count'],10)
  connected.main();self.assertEqual(receipt('replay-connected.json')['executions'],384)
 def test_03_exact_SDK32_source_dispatcher_separate_TUs_and_effective_controls(self):
  native.main();self.assertEqual(receipt('replay-native.json')['executions'],4830)
 def test_04_actual_GNU_links_at_entry_and_signed_LO_seams(self):
  rebases.main();self.assertEqual(receipt('replay-rebases.json')['actual_GNU_links'],16)
if __name__=='__main__':unittest.main()
