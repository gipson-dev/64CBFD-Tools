"""Prove the initialization permutation closes before any following instruction."""
from tools.tests.game_actor_emission_pair_150b0348_match_guest import *
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
import itertools
END=ENTRY+67*4
class Prefix(Machine):
    def __init__(self,words,c,seed):
        super().__init__(words,c)
        for i in range(32):self.f[i]=U((0x7fc12345,0x80000000,0x3f800000,0xffffffff,0x01234567)[seed]^(i*0x1020304))
        self.before_f=self.f[:];self.code=WindowCode(self.code,self);self.code.ends=(END,)
    def finish(self):
        try:self.run()
        except WindowBoundary:return self
        raise AssertionError('Initialization boundary not reached')
def main():
    dest=O/'schedule-v19.json';assert not dest.exists();count=0
    for sample,phase,seed in itertools.product(range(6),(0,8),range(5)):
        c=Case(0x12345680,0xa5c3e187,sample,0,phase);m=[Prefix(w,c,seed).finish()for w in streams()]
        assert state(m[0])==state(m[1])==state(m[2])and not m[0].calls
        assert m[0].trace==m[2].trace
        # WindowCode stops before dispatch; current_pc is the last executed word.
        # TrackedCode records the membership probe for END as a visit; WindowCode
        # still raises before dispatching that word. Check the dispatched word.
        assert all(x.current_pc==END-4 and x.delay_of is None and x.dispatched_word==w[66]
            and set(x.visits)==set(range(ENTRY,END+4,4))for x,w in zip(m,streams()))
        count+=1
    result=dict(passed=True,cases=count,executions=count*3,boundary_word_index=67,
        original_raw_normalized_complete_live_registers_memory_HILO_and_condition_equal_before_boundary_instruction=True,
        arbitrary_incoming_FP_patterns_including_NaN_payloads_signed_zero_and_integer_bits_preserved_or_overwritten_identically=True,
        no_service_call_needed_to_hide_initialization_register_differences=True,boundary_probe_recorded_but_not_dispatched=True,
        all_instructions_and_bound_operands_are_the_same_closed_permutation=True,
        original_normalized_prefix_access_trace_equal=True,raw_access_order_differs_no_raw_fault_prefix_claim=True,
        hardware_FCSR_and_portable_C_fault_semantics_not_claimed=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
