"""Channel fades: byte domains, callback lifetime, original caller and exact ELF."""
import json,unittest
from tools.experiments import game_channel_fade_transition_150617bc_match as objects,game_channel_fade_transition_150617bc_make as make,game_channel_fade_transition_150617bc_image as image
from tools.tests import game_channel_fade_transition_150617bc_native as native,game_channel_fade_transition_150617bc_guest as guest,game_channel_fade_transition_150617bc_callers as callers,game_channel_fade_transition_150617bc_boundaries as boundaries
class ChannelFadeTests(unittest.TestCase):
 def test_01_complete_owner_closed_CFG_padders_Make_and_image(self):
  q=objects.main();self.assertEqual((q['words'],q['slot_words'],q['frame'],q['guard_count'],q['raw_neighbors'],q['normalized_neighbors']),(108,108,32,11,88,88));self.assertTrue(q['both_complete_padders_equal']);self.assertEqual(q['GLOBAL_ASM_count'],18)
  proof=json.loads((objects.O/'control-proof.json').read_bytes());self.assertEqual(proof['structural_cases'],130560);self.assertEqual(len(proof['effective_controls']),4);self.assertTrue(proof['all32GPRs_equal_at_loop_join'])
  self.assertEqual(make.main()['commands'],5);self.assertTrue(image.main()['strict_predicted_ELF_equal'])
 def test_02_native_actual_SDK_byte_domains_and_callback_mutations(self):
  q=native.main();self.assertEqual(q['cases_per_profile'],522754);self.assertEqual(len(q['profiles']),3);self.assertEqual(len(q['effective_controls']),10);self.assertTrue(q['actual_SDK_layout_and_typed_void_callback']);self.assertTrue(q['strict_aliasing_trapping_UBSan_LTO_types'])
 def test_03_guest_reachable_words_aliases_full_states_and_fault_cuts(self):
  q=guest.main();self.assertEqual(q['guest_runs'],14960);self.assertEqual(q['normalized_fault_triples'],122);self.assertEqual(q['executed_words'],dict(retail=106,raw=106,generic=106,generated=106));self.assertEqual(q['body_words'],108);self.assertTrue(q['all_CFG_reachable_words_executed']);self.assertEqual(q['unreachable_word_indices'],dict(retail=[75,95],raw=[75,95],generic=[75,95],generated=[75,95]));self.assertTrue(q['all_terminal_registers_memory_and_machine_V0_equal']);self.assertTrue(q['effective_cached_bound_alias_control'])
 def test_04_original_actor_loop_and_child_return_poisons(self):
  q=callers.main();self.assertEqual((q['original_parent_words_pinned'],q['parent_words_executed'],q['child_words_executed'],q['connected_runs']),(105,97,95,384));self.assertTrue(q['complete_original_parent_connected']);self.assertTrue(q['parent_ignores_child_V0_before_independent_classifier_call']);self.assertTrue(q['opaque_classifier_and_lookup_models_bounded']);self.assertEqual(len(q['effective_controls']),2)
 def test_05_all_words_bindings_guards_and_independent_rebases(self):
  q=boundaries.main();self.assertEqual((q['all_word_mutations_visible_or_rejected'],q['all_binding_mutations_visible_or_rejected'],q['all11_guard_injected_binding_rejections'],q['all11_guard_removals_visible'],q['GNU_links']),(216,20,22,22,20));self.assertTrue(all(v['result']=='rejected'for v in q['overflow']))
if __name__=='__main__':unittest.main()
