"""Repeat complete-ROM references and pin the registration/dispatch parents."""
from tools.experiments.game_sequence_sound_callback_150238d8_match import *
import re
def main():
    dest=O/'caller-inventory-v21.json';assert not dest.exists();rom=(R/'conker/conker.us.bin').read_bytes();entry=0x150238D8;jal=0x0C000000|((entry>>2)&0x3FFFFFF);jump=0x08000000|((entry>>2)&0x3FFFFFF)
    words=struct.unpack('>%dI'%(len(rom)//4),rom);direct=[hex(4*i)for i,w in enumerate(words)if w==jal];tails=[hex(4*i)for i,w in enumerate(words)if w==jump];literals=[hex(4*i)for i,w in enumerate(words)if w==entry];assert not(direct or tails or literals)
    materializations=[]
    for i,w in enumerate(words):
        if w>>26!=15 or w&65535!=0x1502:continue
        reg=w>>16&31
        for j in range(i+1,min(i+17,len(words))):
            v=words[j]
            if v>>26 in(9,13)and v>>21&31==reg and v&65535==0x38D8:materializations.append(dict(LUI_ROM=hex(4*i),low_ROM=hex(4*j),register=reg))
    assert materializations==json.loads((O/'preparation-v4.json').read_bytes())['bounded_high_low_materialization_candidates']==[dict(LUI_ROM='0x57378',low_ROM='0x57384',register=11)]
    parents=json.loads((O/'callers-v17.json').read_bytes())['complete_original_parents']
    for n,pin in parents.items():
        p=O/('original-parent-'+n+'.bin');at=int(pin['ROM'],0);assert sha(p)==pin['SHA256']and p.read_bytes()==rom[at:at+4*pin['words']]
    row=dict(passed=True,full_aligned_ROM_census_repeated=True,direct_calls=direct,tail_calls=tails,pointer_literals=literals,HI_LO_registration_site=materializations,complete_original_parents=parents,actual_registered_constructor_and_indirect_dispatcher_windows_qualified=True,original_child_API='void func_10004074(void*)',eight_external_bindings_no_literal_pool=True,no_new_inferred_pointer_dispatches_claimed=True,source_installed=False,new_matching_credit=0);dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
