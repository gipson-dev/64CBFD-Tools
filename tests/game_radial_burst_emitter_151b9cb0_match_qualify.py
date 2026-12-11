"""Account for the typed placeholder's ABI homes rather than excluding it."""
from tools.experiments.game_radial_burst_emitter_151b9cb0_match import *
SELECTED=O/'candidate-v10.c';RAW=O/'candidate-v10-owner.o';BASE=O/'baseline-v2-owner.o'
def main():
    dest=O/'qualified-v15.json';assert not dest.exists()
    expected=struct.unpack('>147I',(O/'original-target.bin').read_bytes());assert tuple(bound_blob(*payload(RAW,FN),SYMBOLS))==expected
    # A real 17-argument declaration makes CFE emit four incoming-home stores.
    # Preserve and audit every word of the unchanged zero-return body following
    # those stores. The unfinished routine receives no matching credit.
    old,oldrefs=payload(BASE,'func_151B9690');new,newrefs=payload(RAW,'func_151B9690')
    assert old==struct.pack('>3I',0x1025,0x03e00008,0)and not oldrefs and not newrefs
    homes=tuple((43<<26)|(29<<21)|((4+i)<<16)|(i*4)for i in range(4))
    assert new==struct.pack('>4I',*homes)+old
    assert same_functions(RAW,BASE,(FN,'func_151B9690'))==2 and normalized_pools(RAW)==normalized_pools(BASE)
    row=dict(passed=True,body_words=147,alignment_words=1,frame=120,direct_words=147,new_guards=0,whole_owner_function_count=4,other_two_raw_functions_and_pools_fixed=True,typed_neighbor='func_151B9690',typed_neighbor_old_words=3,typed_neighbor_new_words=7,all_four_new_incoming_home_stores_explicitly_audited=True,neighbor_original_zero_return_body_byte_identical=True,neighbor_remains_placeholder_unmatched_and_uncredited=True,whole_function_or_object_exclusions=0,selected_source=SELECTED.name,source_SHA256=sha(SELECTED),raw_SHA256=sha(RAW),baseline_recipe='baseline-qualified-v2.json',source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
