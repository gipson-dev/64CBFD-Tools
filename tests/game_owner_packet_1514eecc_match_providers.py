"""Freeze nested original providers and their real overlapping copy extents."""
from tools.experiments.game_owner_packet_1514eecc_match import *
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
import csv
def main():
    p=O/'providers-v25.json';assert not p.exists();folder=O/'providers-v25';assert not folder.exists();folder.mkdir();rom=(R/'conker/conker.us.bin').read_bytes();image=(B/'conker/build/conker.us.elf').read_bytes();rows={r['function']:r for r in csv.DictReader((B/'conker/retail_layout.us.txt').open())};pack={}
    for name in('func_15189FF0','func_151407D0','func_1513D524','func_1513D2F0','memcpy','func_15160A58','func_1514EC1C'):
        row=rows[name];start,end=int(row['address'],0),int(row['end'],0);delta=0x10000000 if row['section']=='init'else 0x15000000-0x2d4b0;blob=rom[start-delta:end-delta];at=elf_slot_offset(image,start,len(blob));(folder/(name+'.bin')).write_bytes(blob)
        pack[name]=dict(entry=hex(start),words=len(blob)//4,SHA256=hashlib.sha256(blob).hexdigest(),production_literal_retail=image[at:at+len(blob)]==blob)
    assert all(v['production_literal_retail']for v in pack.values()),pack
    vectors={};globals={}
    for a in(0x800a5934,0x800a5940,0x800a594c):
        at=elf_slot_offset(image,a,12);blob=image[at:at+12];(folder/(f'D_{a:08X}'+'.bin')).write_bytes(blob);vectors[hex(a)]=list(struct.unpack('>3I',blob))
    for a in(0x800a5e48,0x800a5e4c,0x800a5e50,0x800a5e54):
        at=elf_slot_offset(image,a,4);globals[hex(a)]=int.from_bytes(image[at:at+4],'big')
    # Literal instructions establish the extents independently of recovered C.
    last=struct.unpack('>41I',(folder/'func_15189FF0.bin').read_bytes());factory=struct.unpack('>53I',(folder/'func_151407D0.bin').read_bytes());base=struct.unpack('>114I',(folder/'func_1513D2F0.bin').read_bytes())
    assert 0x24050080 in last and 0x24060020 in last and 0xa08f0058 in last
    assert 0x8fa60044 in factory and 0x0c008bb0 in factory and 0xac800044 in factory and 0xa08d0059 in factory
    assert 0x24060058 in base
    q=dict(passed=True,providers=pack,vector_words=vectors,global_float_words=globals,source_subtype_byte=88,source_copy_bytes=128,descriptor_copy_bytes=88,runtime_copy_bytes=32,
           source_copy_contains_source92_plus_descriptor_prefix36=True,source_definition_object_bytes=180,full_packet_object_bytes=212,
           final_source_copy_destination_offset=272,final_runtime_copy_destination_offset=368,runtime_copy_overwrites_last32_of_source_copy=True,
           final_output_zero_word_offset=340,final_output_selector_byte_offset=361,descriptor_mode_and_flag_mutation_before_allocation=True,
           final41_factory53_forwarder28_and_memcpy11_selected_for_literal_replay=True,initial71_and_attach49_remain_typed_opaque_in_new_root_replay=True,
           source_installed=False,matching_credit=0)
    p.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
