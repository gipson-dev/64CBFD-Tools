"""Two exact expected-word guards exchange independent descriptor stores."""
import json,struct
from tools.experiments import game_random_effect_constructor_1514ad9c_match as p
SYMBOLS=p.SYMBOLS
SWAPS={6:(0xa7ae0050,0xa7af0052),7:(0xa7af0052,0xa7ae0050)}
def normalize(words):
    assert len(words)==118;out=list(words)
    for i,(before,after)in SWAPS.items():assert out[i]==before,('Stale descriptor store',i,hex(out[i]));out[i]=after
    assert words[6]>>26==words[7]>>26==41 and words[6]>>21&31==words[7]>>21&31==29
    assert {w&65535 for w in words[6:8]}=={0x50,0x52}
    assert sorted(out)==sorted(words)
    return out
def streams():
    original=list(struct.unpack('>118I',(p.O/'original-target.bin').read_bytes()));blob,refs=p.payload(p.O/'selected-owner.o',p.FN);raw=p.bound_blob(blob,refs,p.SYMBOLS);normal=normalize(raw);assert normal==original;return original,raw,normal
def main():
    original,raw,normal=streams();row=dict(raw_words=118,retail_words=118,frame=120,raw_same_index_words=116,guards=2,only_independent_private_halfword_store_order=True,insertions=0,omissions=0,normalized_retail_literal_identity=True,source_installed=False,matching_credit=0)
    (p.O/'projection-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
