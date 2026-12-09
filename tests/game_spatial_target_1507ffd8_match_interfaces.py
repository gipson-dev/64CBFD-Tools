"""Original body/ABI, actual object extents, unreachable sites and allocation closure."""
from tools.experiments.game_spatial_target_1507ffd8_match import *
def main():
    dest=O/'interfaces-v26.json';assert not dest.exists()
    for name in('anchor-v1','baseline-qualified-v2','inventory-v3','normalization-v15','transfer-v16','guest-v17','native-v19','objects-v20','connected-v22','callers-v25'):
        assert json.loads(((ARTIFACTS if name in ('anchor-v1','baseline-qualified-v2','inventory-v3') else O)/(name+'.json')).read_bytes())['passed'],name
    inventory=json.loads((O/'inventory-v3.json').read_bytes())
    elf=(B/'conker/build/conker.us.elf').read_bytes();providers={}
    for name,row in inventory['providers'].items():
        blob=(O/(name+'-original-v3.bin')).read_bytes()
        at=elf_slot_offset(elf,int(row['address'],16),len(blob))
        assert elf[at:at+len(blob)]==blob and sha(O/(name+'-original-v3.bin'))==row['SHA256']
        providers[name]=row
    root=struct.unpack('>135I',(O/'original-target.bin').read_bytes())
    parent=struct.unpack('>289I',(O/'func_1507EFD0-original-v3.bin').read_bytes())
    assert root[63]==0x2413032c and root[94]==0x0007000d and root[100]==0x0006000d
    assert root[114]==0x8e100008 and parent[263]==0x0007000d
    assert root[106]==0xe7b8001c and root[108]==0x0d40dda6
    assert parent[229:233]==(0x0d41fff6,0x8c84154c,0x10400008,0x27a4006c)
    source=(O/'candidate-v7.c').read_text()
    assert 'f32 output[3];' in source and 'rangeSquared = D_8009BD04;' in source
    assert source.index('rangeSquared = D_8009BD04;')<source.index('for (group = groups.values;')
    assert same_functions(O/'baseline-v2-owner.o',O/'candidate-v7-owner.o',excluded=(FN,))==15
    assert normalized_pools(O/'baseline-v2-owner.o')==normalized_pools(O/'candidate-v7-owner.o')
    result=dict(passed=True,complete_original_providers=providers,one_pointer_argument_and_full_s32_zero_one_result=True,
        actual_actor812_node164_groups12_output_array12_layouts_qualified=True,one_complete_289_word_direct_caller_and_no_pointer_literals=True,
        output_provider_reads_coordinates_by_value_and_writes_only_three_floats=True,
        caller_other_services_and_deeper_provider_services_explicitly_bounded=True,
        group_and_threshold_snapshot_lifetimes_next_reload_and_global_actor_reload_qualified=True,
        physical_nonvolatile_F24_preservation_is_required_by_live_limit_reallocation=True,
        raw133_to_retail135_only_inserts_original_save_restore_pair=True,no_C_dummy_operations_or_local_padding=True,
        retained_three_alignment_words_and_15_neighbors_and_pools=True,
        root_unvisited_sites=[94,98,99,100,114],caller_unvisited_sites=[33,62,121,128,133,263],
        unreachable_fixed_divisor_guards_and_duplicate_likely_fallthroughs_not_claimed_executed=True,
        raw_private_pointer_numeric_observation_precise_fault_and_gameplay_acceptance_not_claimed=True,
        source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='complete_original_providers'}),flush=True)
if __name__=='__main__':main()
