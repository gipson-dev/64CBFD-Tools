"""Repeat the literal full-ROM caller census and protected input relationships."""
from tools.experiments.game_actor_channel_apply_1502178c_match import *
def main():
    dest=O/'caller-inventory-v50.json';assert not dest.exists();rom=(R/'conker/conker.us.bin').read_bytes();jal=0x0D4085E3
    sites=[hex(4*i)for i,(w,)in enumerate(struct.iter_unpack('>I',rom))if w==jal];literals=[hex(4*i)for i,(w,)in enumerate(struct.iter_unpack('>I',rom))if w==0x1502178C]
    prep=json.loads((O/'preparation-v3.json').read_bytes());assert sites==prep['actual_aligned_direct_JAL_ROM']and not literals and len(sites)==13
    parents=[]
    for name,pin in prep['complete_parent_images'].items():
        p=O/('original-parent-'+name+'.bin');data=p.read_bytes();at=int(pin['ROM'],0);assert data==rom[at:at+len(data)]and sha(p)==pin['SHA256'];parents.append(dict(parent=name,words=pin['words'],frame=pin['frame'],SHA256=pin['SHA256']))
    assert len(parents)==12
    elf=(B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(elf,0x80096A00,16);assert elf[at:at+16]==bytes.fromhex('c61c3c00c61c40003c23d70a43360b61')
    assert SYMBOLS['D_7FFFC000']==0x7FFFC000 and SYMBOLS['D_800C363A']==SYMBOLS['D_800C3638']+2
    extra=prep['supplemental_original_ASM_inputs'];assert all(sha(B/n)==d for n,d in extra.items())
    row=dict(passed=True,full_aligned_ROM_census_repeated=True,actual_direct_call_sites=sites,aligned_pointer_literals=literals,complete_original_parents=parents,protected_literal_words_exact=['C61C3C00','C61C4000','3C23D70A','43360B61'],synthetic_D7FFFC000_fixed_integer=True,actual_busy_and_count_offset_two=True,supplemental_original_inputs=extra,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='complete_original_parents'}),flush=True)
if __name__=='__main__':main()
