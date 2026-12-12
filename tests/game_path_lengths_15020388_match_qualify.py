from tools.experiments.game_path_lengths_15020388_match import *
from tools.tests import game_path_lengths_15020388_match_inventory as inventory,game_path_lengths_15020388_match_proof as proof,game_path_lengths_15020388_match_normalization as norm
def main():
    inventory.main();proof.main();norm.main()
    for n,d in MANIFEST['derived_guards'].items():assert sha(O/n)==d,n
    assert identity(O/'selected-full-v30-owner.o')==MANIFEST['selected_runtime_identity']
    assert identity(O/'selected-full-v30-unrolled-owner.o')==MANIFEST['selected_aux_runtime_identity']
    row=dict(passed=True,fresh_census_original_parent_and_protected_literals=True,closed_prefix85_tail41_and_bounded_symbolic_FP_region=True,prior802_owner_rows_preserved=True,new_guards=164,insertions=0,omissions=0,frame=352,source_installed=False,matching_credit=0)
    (O/'static-controls.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
