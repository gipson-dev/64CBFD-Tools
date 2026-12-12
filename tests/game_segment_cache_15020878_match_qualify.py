from tools.experiments.game_segment_cache_15020878_match import *
from tools.tests import game_segment_cache_15020878_match_inventory as inventory,game_segment_cache_15020878_match_proof as proof,game_segment_cache_15020878_match_normalization as norm
def main():
    inventory.main();proof.main();norm.main()
    for n,d in MANIFEST['derived_guards'].items():assert sha(O/n)==d,n
    assert identity(O/'selected-full-v20-owner.o')==MANIFEST['selected_runtime_identity']
    assert identity(O/'selected-full-v20-unrolled-owner.o')==MANIFEST['selected_aux_runtime_identity']
    row=dict(passed=True,fresh_census_original_parent_and_protected_literals=True,complete_bounded_symbolic_FP_and_saved_roles=True,prior966_owner_rows_preserved=True,new_guards=335,insertions=0,omissions=0,frame=288,source_installed=False,matching_credit=0)
    (O/'static-controls.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
