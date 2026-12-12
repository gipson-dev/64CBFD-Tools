from tools.experiments.game_sequence_completion_1501e81c_match import *
from tools.tests import game_sequence_completion_1501e81c_match_inventory as inventory,game_sequence_completion_1501e81c_match_proof as proof,game_sequence_completion_1501e81c_match_normalization as norm
def main():
    inventory.main();proof.main();norm.main()
    for n in ('guard-additions-v11.csv','selected-guards-v11.csv','derived-v11.bin','derived-v11-relocations.json'):assert sha(O/n)==MANIFEST['originals'][n]
    row=dict(passed=True,fresh_complete_ROM_census_and_parent_image=True,fresh_all26_paths_and18_instruction_controls=True,ordinary_C_paths=22,binary_only_paths=4,normalization_placements=4,prior700_owner_rows_preserved=True,new_guards=53,insertions=0,omissions=0,source_installed=False,matching_credit=0)
    (O/'static-controls.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
