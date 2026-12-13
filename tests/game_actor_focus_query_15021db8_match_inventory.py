"""Repeat the literal full-ROM caller census and protected input relationships."""
from tools.experiments.game_actor_focus_query_15021db8_match import *
def main():
    dest=O/'caller-inventory-v27.json';assert not dest.exists();rom=(R/'conker/conker.us.bin').read_bytes();jal=0x0D40876E
    sites=[hex(4*i)for i,(w,)in enumerate(struct.iter_unpack('>I',rom))if w==jal];literals=[hex(4*i)for i,(w,)in enumerate(struct.iter_unpack('>I',rom))if w==0x15021DB8]
    prep=json.loads((O/'preparation-v3.json').read_bytes());assert sites==prep['actual_aligned_direct_JAL_ROM']and not literals and len(sites)==1
    parents=[]
    for name,pin in prep['complete_parent_images'].items():
        p=O/('original-parent-'+name+'.bin');data=p.read_bytes();at=int(pin['ROM'],0);assert data==rom[at:at+len(data)]and sha(p)==pin['SHA256'];parents.append(dict(parent=name,words=pin['words'],frame=pin['frame'],SHA256=pin['SHA256']))
    assert len(parents)==1
    elf=(B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(elf,0x80096A10,4);assert elf[at:at+4]==bytes.fromhex('c7c34f80')
    assert SYMBOLS['D_800C3958']-SYMBOLS['D_800C3688']==0x2D0 and SYMBOLS['D_800C3960']-SYMBOLS['D_800C3688']==0x2D8
    extra=prep['supplemental_original_ASM_inputs'];assert all(sha(B/n)==d for n,d in extra.items())
    row=dict(passed=True,full_aligned_ROM_census_repeated=True,actual_direct_call_sites=sites,aligned_pointer_literals=literals,complete_original_parents=parents,protected_literal_words_exact=['C7C34F80'],actual_three_table_offsets_preserved=True,supplemental_original_inputs=extra,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='complete_original_parents'}),flush=True)
if __name__=='__main__':main()
