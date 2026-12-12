from tools.experiments.game_coordinate_window_1501ffe8_match import *
from tools.tests import game_coordinate_window_1501ffe8_match_inventory as inventory,game_coordinate_window_1501ffe8_match_proof as proof,game_coordinate_window_1501ffe8_match_normalization as norm
def main():
    inventory.main();proof.main();norm.main()
    for n in ('guard-additions-v15.csv','selected-guards-v15.csv','derived-v15.bin','derived-v15-relocations.json'):assert sha(O/n)==MANIFEST['originals'][n]
    row=dict(passed=True,fresh_complete_ROM_census_and_all4_parent_images=True,all232_instruction_roles_derived=True,closed_register_lifetimes=True,independent_update_cycles=2,epilogue_edges=2,instruction_controls=16,prior777_owner_rows_preserved=True,new_guards=25,insertions=0,omissions=0,source_installed=False,matching_credit=0)
    (O/'static-controls.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
