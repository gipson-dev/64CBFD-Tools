"""Checked nonempty-operation bijection and one redundant no-op omission."""
import json,struct
from tools.experiments import game_effect_constructor_151be850_match as p
SYMBOLS=p.SYMBOLS

def normalize(words):
    recipe=json.loads((p.O/'projection-recipe.json').read_bytes());order=recipe['order']
    assert len(words)==181 and sorted(order)==[i for i in range(181)if i!=33]and words[33]==0 and words[0]==0x27bdff38
    result=[words[i]for i in order]
    for i,changes in recipe['register_rewrites'].items():
        at=int(i);word=result[at]
        for shift,before,after in changes:
            assert word>>shift&31==before,('Stale register role',at,shift)
            word=word&~(31<<shift)|after<<shift
        result[at]=word
    for i,(before,after)in recipe['branch_displacements'].items():
        at=int(i);assert result[at]&65535==before and result[at]>>26 in(4,5,6,7,20,21)
        result[at]=result[at]&~65535|after
    return result

def streams():
    original=list(struct.unpack('>180I',(p.O/'original-target.bin').read_bytes()));blob,refs=p.payload(p.O/'selected-owner.o',p.FN);raw=p.bound_blob(blob,refs,SYMBOLS);normal=normalize(raw)
    assert normal==original,[(i,hex(a),hex(b))for i,(a,b)in enumerate(zip(original,normal))if a!=b]
    return original,raw,normal

def main():
    original,raw,normal=streams();r=json.loads((p.O/'projection-recipe.json').read_bytes())
    report=dict(raw_words=181,retail_words=180,frame=200,raw_same_index_words=sum(a==b for a,b in zip(original,raw)),raw_byte_exact=False,all_nonempty_operations_immediates_memory_offsets_bindings_preserved=True,nonempty_operation_bijection=True,omitted_empty_word_index=33,retail_normalized_literal_identity=True,register_rewrites=len(r['register_rewrites']),branch_displacement_rewrites=len(r['branch_displacements']),insertions=0,omissions=1,source_installed=False,matching_credit=0)
    (p.O/'projection-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
