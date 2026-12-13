"""Fresh aligned-ROM reference census; computed dispatch remains bounded."""
from tools.experiments.game_segment_emitter_150b6110_match import *
from array import array
def main():
    dest=O/'inventory-v55.json';assert not dest.exists();rom=(R/'conker/conker.us.bin').read_bytes();words=array('I');words.frombytes(rom)
    if sys.byteorder=='little':words.byteswap()
    entry=0x150B6110;jal=0x0C000000|((entry>>2)&0x3ffffff);jump=0x08000000|((entry>>2)&0x3ffffff);direct=[];tails=[];pointers=[]
    for i,w in enumerate(words):
        if w==jal:direct.append(hex(4*i))
        elif w==jump:tails.append(hex(4*i))
        elif w==entry:pointers.append(hex(4*i))
    assert direct==tails==[]and pointers==['0x22f0c0']
    prep=json.loads((O/'preparation-v3.json').read_bytes());assert prep['bounded_high_low_materialization_candidates']==[]and prep['aligned_pointer_literals']==pointers
    assert hashlib.sha256(rom).hexdigest()==json.loads((B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin']
    assert json.loads((O/'callers-literal-v46b.json').read_bytes())['passed']
    row=dict(passed=True,full_aligned_ROM_direct_tail_and_pointer_census_fresh=True,direct_JAL=direct,tail_J=tails,pointer_literals=pointers,original_registry_slot70_and_original45_word_dispatcher_qualified=True,prior_bounded17_word_high_low_materialization_scan_reused_under_identical_complete_ROM_hash=True,arbitrary_computed_dispatch_and_unrelated_selectors_not_claimed=True,proper_API='void(struct260 *)',source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row))
if __name__=='__main__':main()
