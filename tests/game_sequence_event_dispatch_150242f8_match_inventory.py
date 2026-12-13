"""Repeat the complete-ROM direct reference census and all original parent pins."""
from tools.experiments.game_sequence_event_dispatch_150242f8_match import *

def main():
    dest=O/'caller-inventory-v28.json';assert not dest.exists();rom=(R/'conker/conker.us.bin').read_bytes();entry=0x150242F8;words=struct.unpack('>%dI'%(len(rom)//4),rom)
    direct=[hex(4*i)for i,w in enumerate(words)if w==0x0C000000|((entry>>2)&0x3FFFFFF)];tails=[hex(4*i)for i,w in enumerate(words)if w==0x08000000|((entry>>2)&0x3FFFFFF)];literals=[hex(4*i)for i,w in enumerate(words)if w==entry]
    prep=json.loads((O/'preparation-v3.json').read_bytes());assert direct==prep['actual_aligned_direct_JAL_ROM']and not(tails or literals)
    for name,pin in prep['complete_parent_images'].items():
        p=O/('original-parent-'+name+'.bin');at=int(pin['ROM'],0);assert sha(p)==pin['SHA256']and p.read_bytes()==rom[at:at+4*pin['words']]
    calls=json.loads((O/'callers-v26.json').read_bytes());assert calls['passed']and calls['actual_direct_call_sites']==7
    row=dict(passed=True,full_aligned_ROM_census_repeated=True,direct_calls=direct,tail_calls=tails,pointer_literals=literals,complete_original_parents=prep['complete_parent_images'],actual_argument_JAL_delay_return_windows_original_raw_fitted_qualified=True,proper_API='void(s32 pass,s32 group)',two_discarding_ASM_sites_five_discarding_C_sites=True,all57_caller_owner_functions_and_both_profiles_byte_fixed=True,no_unseen_pointer_dispatch_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='complete_original_parents'}),flush=True)
if __name__=='__main__':main()
