"""Literal original provider interfaces and the sole caller's ignored return."""
from tools.experiments.game_terrain_scatter_150e42f8_match import *
def main():
    dest=O/'interfaces-v36.json';assert not dest.exists();inventory=json.loads((O/'inventory-v5.json').read_bytes());assert inventory['passed']
    words=lambda n:struct.unpack('>'+str((O/n).stat().st_size//4)+'I',(O/n).read_bytes())
    rng=words('func_150ADA20-original-v5.bin');query=words('func_1510F8D8-original-v5.bin');classify=words('func_1510F8CC-original-v5.bin');emitter=words('func_150E4550-original-v5.bin');parent=words('func_150E4514-original-v5.bin')
    assert len(rng)==18 and rng[-3:]==(0x0004103c,0x03e00008,0x0002103f)
    assert query[:6]==(0x27bdffe8,0xafbf0014,0xafa40018,0xafa5001c,0xafa60020,0xafa70024)
    assert 0xac4d0000 in query and 0x44025000 in query
    assert classify==(0x3082001f,0x03e00008,0)
    assert emitter[:6]==(0x27bdfee8,0xafbf003c,0xe7ac0118,0xe7ae011c,0xafa60120,0xafa70124)
    assert any(w>>26==35 and(w>>21&31)==29 and(w&65535)==0x130 for w in emitter)
    assert parent[9]==0x0d4390be and parent[10:]==(0,0x8fbf0014,0x27bd0018,0x03e00008,0)
    result=dict(passed=True,root_interface='void(s32)',sole_parent_words=15,root_GP2_return_dead_in_parent=True,
        rng_signed_word_return_from_original_MIPSIII=True,query_four_word_arguments_and_word_output_and_signed_height=True,
        classifier_original_literal_unsigned_low_five_bits=True,emitter_mixed_O32_float_float_float_s32_u32_pointer_s32=True,
        emitter_alpha_loaded_as_full_word_not_byte=True,emitter_return_ignored_not_a_transitive_completion_claim=True,
        provider_original_words=[len(rng),len(query),len(classify),len(emitter)],source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
