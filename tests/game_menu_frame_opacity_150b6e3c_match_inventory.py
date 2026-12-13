"""Repeat the full-ROM root census and every original indirect parent pin."""
from tools.experiments.game_menu_frame_opacity_150b6e3c_match import *

def main():
    dest=O/'caller-inventory-v22.json';assert not dest.exists();rom=(R/'conker/conker.us.bin').read_bytes();entry=0x150B6E3C;words=struct.unpack('>%dI'%(len(rom)//4),rom)
    direct=[hex(4*i)for i,w in enumerate(words)if w==0x0C000000|((entry>>2)&0x3FFFFFF)];tails=[hex(4*i)for i,w in enumerate(words)if w==0x08000000|((entry>>2)&0x3FFFFFF)];literals=[hex(4*i)for i,w in enumerate(words)if w==entry]
    assert not direct and not tails and literals==['0x2314f4'];interface=json.loads((O/'interface-v11.json').read_bytes());calls=json.loads((O/'callers-v19.json').read_bytes());assert calls['passed']
    for name,pin in interface['all_four_complete_indirect_parents'].items():
        p=O/('original-parent-'+name+'.bin');at=int(pin['ROM'],0);assert sha(p)==pin['SHA256']and p.read_bytes()==rom[at:at+4*pin['words']]
    assert rom[0x2314E0:0x23150C]==(O/'original-registry-v11.bin').read_bytes()
    row=dict(passed=True,full_aligned_ROM_census_repeated=True,direct_calls=direct,tail_calls=tails,pointer_literals=literals,actual_registry='D_8008CA20[5]',actual_indirect_argument_JALR_delay_return_windows_original_raw_fitted_qualified=True,proper_API='void(void *)',four_complete_parent_images_and_actual_windows_pinned=True,no_unseen_arbitrary_pointer_dispatch_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
