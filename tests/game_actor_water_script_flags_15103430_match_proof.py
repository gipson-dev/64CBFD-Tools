"""Equality branch operand order has identical architectural effects for all values."""
from tools.tests.game_actor_water_script_flags_15103430_match_qualify import *
def prove(raw,truth):
    assert len(raw)==len(truth)==149 and normalized(raw)==truth
    details=[]
    for i in(25,127):
        a,b=raw[i],truth[i];assert a>>26==b>>26==5 and a&65535==b&65535
        assert(a>>21&31,a>>16&31)==(b>>16&31,b>>21&31)==(2,3)
        assert raw[i+1]==truth[i+1]and not any(4*i in payload(p,FN)[1]for p in(RAW,O/'original-v12.o'))
        details.append(dict(word=i,opcode='BNE',same_target=True,unconditional_delay=True,read_set=[2,3],write_set=[],predicate='x != y iff y != x for every 32-bit x,y'))
    return details
def main():
    dest=O/'proof-v14.json';assert not dest.exists();raw=tuple(bound_blob(*payload(RAW,FN),SYMBOLS));truth=struct.unpack('>149I',(O/'original-target.bin').read_bytes());details=prove(raw,truth);controls=0
    for i in(25,127):
        for bit in(1,16,26):
            bad=list(raw);bad[i]^=1<<bit
            try:prove(tuple(bad),truth)
            except AssertionError:controls+=1
            else:raise AssertionError('Ineffective branch proof control')
    row=dict(passed=True,all149_words_derived=True,branches=details,all_memory_register_FP_stack_and_ABI_effects_identical=True,arbitrary_register_values_and_provider_effects=True,raw_original_literal_execution_state_equal=True,effective_controls=controls,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
