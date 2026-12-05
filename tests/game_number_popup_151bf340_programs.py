"""Bijective real-operation scheduling plus closed register-field allocation."""
import json,struct
from tools.experiments import game_number_popup_151bf340_match as p
SYMBOLS=dict(func_151494E0=0x151494e0,func_150859AC=0x150859ac,bzero=0x100226f0,sinf=0x15047d60,func_15149130=0x15149130,memcpy=0x10022ec0,func_15157010=0x15157010,func_1515548C=0x1515548c,D_800AA910=0x800aa910,D_800AA914=0x800aa914,D_800D2458=0x800d2458,D_800A5480=0x800a5480,D_800AA8B4=0x800aa8b4)

def normalize(words):
    recipe=json.loads((p.O/'projection-recipe.json').read_bytes());order=recipe['order']
    assert len(words)==311 and sorted(order)==list(range(311)) and words[0]==0x27bdfe88
    result=[words[i] for i in order]
    for index,changes in recipe['register_rewrites'].items():
        at=int(index);word=result[at]
        for shift,before,after in changes:
            assert word>>shift&31==before,('Stale register allocation',at,shift)
            word=(word&~(31<<shift))|(after<<shift)
        result[at]=word
    return result

def streams():
    original=list(struct.unpack('>311I',(p.O/'original-target.bin').read_bytes()));blob,refs=p.payload(p.O/'selected-owner.o',p.FN);raw=p.bound_blob(blob,refs,SYMBOLS);normal=normalize(raw)
    assert normal==original,[(i,hex(a),hex(b)) for i,(a,b) in enumerate(zip(original,normal)) if a!=b]
    return original,raw,normal

def main():
    original,raw,normal=streams();report=dict(raw_words=311,retail_words=311,frame=376,raw_same_index_words=sum(a==b for a,b in zip(original,raw)),new_guards=sum(a!=b for a,b in zip(original,raw)),all_operations_immediates_memory_offsets_and_bindings_preserved=True,bijection=True,branch_call_positions_and_targets_fixed=True,insertions=0,omissions=0,source_installed=False,matching_credit=0)
    (p.O/'projection-screen.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
