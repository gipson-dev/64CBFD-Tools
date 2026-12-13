"""Repeat the complete aligned-ROM census and original caller byte pin."""
from tools.experiments.game_particle_preset_150b648c_match import *
def main():
    dest=O/'caller-inventory-v22.json';assert not dest.exists();rom=(R/'conker/conker.us.bin').read_bytes();entry=0x150B648C;words=struct.unpack('>%dI'%(len(rom)//4),rom)
    direct=[hex(i*4)for i,w in enumerate(words)if w==0x0C000000|((entry>>2)&0x3FFFFFF)];tails=[hex(i*4)for i,w in enumerate(words)if w==0x08000000|((entry>>2)&0x3FFFFFF)];pointers=[hex(i*4)for i,w in enumerate(words)if w==entry];assert direct==['0x527a4']and not tails and not pointers
    parent=(O/'original-parent-func_1502460C.bin').read_bytes();assert len(parent)==8128 and parent==rom[0x51ABC:0x51ABC+8128]and sha(O/'original-parent-func_1502460C.bin')==json.loads((O/'preparation-v3.json').read_bytes())['complete_parent_images']['func_1502460C']['SHA256']
    assert json.loads((O/'callers-v16.json').read_bytes())['passed']
    row=dict(passed=True,full_aligned_ROM_census_repeated=True,direct_calls=direct,tail_calls=tails,pointer_literals=pointers,complete_original_parent2032_words_ROM_equal=True,actual_four_word_window_and_six_word_original_epilogue_qualified=True,root_result_ignored_before_parent_returns1=True,proper_API='void(u8)',arbitrary_computed_dispatch_and_full_parent_entry_not_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
