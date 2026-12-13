from tools.experiments.game_sequence_apply_15020ec4_match import *
def main():
    dest=O/'caller-inventory-v27.json';assert not dest.exists();rom=(R/'conker/conker.us.bin').read_bytes();jal=0x0D4083B1
    sites=[hex(4*i)for i,(w,)in enumerate(struct.iter_unpack('>I',rom))if w==jal];literals=[hex(4*i)for i,(w,)in enumerate(struct.iter_unpack('>I',rom))if w==0x15020EC4]
    assert sites==['0x46698','0x4af1c','0x4b330','0x4b870']and not literals
    prep=json.loads((O/'preparation-v2.json').read_bytes());parents=[]
    for name,pin in prep['parent_images'].items():
        data=(O/('original-parent-'+name+'.bin')).read_bytes();at=int(pin['ROM'],0);assert data==rom[at:at+len(data)]and sha(O/('original-parent-'+name+'.bin'))==pin['SHA256'];parents.append(dict(parent=name,words=pin['words'],frame=pin['frame'],SHA256=pin['SHA256']))
    elf=(B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(elf,0x800969F0,16);assert elf[at:at+16]==bytes.fromhex('c61c3c00'+'3c23d70a'*3)
    aliases={n:SYMBOLS[n]for n in('D_800C3600','D_800C3620','D_800C3624','D_800C3628','D_800C3638','D_800C363A')};assert all(v==0x800C3600+int(n[6:],16)-0x3600 for n,v in aliases.items())
    row=dict(passed=True,full_aligned_ROM_census_repeated=True,actual_direct_call_sites=sites,aligned_pointer_literals=literals,complete_original_parents=parents,protected_literal_words_exact=['C61C3C00','3C23D70A','3C23D70A','3C23D70A'],actual_ELF_packet_focus_gate_and_count_aliases=aliases,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
