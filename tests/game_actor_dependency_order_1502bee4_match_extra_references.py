"""Supplement the direct census with bounded original high/low address pairs."""
from tools.experiments.game_actor_dependency_order_1502bee4_match import *
def main():
    dest=O/'extra-references-v22b.json';assert not dest.exists();rom=(R/'conker/conker.us.bin').read_bytes();words=struct.unpack('>%dI'%(len(rom)//4),rom);hits=[]
    for i,w in enumerate(words):
        if w>>26!=15 or w&65535 not in(0x1502,0x1503):continue
        reg=w>>16&31
        for j in range(i+1,min(i+17,len(words))):
            v=words[j]
            if v>>26 in(9,13)and v>>21&31==reg and v&65535==0xBEE4 and w&65535==(0x1503 if v>>26==9 else 0x1502):hits.append(dict(LUI_ROM=hex(4*i),low_ROM=hex(4*j),register=reg))
    row=dict(passed=not hits,original_ROM_SHA256=hashlib.sha256(rom).hexdigest(),original_ROM_equal_frozen=True,bounded_following_words=16,HI_LO_materialization_candidates=hits,aligned_JAL_and_tail_and_literal_census_explicitly_reused='caller-inventory-v22.json',all_arbitrary_computed_pointers_not_claimed=True,source_installed=False,new_matching_credit=0)
    assert hashlib.sha256(rom).hexdigest()==json.loads((B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin'];dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True);assert not hits,('Inspect possible indirect references before adoption',hits)
if __name__=='__main__':main()
