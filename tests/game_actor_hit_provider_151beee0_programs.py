"""Ten disjoint private stores and one proven-equal pointer-register choice."""
import json,struct
from tools.experiments import game_actor_hit_provider_151beee0_match as p
SYMBOLS=p.SYMBOLS

def normalize(words):
    recipe=json.loads((p.O/'projection-recipe.json').read_bytes());order=recipe['order']
    assert len(words)==122 and sorted(order)==list(range(122)) and words[0]==0x27bdff38
    result=[words[i]for i in order]
    assert result[106]==0x24510090
    result[106]=0x26710090
    return result

def streams():
    original=list(struct.unpack('>122I',(p.O/'original-target.bin').read_bytes()))
    blob,refs=p.payload(p.O/'selected-owner.o',p.FN);raw=p.bound_blob(blob,refs,SYMBOLS);normal=normalize(raw)
    assert normal==original
    return original,raw,normal

def main():
    original,raw,normal=streams();recipe=json.loads((p.O/'projection-recipe.json').read_bytes())
    assert len({raw[i]&65535 for i in range(28,38)})==10
    assert all(raw[i]>>26==57 and raw[i]>>21&31==29 for i in range(28,38))
    assert raw[103:107]==[0x1040000a,0x00409825,0x00008025,0x24510090]
    row=dict(raw_words=122,retail_words=122,frame=200,raw_same_index_words=111,new_guards=11,disjoint_private_store_permutation_words=10,closed_equal_pointer_register_words=1,all_operations_immediates_memory_offsets_and_bindings_preserved=True,bijection=True,branch_call_positions_and_targets_fixed=True,insertions=0,omissions=0,stack_homes=[68,192],source_installed=False,matching_credit=0)
    (p.O/'projection-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
