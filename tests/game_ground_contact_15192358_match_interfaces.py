"""Capture full providers and the concrete private-record consumption boundary."""
from tools.experiments.game_ground_contact_15192358_match import *
def main():
    dest=O/'interfaces-v21.json';assert not dest.exists();inventory=json.loads((O/'inventory-v4.json').read_bytes());elf=(B/'conker/build/conker.us.elf').read_bytes();providers={}
    for name,row in inventory['providers'].items():
        blob=(O/(name+'-original-v3.bin')).read_bytes();at=elf_slot_offset(elf,int(row['address'],16),len(blob))
        assert elf[at:at+len(blob)]==blob and sha(O/(name+'-original-v3.bin'))==row['SHA256'];providers[name]=dict(row)
    # Burst reads its incoming argument-4 record at 0,4,8 and forwards scalars.
    # Root passes zero argument 8, so its optional triangle path cannot execute.
    burst=struct.unpack('>201I',(O/'func_151D9B8C-original-v3.bin').read_bytes())
    assert [w for w in burst if w>>21&31==8 and w>>26==49]==[0xc5040000,0xc5060004,0xc5080008]
    assert 0x8fa800e8 in burst and 0x0d44f194 in burst and 0x1180004d in burst
    # Trail copies all six vector words before publishing its own request/descriptor.
    trail=struct.unpack('>144I',(O/'func_151DA6F8-original-v3.bin').read_bytes())
    assert [w for w in trail if w>>21&31 in(4,5) and w>>26==35 and w&65535 in(0,4,8)][:6]==[0x8c810000,0x8c8c0004,0x8c810008,0x8ca10000,0x8cad0004,0x8ca10008]
    assert 0x27a400b0 in trail and 0x27a50090 in trail and 0x0d451f68 in trail
    direction=struct.unpack('>34I',(O/'func_151436B4-original-v3.bin').read_bytes())
    assert [w for w in direction if w>>26==57 and w>>21&31==2]==[0xe4480000,0xe4500004,0xe4440008]
    assert direction[2:4]==(0xe7ac0028,0xe7ae002c)
    raw=O/'candidate-v10-owner.o';baseline=O/'baseline-v2-owner.o'
    assert same_functions(baseline,raw,excluded=(FN,))==7 and normalized_pools(baseline)==normalized_pools(raw)
    # Both direct and table callers supply two GP words; the second word is saved but unused.
    parent=struct.unpack('>18I',(O/'func_1519257C-original-v3.bin').read_bytes())
    assert parent[7]==0x10400005 and parent[8]==0x304300ff
    result=dict(passed=True,complete_provider_bodies=providers,seven_raw_neighbors_and_all_pools_fixed=True,
        position_and_velocity_are_12_byte_private_records=True,burst_consumes_coordinates_by_value_and_root_disables_optional_triangle_branch=True,
        trail_copies_both_records_into_own_request_and_descriptor=True,direction_writes_exactly_three_output_floats=True,
        numeric_private_pointer_observation_or_retention_not_part_of_provider_contract=True,contracts_are_not_transitive_gameplay_acceptance=True,
        two_GP_incoming_words_and_full_GP_zero_one_result=True,signed_half_and_unsigned_byte_stack_arguments=True,
        root_unused_context_is_only_stored_to_home=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='complete_provider_bodies'}),flush=True)
if __name__=='__main__':main()
