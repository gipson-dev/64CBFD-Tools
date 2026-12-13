"""Bounded high/low materializations supplement the direct-call census."""
from tools.experiments.game_white_view_overlay_15172f70_match import *
def main():
    dest=O/'extra-references-v22b.json';assert not dest.exists();rom=(R/'conker/conker.us.bin').read_bytes();words=struct.unpack('>%dI'%(len(rom)//4),rom);entry=0x15172F70;hits=[]
    for i,w in enumerate(words):
        if w>>26!=15 or w&65535 not in(entry>>16,((entry+0x8000)>>16)&65535):continue
        reg=w>>16&31
        for j in range(i+1,min(i+17,len(words))):
            v=words[j];op=v>>26
            if op not in(9,13)or v>>21&31!=reg:continue
            lo=v&65535;value=(((w&65535)<<16)+((lo^32768)-32768))&0xFFFFFFFF if op==9 else((w&65535)<<16)|lo
            if value==entry:hits.append(dict(LUI_ROM=hex(4*i),low_ROM=hex(4*j),register=reg))
    assert not hits and hashlib.sha256(rom).hexdigest()==json.loads((B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin']
    row=dict(passed=True,original_ROM_equal_frozen=True,bounded_following_words=16,HI_LO_materialization_candidates=hits,aligned_JAL_tail_literal_census='caller-inventory-v22.json',all_arbitrary_computed_pointers_not_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
