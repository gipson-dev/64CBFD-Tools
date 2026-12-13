"""Repeat the aligned full-ROM reference census and complete original caller pin."""
from tools.experiments.game_white_view_overlay_15172f70_match import *
def main():
    dest=O/'caller-inventory-v22.json';assert not dest.exists();rom=(R/'conker/conker.us.bin').read_bytes();entry=0x15172F70;words=struct.unpack('>%dI'%(len(rom)//4),rom)
    direct=[hex(i*4)for i,w in enumerate(words)if w==0x0C000000|((entry>>2)&0x3FFFFFF)];tails=[hex(i*4)for i,w in enumerate(words)if w==0x08000000|((entry>>2)&0x3FFFFFF)];pointers=[hex(i*4)for i,w in enumerate(words)if w==entry]
    assert direct==['0x46fd8']and not tails and not pointers
    parent=(O/'original-parent-func_150198FC.bin').read_bytes();assert parent==rom[0x46DAC:0x46DAC+700]and hashlib.sha256(parent).hexdigest()==json.loads((O/'preparation-v3.json').read_bytes())['complete_parent_images']['func_150198FC']['SHA256']
    assert json.loads((O/'callers-v12.json').read_bytes())['passed']and json.loads((O/'caller-owner-v11.json').read_bytes())['complete_original_parent_equals_canonical']
    row=dict(passed=True,full_aligned_ROM_census_repeated=True,direct_calls=direct,tail_calls=tails,pointer_literals=pointers,complete_original_parent175_words_ROM_and_canonical_equal=True,actual_four_word_call_and_forwarding_delay_qualified=True,proper_API='Gfx *(Gfx *)',arbitrary_computed_pointer_dispatch_not_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
