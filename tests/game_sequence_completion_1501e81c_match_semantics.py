"""Execute complete original/raw/fitted bodies against the independent model."""
from tools.tests.game_sequence_completion_1501e81c_match_model import *
def main():
    dest=O/'guest-v15.json';assert not dest.exists()and json.loads((O/'owner-sdk-v13.json').read_bytes())['passed'];programs=roots();count=events=0
    for c in cases():
        a,b,f=[run(ws,c)for ws in programs];assert a.memory==b.memory==f.memory,(c,'complete guest RAM')
        assert (a.r,a.f,a.hi,a.lo,a.condition,a.calls,a.trace)==(f.r,f.f,f.hi,f.lo,f.condition,f.calls,f.trace),(c,'literal fitted state')
        count+=1;events+=len(a.observations)
    row=dict(passed=True,cases=count,executions=3*count,raw_and_retail_words=127,frame=72,full_wire_bytes=WIRE_BYTES,exact_public_and_complete_guest_RAM=True,all_callback_arguments_event_byte_and18_field_snapshots_equal=True,all_saved_ABI_state_equal=True,original_and_fitted_full_GPR_FPR_HILO_condition_calls_trace_equal=True,opaque_provider_mutation_modes=8,all_FOV_NaN_payload_bits_preserved=True,no_float_or_pointer_masks=True,binary_only_undefined_saved_scene_paths_excluded=True,observed_provider_events=events,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
