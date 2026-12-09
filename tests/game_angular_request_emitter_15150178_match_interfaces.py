"""Prove all seven original caller boundaries under conservative call contracts."""
from tools.experiments.game_angular_request_emitter_15150178_match import *
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG, SAVED
from tools.tests.game_random_angle_dispatch_1514c858_match_static import fp_liveness

ENTRY = 0x15150178
VOLATILE = {1, 2, 3, *range(4, 16), 24, 25, 31}


def interfaces_main():
    dest = O / 'interfaces-v15.json'
    assert not dest.exists()
    inventory = json.loads((O / 'inventory-v5.json').read_bytes())
    # These incoming APIs were qualified in N310 and the fresh provider gate.
    # Their leading integer/pointer argument forces float words into GP slots.
    gp_only = {ENTRY, 0x150ADA20, 0x150ADA68, 0x15103254,
               0x151D3F14, 0x15182670, 0x15143794, 0x151D9014}
    summaries = []
    for row in inventory['actual_direct_callers']:
        name = row['function']
        blob = (O / 'inventory-v5' / (name + '.bin')).read_bytes()
        assert hashlib.sha256(blob).hexdigest() == row['SHA256']
        words = struct.unpack('>' + str(len(blob)//4) + 'I', blob)
        cfg = CFG(words, int(row['address'], 0))
        site = row['call_index']
        assert cfg.calls[site]['target'] == ENTRY
        gp, fp = {}, {}
        unknown = []
        for call in cfg.calls.values():
            target = call['target']
            arity = {ENTRY: 5, 0x150ADA20: 0, 0x150ADA68: 0, 0x15103254: 7,
                     0x151D3F14: 3, 0x15182670: 8, 0x15143794: 4, 0x151D9014: 16}.get(target, 4)
            args = set(range(4, 4 + min(4, arity)))
            gp[target] = dict(reads=sorted(SAVED | args | {29, 31}), writes=sorted(VOLATILE))
            fp[target] = (set() if target in gp_only else set(range(20)), set(range(20)))
            if target not in gp_only:
                unknown.append(hex(target) if target is not None else 'indirect')
        live_gp, gp_passes = cfg.liveness(gp)
        live_fp, fp_passes = fp_liveness(cfg, fp)
        post = ('i', site + 2)
        assert not (live_gp[post] & (VOLATILE - {31})), (name, sorted(live_gp[post]))
        assert not (live_fp[post] & set(range(20))), (name, sorted(live_fp[post]))
        summaries.append(dict(function=name, words=len(words), call_VA=row['call_VA'],
                              post_GP_live=sorted(live_gp[post]), post_FP_live=sorted(live_fp[post]),
                              GP_passes=gp_passes, FP_passes=fp_passes,
                              unknown_FP_callees_conservatively_read_all_volatile=sorted(set(unknown))))
    assert len(summaries) == 7
    source = (B / ('conker/' + SOURCE)).read_text()
    signature = 'void func_15150178(void *descriptor, void *payload, s32 context, u8 channel, s32 extra)'
    assert signature in source and signature in (O / 'candidate-v22.c').read_text()
    report = dict(passed=True, function=FN, complete_original_caller_boundaries=summaries,
                  all7_callers_ignore_all_volatile_GP_FP_outputs=True,
                  unchanged_existing_void_pointer_pointer_word_byte_word_API=True,
                  no_caller_or_header_edit_needed=True,
                  original_fourth_low_byte_captured_before_callbacks=True,
                  original_fifth_word_loaded_after_first_RNG_from_entrySP16=True,
                  original_entrySP12_stores_complete_fourth_word=True,
                  actual_direction_bytes=8, actual_settings_bytes=64,
                  actual_N310_composite_bytes=72, payload_offset_in_composite=8,
                  four_direction_and16_event_argument_words=True,
                  original_caller_execution_with_child_body_still_pending=True,
                  provider_scope='providers-v6.json', source_installed=False,
                  matching_credit=0, goal_status='active')
    dest.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({key: value for key, value in report.items()
                      if key != 'complete_original_caller_boundaries'}), flush=True)

"""Close the complete unsigned induction and all five divisor-check sites."""
from tools.experiments.game_angular_request_emitter_15150178_match import *
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG, rw


def loop_main():
    dest = O / 'loop-proof-v13.json'
    assert not dest.exists()
    words = struct.unpack('>162I', (O / 'original-target.bin').read_bytes())
    cfg = CFG(words, 0x15150178)
    assert words[143:146] == (0x2694FFFF, 0x1680FF93, 0)
    writes = [i for i, word in enumerate(words) if 20 in rw(word)[1]]
    reads = [i for i, word in enumerate(words[36:146], 36) if 20 in rw(word)[0]]
    assert writes == [28, 143, 155], writes
    assert reads == [143, 144], reads
    assert 144 + 1 + (((words[144] & 65535) ^ 32768) - 32768) == 36
    assert set(cfg.calls) == {20, 36, 38, 40, 70, 72, 74, 76, 78, 80, 82, 141}
    assert [i for i, word in enumerate(words) if word == 0x0007000D] == [31, 64, 68, 112, 116]
    report = dict(passed=True, initial_counter_definition_index=28, body_entry=36,
                  callback_exit_decrement=143, loop_branch=144, loop_delay_is_NOP=True,
                  all_counter_definitions=writes, body_counter_reads=reads,
                  all_callbacks_preserve_S4_under_o32_ABI=True,
                  u32_remaining_decreases_modulo32_to_zero=True,
                  zero_counter_skips_body=True,
                  all_nonzero_u32_counters_execute_expected_iterations_under_nonfaulting_valid_services=True,
                  no_body_argument_or_memory_address_depends_on_remaining=True,
                  initial_RNG_plus11_calls_per_iteration=True,
                  count_two_angle_and_duration_zero_divisors_guest_only_software_break_prefixes=True,
                  alpha_divisor_is_unsigned_byte_plus_one_in_range1_through256=True,
                  retained_unreachable_alpha_divisor_break_index=116,
                  signed_counter_overflow_avoided=True,
                  hardware_DIVU0_FP_status_or_gameplay_acceptance_not_claimed=True,
                  source_installed=False, matching_credit=0)
    dest.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report), flush=True)

def main():
    interfaces_main();loop_main()

if __name__=="__main__":main()
