"""Repeat full-ROM caller census, actual literal and complete setter pins."""
from tools.experiments.game_path_coordinate_transform_15022ba4_match import *
def main():
    dest=O/'caller-inventory-v35.json';assert not dest.exists();rom=(R/'conker/conker.us.bin').read_bytes();jal=0x0D408AE9;sites=[hex(4*i)for i,(w,)in enumerate(struct.iter_unpack('>I',rom))if w==jal];literals=[hex(4*i)for i,(w,)in enumerate(struct.iter_unpack('>I',rom))if w==0x15022BA4];prep=json.loads((O/'preparation-v3.json').read_bytes());assert sites==prep['actual_aligned_direct_JAL_ROM']and not literals and len(sites)==1
    parents=[]
    for name,pin in prep['complete_parent_images'].items():
        p=O/('original-parent-'+name+'.bin');data=p.read_bytes();at=int(pin['ROM'],0);assert data==rom[at:at+len(data)]and sha(p)==pin['SHA256'];parents.append(dict(parent=name,words=pin['words'],frame=pin['frame'],SHA256=pin['SHA256']))
    elf=(B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(elf,0x80096A18,4);assert elf[at:at+4]==bytes.fromhex('3c8efa35');setter=(O/'original-origin-setter.bin').read_bytes();assert len(setter)==88 and setter==rom[0x4F640:0x4F698]and setter==elf[elf_slot_offset(elf,0x15022190,88):][:88]
    row=dict(passed=True,full_aligned_ROM_census_repeated=True,actual_direct_call_sites=sites,aligned_pointer_literals=literals,complete_original_parents=parents,protected_literal_words_exact=['3C8EFA35'],actual_origin_setter22_words_ROM_ELF_equal=True,actual_global_offsets_within_shared_bank_preserved=True,supplemental_original_inputs=prep['supplemental_original_ASM_inputs'],source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='complete_original_parents'}),flush=True)
if __name__=='__main__':main()
