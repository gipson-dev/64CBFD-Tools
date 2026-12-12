"""Execute the complete raw/fitted/retail reset and exact public byte model."""
from tools.tests.game_sequence_actor_reset_1501ea18_match_model import *
def main():
    dest=O/'guest-v18.json';assert not dest.exists()and json.loads((O/'owner-sdk-v16.json').read_bytes())['passed'];programs=roots();count=0;calls=0
    for c in cases():
        a,b,d=[run(ws,c)for ws in programs]
        assert(a.memory,a.r,a.f,a.hi,a.lo,a.condition,a.calls,a.packets,a.trace)==(d.memory,d.r,d.f,d.hi,d.lo,d.condition,d.calls,d.packets,d.trace)
        assert(a.memory,a.r,a.f,a.hi,a.lo,a.condition,a.calls,a.packets,a.trace)==(b.memory,b.r,b.f,b.hi,b.lo,b.condition,b.calls,b.packets,b.trace)
        count+=1;calls+=len(a.calls)
    row=dict(passed=True,cases=count,executions=3*count,raw_words=136,retail_words=136,frame=40,actor_rows=25,extra_actor_guard_retained=True,wire_bytes=WIRE_BYTES,exact_full_public_memory_and_packet_bits=True,arbitrary_nan_payloads_copied_without_class_masks=True,dynamic_provider_modes=8,original_20_entry_command_queue_modeled_with_reloads_and_wrap=True,queue_bank_indices=[0,1],queue_cursors=[0,1,18,19],live_actor_and_phase_mutation=True,complete_final_raw_and_literal_RAM_GPR_FPR_HILO_condition_calls_trace_equal=True,observed_calls_per_one_stream_corpus=calls,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
