"""Normalize only the closed, complete source/binding stream to its original slot."""
from tools.experiments.game_staged_coordinate_transition_1511f4d0_match import *
import copy,shutil
from tools.tests.game_staged_coordinate_transition_1511f4d0_proof import certify
SELECTED='candidate-v9-progress-extraction-order'

def original():
    obj=O/'original-qualified-v12.o';b,r=payload(obj,FN);assert struct.pack('>166I',*bound_blob(b,r,SYMBOLS))==(O/'original-target.bin').read_bytes();return obj

def normalize(blob,refs):
    raw=O/(SELECTED+'-make/src/game/generated_142560.c.o.compact');assert(blob,refs)==payload(raw,FN),'Unexpected source/bindings for certified normalization'
    controls=json.loads((O/'proof-controls-v15.json').read_bytes());assert controls['all_nine_controls_rejected']and controls['implementation_sha256']==sha(Path(__file__).with_name('game_staged_coordinate_transition_1511f4d0_proof.py'))and controls['symbolic_implementation_sha256']==sha(Path(__file__).with_name('game_staged_coordinate_transition_1511f4d0_symbolic.py'))
    row=certify(blob,refs);assert row['terminal_symbolic_paths']==32 and row['all_private_reads_initialized']
    result,bindings=payload(original(),FN);a,b=struct.unpack('>166I',blob),struct.unpack('>166I',result)
    assert len([i for i in range(166)if a[i]!=b[i]or refs.get(i*4,[])!=bindings.get(i*4,[])])==105
    for w in(0x468021a0,0x46083282,0x4600540d):assert a.count(w)==b.count(w)==1
    assert refs==bindings,'Both tick HI/LO pairs retain their original sites'
    return result,copy.deepcopy(bindings)

def main():
    raw=O/(SELECTED+'-make/src/game/generated_142560.c.o.compact');b,r=payload(raw,FN);z,zr=normalize(b,r)
    for dst,src in(('selected-source-v17.c',O/(SELECTED+'-source.c')),('selected-owner-v17.o',raw)):
        assert not(O/dst).exists();shutil.copyfile(src,O/dst)
    row=dict(function=FN,raw_words=166,retail_words=166,raw_frame=32,retail_frame=40,direct_words=61,guards=105,insertions=0,omissions=0,raw_relocation_sites=4,normalized_relocation_sites=4,all_binding_sites_fixed=True,complete_leaf_symbolic_proof=True,initialized_private_coordinate_homes_correspond=True,FP_rewrite_or_commutation=False,raw_access_order_or_fault_register_parity_not_claimed=True,source_sha256=sha(O/'selected-source-v17.c'),raw_owner_sha256=sha(raw),source_installed=False,matching_credit=0)
    (O/'normalization-recipe-v17.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
