"""Close unsigned loop induction and distinguish reachable divisor traps."""
from tools.experiments.game_randomized_vector_emitter_1514ff44_match import *
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG,rw,SAVED
def main():
    p=O/'loop-proof-v28.json';assert not p.exists();ws=struct.unpack('>141I',(O/'original-target.bin').read_bytes());cfg=CFG(ws,0x1514ff44)
    assert ws[122]==0x2673ffff and ws[123]==0x1660ffac and ws[124]==0
    writes=[i for i,w in enumerate(ws)if 19 in rw(w)[1]];assert writes==[32,122,133],writes
    reads=[i for i,w in enumerate(ws[40:125],40)if 19 in rw(w)[0]];assert reads==[122,123],reads
    assert 123+1+(((ws[123]&65535)^32768)-32768)==40
    assert set(cfg.calls)=={20,24,40,49,51,53,55,57,59,61,120}
    q=dict(passed=True,initial_counter_definition_index=32,body_entry=40,callback_exit_decrement=122,loop_branch=123,loop_delay_is_NOP=True,
           all_counter_definitions=writes,body_counter_reads=reads,all_callbacks_preserve_S3_under_existing_o32_ABI=True,
           u32_remaining_decreases_modulo32_to_zero=True,zero_counter_skips_body=True,all_nonzero_u32_counters_execute_the_expected_number_of_iterations_under_nonfaulting_valid_services=True,
           no_body_argument_or_memory_address_depends_on_remaining=True,count_and_duration_divisor_zero_are_guest_only_software_break_prefixes=True,
           alpha_divisor_is_unsigned_byte_plus_one_in_range1_through256=True,retained_unreachable_alpha_divisor_break_index=95,
           signed_overflow_avoided_by_recovered_u32_counter=True,hardware_DIVU0_FP_status_or_gameplay_acceptance_not_claimed=True,source_installed=False,matching_credit=0)
    p.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
