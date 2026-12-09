"""Full original interfaces, copy extents, source objects and retained neighbors."""
from tools.experiments.game_owner_ray_150efec8_match import *
import re

def main():
    dest=O/'interfaces-v26.json';assert not dest.exists();inventory=json.loads((O/'inventory-v3.json').read_bytes());elf=(B/'conker/build/conker.us.elf').read_bytes();providers={}
    for name,row in inventory['providers'].items():
        blob=(O/(name+'-original-v3.bin')).read_bytes();at=elf_slot_offset(elf,int(row['address'],16),len(blob))
        assert elf[at:at+len(blob)]==blob and sha(O/(name+'-original-v3.bin'))==row['SHA256'];providers[name]=dict(row)
    # This original downstream consumer copies all 0x58 descriptor bytes.
    text=(O/'allocator-original-v26.s').read_text()
    rows=re.findall(r'/\* ([0-9A-F]{6}) ([0-9A-F]{8}) ([0-9A-F]{8}) \*/',text);assert len(rows)==114
    rom=(C/'conker.us.bin').read_bytes();blob=b''.join(bytes.fromhex(w) for _,_,w in rows);at=int(rows[0][0],16)
    assert rom[at:at+len(blob)]==blob;words=struct.unpack('>114I',blob)
    assert words[42:44]==(0x0c008bb0,0x24060058)
    q=O/'func_1513D2F0-original-v26.bin'
    if q.exists():assert q.read_bytes()==blob
    else:q.write_bytes(blob)
    providers['func_1513D2F0']=dict(address='0x1513d2f0',words=114,SHA256=sha(q),original_ROM_exact=True,descriptor_copy_bytes=88,current_ELF_byte_match_not_required_or_claimed=True)
    raw=O/'candidate-v17-owner.o';baseline=O/'baseline-v2-owner.o'
    assert same_functions(baseline,raw,excluded=(FN,))==43 and normalized_pools(baseline)==normalized_pools(raw)
    for n in('normalization-v18','transfer-v19','guest-v20','native-v21','connected-v22','callers-v24'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    source=(O/'candidate-v17.c').read_text();assert 'u8 reserved4C[12];' in source and 'parameters.ownerLink.identity = owner[0x3B];' in source
    assert source.index('parameters.ownerLink.identity = owner[0x3B];')<source.index('descriptor.preset = D_8008FD00();')
    result=dict(passed=True,complete_provider_bodies=providers,forty_three_raw_neighbors_and_all_pools_fixed=True,
        source108_descriptor88_owner12_and_offsets_native_checked=True,eight_incoming_arguments_and_full_pointer_return_checked=True,
        original_259_word_caller_pointer_store_and_null_paths_checked=True,original_53_word_factory_and_11_word_memcpy_executed=True,
        downstream_original_114_word_allocator_descriptor_copy_extent_proven=True,source_and_descriptor_full_actual_objects_no_C_overread=True,
        owner_snapshot_in_source_tail_is_copied_again_after_factory=True,indeterminate_descriptor_source_and_link_padding_not_portable_byte_values=True,
        private_addresses_not_retained_by_provider_contract=True,raw_fault_equivalence_not_claimed=True,contracts_not_transitive_gameplay_acceptance=True,
        source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='complete_provider_bodies'}),flush=True)
if __name__=='__main__':main()
