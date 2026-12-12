from tools.experiments.game_sequence_actor_reset_1501ea18_match import *
from tools.tests import game_sequence_actor_reset_1501ea18_match_inventory as inventory,game_sequence_actor_reset_1501ea18_match_proof as proof
def main():
    inventory.main();proof.main()
    for n in ('guard-additions-v13.csv','selected-guards-v13.csv','derived-v13.bin','derived-v13-relocations.json'):assert sha(O/n)==MANIFEST['originals'][n]
    row=dict(passed=True,fresh_complete_ROM_census_and_parent_image=True,fresh_arbitrary_register_pair_proof_and5_controls=True,normalization_placements=4,prior698_owner_rows_preserved=True,new_guards=2,insertions=0,omissions=0,source_installed=False,matching_credit=0)
    (O/'static-controls.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
