"""Vertex bytes, alias order, real callers, guards, Make and independent ELF."""
import unittest
from tools.experiments import game_vertex_texture_offset_15062fc0_match as objects,game_vertex_texture_offset_15062fc0_make as make,game_vertex_texture_offset_15062fc0_image as image
from tools.tests import game_vertex_texture_offset_15062fc0_native as native,game_vertex_texture_offset_15062fc0_guest as guest,game_vertex_texture_offset_15062fc0_callers as callers,game_vertex_texture_offset_15062fc0_boundaries as boundaries
class VertexTextureTests(unittest.TestCase):
 def test_01_complete_owner_closed_roles_padders_Make_and_image(self):
  q=objects.main();self.assertEqual((q['words'],q['slot_words'],q['frame'],q['guard_count'],q['raw_neighbors'],q['normalized_neighbors']),(106,106,0,21,88,88));self.assertTrue(q['both_complete_padders_equal']);self.assertEqual(q['GLOBAL_ASM_count'],18);self.assertEqual(make.main()['commands'],5);self.assertTrue(image.main()['strict_predicted_ELF_equal'])
 def test_02_native_actual_source_signed_coordinates_aliases_and_controls(self):
  q=native.main();self.assertEqual(q['cases_per_profile'],409120);self.assertEqual(len(q['profiles']),3);self.assertEqual(len(q['effective_controls']),10);self.assertTrue(q['all65536_signed_S_and_T_coordinate_bits']);self.assertTrue(q['strict_aliasing_UBSan_traps_and_LTO_types'])
 def test_03_guest_all_words_aliases_complete_states_and_fault_cuts(self):
  q=guest.main();self.assertEqual(q['guest_runs'],12384);self.assertEqual(q['normalized_fault_triples'],92);self.assertEqual(q['executed_words'],dict(retail=106,raw=106,generic=106,generated=106));self.assertTrue(q['independent_complete_memory_ordered_trace_and_machine_V0_equal']);self.assertTrue(q['all_normalized_complete_states_equal']);self.assertEqual(len(q['effective_controls']),5)
 def test_04_original_complete_parent_other_window_and_return_poisons(self):
  q=callers.main();self.assertEqual((q['original_complete_parent_words'],q['original_other_parent_words_pinned'],q['original_other_parent_window_words_executed'],q['connected_runs']),(68,554,4,24096));self.assertTrue(q['complete_original_parent_executed']);self.assertFalse(q['whole_other_parent_executed']);self.assertTrue(q['last_child_V0_forwarded_without_explicit_read']);self.assertEqual(len(q['effective_controls']),6)
 def test_05_all_words_bindings_guards_and_independent_rebases(self):
  q=boundaries.main();self.assertEqual((q['all_word_mutations_visible_or_rejected'],q['all_binding_mutations_visible_or_rejected'],q['all21_guard_injected_binding_rejections'],q['all21_guard_removals_visible'],q['GNU_links']),(212,8,42,42,20));self.assertTrue(all(v['result']=='rejected'for v in q['overflow']))
if __name__=='__main__':unittest.main()
