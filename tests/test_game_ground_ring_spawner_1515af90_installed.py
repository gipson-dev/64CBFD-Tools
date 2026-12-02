import json,struct,unittest
from tools.experiments import game_ground_ring_spawner_1515af90_packet as p,game_ground_ring_spawner_1515af90_compile as m,game_ground_ring_spawner_1515af90_block as block
from tools.tests import game_ground_ring_spawner_1515af90_guest as guest,game_ground_ring_spawner_1515af90_native as native,game_ground_ring_spawner_1515af90_connected as connected,game_ground_ring_spawner_1515af90_collision as collision
from tools.experiments.game_actor_classifier_candidates import sections
class InstalledGroundSpawnerTests(unittest.TestCase):
 def test_01_production_slot_and_connected_original_caller(self):
  p.prepare();self.assertTrue(p.installed());base,code=sections(p.ROOT/'conker/build/conker.us.elf')['.game'];slot=code[0x1515AF90-base:0x1515B21C-base]
  self.assertEqual(slot,(p.OUT/'original-func_1515AF90.bin').read_bytes());self.assertEqual(len(slot),652)
  blob,refs=m.payload(p.ROOT/p.MANIFEST['object'],m.FN);syms={n:row[1]for _,n,row,_ in m.symbol_rows((m.B/'conker/build/conker.us.elf').read_bytes())if n}
  self.assertEqual(struct.pack('>163I',*m.bound_blob(blob,refs,syms)),slot)
  self.assertTrue(block.main()['normalization_proved']);self.assertEqual(guest.main()['executions'],1108);self.assertEqual(connected.main()['executions'],1280)
  print(json.dumps(dict(all163_production_slot_words_equal_original=True,production_object_and_ELF_equal=True,source_installed=True,matching_credit=0)),flush=True)
 def test_02_live_C_collision_and_pinned_image_receipt(self):
  self.assertEqual(native.main()['executions'],816);self.assertTrue(collision.main()['all_statically_reachable_words_reached'])
  q=json.loads((p.OUT/'qualified-inputs/ground-snapshot-strict-image.json').read_bytes());self.assertEqual(q['predicted_ELF_sha256'],p.sha(p.ROOT/'conker/build/conker.us.elf'));self.assertEqual(q['whole_image_exclusions'],0)
  print(json.dumps(dict(pinned_unchanged_strict_image_qualification_reused=True,reused_not_fresh=True,whole_image_exclusions=0,source_installed=True,matching_credit=0)),flush=True)
if __name__=='__main__':unittest.main()
