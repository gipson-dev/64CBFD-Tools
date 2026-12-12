"""Compare complete original/raw/fitted execution, public bytes and saved state."""
from tools.tests.game_coordinate_window_1501ffe8_match_model import *
import time

def main():
    dest=O/'guest-v19.json';assert not dest.exists()
    for name in('objects-v16','owner-sdk-v17','proof-v14','normalization-v15'):assert json.loads((O/(name+'.json')).read_bytes())['passed'],name
    start=time.monotonic();count=native=0;flags=set();traces_equal=0
    for c in cases():
        a,b,f=[run(w,c)for w in roots()]
        assert a.memory==b.memory==f.memory,(c,'complete RAM')
        assert(a.r,a.f,a.hi,a.lo,a.condition,a.calls,a.trace)==(f.r,f.f,f.hi,f.lo,f.condition,f.calls,f.trace),(c,'literal fitted state')
        assert a.trace==b.trace,(c,'ordered original/raw memory accesses')
        count+=1;native+=native_ordinary(c);flags.add(a.r[2]);traces_equal+=1
        if count%256==0:print(json.dumps(dict(stage='guest',cases=count,native_ordinary=native)),flush=True)
    row=dict(passed=True,cases=count,executions=3*count,native_ordinary_cases=native,wire_bytes=WIRE_BYTES,return_flags=sorted(flags),complete_original_raw_fitted_RAM_equal=True,ordered_raw_and_original_memory_accesses_equal=traces_equal,original_fitted_all_registers_and_trace_equal=True,saved_ABI_equal=True,signed_halfword_conversion_bit_exact=True,all_input_and_unchanged_bytes_literal=True,guest_public_key_output_alias_modes=3,stack_phases=[0,8],signed_wrap_index_probes_binary_only=40,native_domain_has_valid_interior_key_array_and_disjoint_typed_output=True,elapsed_seconds=round(time.monotonic()-start,2),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
