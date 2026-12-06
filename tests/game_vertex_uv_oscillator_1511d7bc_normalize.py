"""Normalize only the certified complete source stream and relocation schedule."""
from pathlib import Path
import copy,json,shutil,struct
from tools.experiments.game_vertex_uv_oscillator_1511d7bc_match import *
from tools.tests.game_vertex_uv_oscillator_1511d7bc_proof import certify,skeleton
SELECTED='candidate-v15-cache-and-path-counter'
def original():
    obj=O/'original-qualified-v28.o';blob,refs=payload(obj,FN);assert struct.pack('>138I',*bound_blob(blob,refs,SYMBOLS))==(O/'original-target.bin').read_bytes();return obj
def normalize(blob,refs):
    raw=O/(SELECTED+'-make/src/game/generated_142560.c.o.compact');assert(blob,refs)==payload(raw,FN),'Unexpected source/bindings for certified normalization'
    controls=json.loads((O/'proof-controls-v44.json').read_bytes());assert controls['all_eight_controls_rejected']and controls['implementation_sha256']==sha(Path(__file__).with_name('game_vertex_uv_oscillator_1511d7bc_proof.py'))and controls['symbolic_implementation_sha256']==sha(Path(__file__).with_name('game_vertex_uv_oscillator_1511d7bc_symbolic.py'))and controls['relation_implementation_sha256']==sha(Path(__file__).with_name('game_vertex_uv_oscillator_1511d7bc_relation.py'))
    row=certify(blob,refs);assert row['guards']==60 and row['phase']['unsigned_byte_cases']==256
    result,bindings=payload(original(),FN);a,b=struct.unpack('>138I',blob),struct.unpack('>138I',result)
    changed=[i for i in range(138)if a[i]!=b[i]or refs.get(i*4,[])!=bindings.get(i*4,[])]
    assert len(changed)==60 and all(i>=52 for i in changed)
    assert all(skeleton(a[i])==skeleton(b[i])for i in changed if i>=104)
    assert row['phase']['FP_rewrite_or_commutation']is False
    return result,copy.deepcopy(bindings)
def main():
    raw=O/(SELECTED+'-make/src/game/generated_142560.c.o.compact');blob,refs=payload(raw,FN);result,bindings=normalize(blob,refs)
    for dst,src in(('selected-source-v38.c',O/(SELECTED+'-source.c')),('selected-owner-v38.o',raw)):
        if (O/dst).exists():assert (O/dst).read_bytes()==src.read_bytes()
        else:shutil.copyfile(src,O/dst)
    row=dict(function=FN,raw_words=138,retail_words=138,frame=72,direct_words=78,guards=60,insertions=0,omissions=0,raw_relocation_sites=9,normalized_relocation_sites=9,symbol_binding_instances_all_preserved=True,page_HI_LO_positions_moved_by_closed_schedule=True,closed_phase_and_loop_proof=True,safe_initialized_private_spill_speculation_and_zero_induction_proved=True,FP_rewrite_or_commutation=False,raw_access_order_or_fault_register_parity_not_claimed=True,source_sha256=sha(O/'selected-source-v38.c'),raw_owner_sha256=sha(raw),source_installed=False,matching_credit=0)
    (O/'normalization-recipe-v45.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
