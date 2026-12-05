"""Four exact expected-word guards for commutative multiply operand order."""
import json,struct
from tools.experiments import game_actor_random_target_1514bc08_match as p
SYMBOLS=p.SYMBOLS
SWAPS={27:(0x46003202,0x46060202),64:(0x46009102,0x46120102),72:(0x46005402,0x460a0402),104:(0x46003202,0x46060202)}
def normalize(words):
    assert len(words)==126;out=list(words)
    for i,(before,after)in SWAPS.items():
        assert out[i]==before,('Stale multiply operand word',i,hex(out[i]))
        assert before>>26==after>>26==17 and before>>21&31==after>>21&31==16 and before&63==after&63==2
        assert before>>6&31==after>>6&31 and(before>>11&31,before>>16&31)==(after>>16&31,after>>11&31)
        out[i]=after
    return out
def streams():
    original=list(struct.unpack('>126I',(p.O/'original-target.bin').read_bytes()));blob,refs=p.payload(p.O/'selected-owner.o',p.FN);raw=p.bound_blob(blob,refs,SYMBOLS);normal=normalize(raw);assert normal==original
    return original,raw,normal
def main():
    original,raw,normal=streams();row=dict(raw_words=126,retail_words=126,frame=32,raw_same_index_words=122,guards=4,only_commutative_floating_multiply_operand_order=True,all_other_words_and_bindings_fixed=True,insertions=0,omissions=0,raw_NaN_payload_choice_not_a_portable_C_guarantee=True,normalized_retail_literal_identity=True,source_installed=False,matching_credit=0)
    (p.O/'projection-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
